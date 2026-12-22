"""Isolated bud-bank kernels and one-way coupling to the plant model."""
from time import perf_counter
import tracemalloc
from statistics import median
import numpy as np
from .plants import advance, cover
from .field_weather import write

MODES = ('continuous','individual','hybrid')
# Three identical dry episodes, then one recruitment opportunity.
SURVIVAL = (.5,.5,.5)
SPROUT = .5


def events(mode,count,rng,survival=SURVIVAL,sprout=SPROUT):
    """Return shoots, dormant survivors and deaths, in units per cell."""
    count = np.asarray(count)
    if not np.issubdtype(count.dtype,np.integer) or np.any(count<0):
        raise ValueError('Expected nonnegative founder counts')
    if mode=='individual':
        cell = np.repeat(np.arange(count.size),count.ravel())
        for p in survival:
            cell = cell[rng.random(cell.size)<p]
        hit = rng.random(cell.size)<sprout
        def group(ids):
            return np.bincount(ids,minlength=count.size).reshape(count.shape)
        shoots,dormant = group(cell[hit]),group(cell[~hit])
    elif mode=='hybrid':
        viable = count
        for p in survival:
            viable = rng.binomial(viable,p)
        shoots = rng.binomial(viable,sprout)
        dormant = viable-shoots
    elif mode=='continuous':
        viable = count*np.prod(survival)
        shoots = viable*sprout
        dormant = viable-shoots
    else:
        raise ValueError('Unknown representation')
    return shoots,dormant,count-shoots-dormant


def aggregate(fine,side):
    """Merge a fixed square footprint. Never round density in each new cell."""
    n = fine.shape[-1]
    if n%side or fine.shape[-2]!=n:
        raise ValueError('Expected nested square grids')
    return fine.reshape(-1,side,n//side,side,n//side).sum(axis=(2,4)).reshape(-1,side*side)


def sweep(reps=4096):
    for area in (1,4,16,64):
        for fraction in (1.,.25):
            # One founder per m² of habitat concentrated in a known footprint.
            width = 8 if fraction==1 else 4
            fine = np.zeros((reps,8,8),int)
            rng = np.random.default_rng(4100+area)
            fine[:,:width,:width] = rng.multinomial(area,np.full(width**2,1/width**2),
                                                     reps).reshape(reps,width,width)
            for side in (1,2,4,8):
                count = aggregate(fine,side)
                for i,mode in enumerate(MODES):
                    rng = np.random.default_rng(73000+100*area+10*side+i)
                    active,buds,dead = events(mode,count,rng)
                    if not np.allclose(active+buds+dead,count):
                        raise ArithmeticError('Founder accounting failed')
                    yield dict(area=area,footprint=fraction,side=side,mode=mode,reps=reps,
                        extinct=np.mean((active+buds).sum(axis=1)==0),
                        no_shoot=np.mean(active.sum(axis=1)==0),
                        expected_extinct=(1-np.prod(SURVIVAL))**area,
                        expected_no_shoot=(1-SPROUT*np.prod(SURVIVAL))**area,
                        mean_shoots=active.sum(axis=1).mean(),
                        occupied_fraction=np.mean((active+buds)>0))


def grow(initial,cell_area,days=180):
    """One successful founder per patch. Hold total initial dry mass fixed."""
    p = np.zeros((4,2,*initial.shape))
    p[0,0] = initial/cell_area
    first = np.zeros(initial.shape[0],int)
    wet = np.full(initial.shape,8.)
    for day in range(1,days+1):
        p,*_ = advance(p,wet,wet,4.,cover(p))
        total = p[0,0].sum(axis=1)*cell_area
        first[(first==0)&(total>=1.)] = day
    return total,first


def coupling():
    # Same one founder in a 64 m² landscape at every resolution.
    for side in (1,2,4,8,16):
        cell_area = 64/side**2
        for mass in (.001,.01,.1):
            for support in ('cell','fixed_patch'):
                area = cell_area if support=='cell' else .25
                shoot,first = grow(np.array([[mass]]),area)
                yield dict(side=side,cell_area=cell_area,initial_g=mass,support=support,
                           occupied_m2=area,final_g=shoot.item(),day_to_1g=first.item() or '')


def establish_patch(mode,count,area,rng,unit_g=.01):
    """One bud pulse. Hold unactivated buds out of the wet growth phase."""
    if area<=0 or unit_g<=0:
        raise ValueError('Positive footprint and mass required')
    active,dormant,dead = events(mode,count,rng)
    shoot,dormant_g,litter = (x*unit_g for x in (active,dormant,dead))
    if not np.allclose(shoot+dormant_g+litter,count*unit_g):
        raise ArithmeticError('Bud mass imbalance')
    final,first = grow(shoot,area)
    return dict(no_survivor=np.mean((active+dormant).sum(axis=1)==0),
                no_recruit=np.mean(active.sum(axis=1)==0),
                dormant_g=dormant_g.sum(axis=1).mean(),litter_g=litter.sum(axis=1).mean(),
                mean_shoot_g=final.mean(),median_shoot_g=np.median(final),
                reached_1g=np.mean(first>0))


def coupled_trials():
    for i,mode in enumerate(MODES):
        for founders in (1,16,64):
            for area in (.25,1,4):
                count = np.full((512,1),founders)
                # Restart RNG so the same founder fates see each footprint.
                result = establish_patch(mode,count,area,np.random.default_rng(600+i+10*founders))
                yield dict(mode=mode,founders=founders,footprint=area,**result)


def benchmark():
    for cells,density in ((1024,1),(16384,1),(1024,128),(16384,128),(1024,2000)):
        count = np.full(cells,density,np.int64)
        for mode in MODES:
            rng = np.random.default_rng(831)
            times = []
            for _ in range(8):
                start = perf_counter()
                events(mode,count,rng)
                times.append(1000*(perf_counter()-start))
            tracemalloc.start()
            events(mode,count,rng)
            _,peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            # Minimal physical state: three continuous mass pools and a bud
            # count/density per cell, or one cell index per viable unit.
            units = cells*density if mode=='individual' else cells
            yield dict(cells=cells,founders_per_cell=density,mode=mode,
                       median_ms=median(times[1:]),peak_alloc_bytes=peak,state_bytes=3*8*cells+8*units)


if __name__=='__main__':
    write('population_scale.csv',list(sweep()))
    write('population_growth.csv',list(coupling()))
    write('population_patch.csv',list(coupled_trials()))
    write('population_cost.csv',list(benchmark()))

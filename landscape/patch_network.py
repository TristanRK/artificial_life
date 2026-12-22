"""Single-population patch network. See PatchNetwork.md."""
from itertools import product
import numpy as np
from scipy.ndimage import label
from .hybrid_cycle import Config, Patches
from .field_weather import write

SHAPE = (16,32)
AREA = .25**2
CUT,RESTORE,END = 4000,4180,7180
MODES = ('reference','local','blind','retain','closed','retained_closed','undisturbed','averaged','coarse')


def neighbours(shape):
    ids = np.arange(np.prod(shape)).reshape(shape)
    x = np.pad(ids,1,constant_values=-1)
    adjacent = np.stack((x[:-2,1:-1],x[2:,1:-1],x[1:-1,:-2],x[1:-1,2:]),axis=-1)
    source = np.repeat(ids.ravel(),4)
    target = adjacent.ravel()
    return source[target>=0],target[target>=0]


class Roots:
    """All four-neighbour requests compete simultaneously at the source."""
    def __init__(self,shape,reach):
        if not 0<=reach<=1:
            raise ValueError('Invalid lateral share')
        a,b = neighbours(shape)
        self.n = int(np.prod(shape))
        own = np.arange(self.n)
        self.plant = np.r_[own,a]
        self.site = np.r_[own,b]
        deg = np.bincount(a,minlength=self.n)
        self.weight = np.r_[np.where(deg,1-reach,1.),reach/deg[a]]

    def share(self,supply,request):
        asks = request[self.plant]*self.weight
        total = np.bincount(self.site,asks,minlength=self.n)
        used = np.minimum(supply,total)
        scale = np.divide(used,total,out=np.zeros_like(used),where=total>0)
        taken = asks*scale[self.site]
        uptake = np.bincount(self.plant,taken,minlength=self.n)
        if abs(uptake.sum()-used.sum())>1e-8 or np.any(uptake>request+1e-10):
            raise ArithmeticError('Water allocation failed')
        return uptake,supply-used,taken[self.n:].sum()

    def __call__(self,upper,lower,request):
        a,self.upper,x = self.share(upper,.85*request)
        b,self.lower,y = self.share(lower,.15*request)
        self.lateral = (x+y)*AREA
        return a,b


def habitat(cut,block=1):
    y,x = np.indices(SHAPE)
    pools = (y>=4)&(y<12)&(((x>=2)&(x<10))|((x>=22)&(x<30)))
    bridge = (y==7)&(x>=10)&(x<22)
    field = (pools | (bridge & (not cut))).astype(float)
    # Coarsen only the water map. Biological sites remain 25 cm squares.
    if block!=1:
        field = field.reshape(16//block,block,32//block,block).mean(axis=(1,3))
        field = field.repeat(block,0).repeat(block,1)
    return field.ravel(),bridge.ravel()


def restore_support(coarse,mask,block):
    """Distribute block totals over mapped wet sites without adding water."""
    def blocks(a):
        return a.reshape(SHAPE[0]//block,block,SHAPE[1]//block,block)
    totals = blocks(coarse).sum(axis=(1,3),keepdims=True)
    wet = blocks(mask.astype(bool))
    count = wet.sum(axis=(1,3),keepdims=True)
    if np.any((totals>0)&(count==0)):
        raise ValueError('Supply without mapped wet habitat')
    return (wet*totals/np.maximum(count,1)).ravel()


def spread(p,edges,quality,rng):
    """At most one paid transfer per donor and per unoccupied target."""
    a,b = edges
    good = ((p.area[b]==0)&(p.buds[a]>=2)&(p.reserve[a]>=.08)&(p.shoot[a]>=AREA*15))
    if quality is not None:
        good &= quality[b]>=.5
    a,b = a[good],b[good]
    order = rng.permutation(len(a))
    # First offer from each donor in random priority order.
    keep = np.sort(np.unique(a[order],return_index=True)[1])
    a,b = a[order[keep]],b[order[keep]]
    ids = np.unique(b,return_index=True)[1]
    a,b = a[ids],b[ids]
    p.buds[a] -= 1
    p.reserve[a] -= .04
    p.buds[b] += 1
    p.reserve[b] += .04
    p.area[b] = AREA
    return b


def run(job):
    mode,seed = job
    n = int(np.prod(SHAPE))
    p = Patches(n,seed,Config(speed=0.),area=AREA,shoot=0,reserve=0,bud_mass=0)
    origin = np.ravel_multi_index((7,6),SHAPE)
    p.area[origin],p.shoot[origin],p.reserve[origin],p.buds[origin] = AREA,2.,2.,25
    roots = Roots(SHAPE,0 if mode=='local' else .4)
    edges = neighbours(SHAPE)
    rng = np.random.default_rng(seed+2000)
    block = {'averaged':2,'coarse':4}.get(mode,1)
    fields = [habitat(cut,block)[0] for cut in (False,True)]
    bridge = habitat(False)[1]
    weak = np.zeros(n,int)
    rows,snaps = [],[]
    expected = p.mass().sum()
    entries = retired = 0
    uptake = lateral = evaporated = supplied = remainder = 0.
    worst = 0.
    for day in range(1,END+1):
        field = fields[int(CUT<day<=RESTORE and mode!='undisturbed')]
        water = 8*field
        opening = p.area.copy()
        f = p.step(water,water,root_allocator=roots)
        expected += (f['growth']-f['respiration']).sum()
        # Bare sites evaporate too. The patch step reports occupied water only.
        bare = np.minimum(water,4.)[opening==0].sum()*AREA
        evap = f['evaporation'].sum()+bare
        unused = (roots.upper+roots.lower).sum()*AREA
        supply = 2*water.sum()*AREA
        delta = abs(supply-evap-f['uptake'].sum()-unused)
        supplied += supply
        uptake += f['uptake'].sum()
        evaporated += evap
        lateral += roots.lateral
        remainder += unused
        weak = np.where((p.area>0)&(p.shoot<AREA)&(field<.5),weak+1,0)
        if mode not in ('retain','retained_closed'):
            release = weak>=30
            retired += int(release.sum())
            p.litter[release] = p.mass()[release]
            for pool in (p.shoot,p.reserve,p.developing,p.buds,p.area):
                pool[release] = 0
            weak[release] = 0
        if day%10==0 and (mode not in ('closed','retained_closed') or day<=CUT):
            targets = spread(p,edges,None if mode=='blind' else field,rng)
            entries += len(targets)
        error = abs(expected-p.mass().sum())
        if error>1e-7 or delta>1e-8 or np.any(p.reserve<0) or np.any(p.buds<0):
            raise ArithmeticError('Network budget failed')
        worst = max(worst,error)
        if day%50==0 or day in (RESTORE,END):
            occupied = p.area>0
            active = p.shoot>0
            components,count = label(occupied.reshape(SHAPE))
            i,j = components[7,6],components[7,25]
            rows.append(dict(mode=mode,seed=seed,day=day,area=p.area.sum(),
                shoots=p.shoot.sum(),active=active.sum()*AREA,bridge=occupied[bridge].sum(),
                bridge_active=active[bridge].sum(),components=count,linked=int(i!=0 and i==j),
                entries=entries,retired=retired,supply=supplied,uptake=uptake,evap=evaporated,
                unused=remainder,lateral=lateral,mass_error=worst))
        if seed==0 and day in (CUT,RESTORE,END):
            for i in range(n):
                snaps.append(dict(mode=mode,day=day,site=i,water=water[i],shoot=p.shoot[i],
                                  buds=p.buds[i],area=p.area[i]))
    return rows,snaps


if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as pool:
        results = list(pool.map(run,product(MODES,range(12))))
    write('network_cycles.csv',[r for rows,_ in results for r in rows])
    write('network_maps.csv',[r for _,maps in results for r in maps])

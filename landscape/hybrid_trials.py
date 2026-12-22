"""Reproducible hybrid-cycle challenges. See HybridCycle.md."""
from itertools import product
import numpy as np
from .hybrid_cycle import Config, Patches
from .plants import advance, cover, establish
from .field_weather import write

SCHEDULES = {'wet':(0,), 'brief':(7,), 'regular':(28,), 'long':(56,),
             'variable':(7,21,56), 'severe':(180,)}


def run(job):
    schedule,mode = job
    n = 128
    p = Patches(n,410,Config(speed=.005 if mode=='expand' else 0.,
                             minimum=.0025 if mode=='matched' else .01))
    control = mode=='current'
    if control:
        q = establish((1,1))
        q[:,1] = 0
    rows = []
    for cycle in range(12):
        seq = SCHEDULES[schedule]
        dry = seq[cycle%len(seq)]
        totals = dict.fromkeys(('growth','respiration','uptake','evaporation'),0.)
        events = dict.fromkeys(('formed','dead','recruits'),0.)
        max_error = 0.
        for day in range(dry+28):
            water = 0. if day<dry else 8.
            if control:
                q,e,t,b,f = advance(q,np.array([[water]]),np.array([[water]]),4.,cover(q))
                for k,v in zip(totals,(f['growth'],f['respiration'],(t+b).item(),e.item())):
                    totals[k] += .25*v
                max_error = max(max_error,f['mass_error']*.25)
            else:
                flux = p.step(water,water)
                for k in totals:
                    totals[k] += flux[k].mean()
                for k in events:
                    events[k] += flux[k].mean()
                max_error = max(max_error,flux['error'].max())
            if day==dry-1:
                dormant = float(q[0].sum()==0 and q[2].sum()>0) if control else np.mean(
                    (p.shoot==0)&(p.buds>0))
        if control:
            shoot,reserve,buds,litter = q[:,0,0,0]*.25
            area,empty = .25,float(not q[:3].any())
            events = dict.fromkeys(events,'')
            development = ''
        else:
            shoot,reserve,buds,litter = p.shoot.mean(),p.reserve.mean(),p.buds.mean()*p.cfg.unit,p.litter.mean()
            area,empty = p.area.mean(),np.mean(p.area==0)
            development = p.developing.mean()
        rows.append(dict(schedule=schedule,mode=mode,cycle=cycle+1,dry=dry,shoot=shoot,
                         reserve=reserve,dormant_g=buds,developing=development,litter=litter,
                         area=area,extinct=empty,dormant_at_rewet=dormant if dry else '',
                         max_error=max_error,**events,**totals))
    return rows


def stress_test():
    for reserve,dry,unit in product((.01,.1,1.),(0,28,112,365),(.005,.01,.02)):
        p = Patches(512,901,Config(unit=unit),shoot=0,reserve=reserve,bud_mass=.1)
        for _ in range(dry):
            p.step(0.,0.)
        alive = np.mean(p.buds>0)
        for _ in range(90):
            p.step(8.,8.)
        yield dict(reserve=reserve,dry=dry,unit=unit,bud_survival=alive,
                   active=np.mean(p.shoot>0),extinct=np.mean(p.area==0),
                   dormant=np.mean((p.area>0)&(p.shoot==0)))


if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as pool:
        runs = list(pool.map(run,product(SCHEDULES,('current','matched','fixed','expand'))))
    write('hybrid_cycles.csv',[r for rows in runs for r in rows])
    write('hybrid_restart.csv',list(stress_test()))

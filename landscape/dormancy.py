"""Phase 2C.5c. Trace newly recruited shallow cells through the next year."""
from copy import deepcopy
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from .recruitment import gap_mask
from .variability import scenario, field_groups, association, write
from .dispersal import clear, pulse


def states(pools):
    """0 absent, 1 residual, 2 dormant proxy, 3 active proxy."""
    shoot, reserve, buds = pools[:3]
    return np.select([shoot>=.01,(reserve>0)&(buds>0),shoot+reserve+buds>0],
                     [3,2,1],default=0)


def trace(w, settings, cohort, meta, block):
    reject = np.stack([cohort,np.zeros_like(cohort)]) if block else None
    rows = []
    first_zero = np.zeros(cohort.sum(),int)
    first_return = first_zero.copy()
    for day in range(1,366):
        if day==120:
            _, accepted = pulse(w.plants,w.upper,True,reject=reject)
            seed = accepted[0,cohort]
        w.step(**settings)
        p = w.plants[:3,0,cohort]
        mass = p.sum(axis=0)
        first_zero[(mass==0)&(first_zero==0)] = day
        first_return[(mass>.01)&(first_return==0)] = day
        if day in (119,120,180,365):
            for i,cell in enumerate(np.flatnonzero(cohort)):
                rows.append(dict(**meta,blocked=int(block),cell=cell,day=day,
                                 shoot=p[0,i],reserve=p[1,i],buds=p[2,i],
                                 seed=seed[i] if day>=120 else 0.,
                                 first_zero=first_zero[i],first_above=first_return[i],
                                 residual=w.residual()))
    return rows


def recruit_start(job):
    weather, pattern = job
    w, settings = scenario('patch',weather,pattern,association(field_groups()))
    for _ in range(2*365+119):
        if w.day==365:
            clear(w.plants)
        if w.day==365+119:
            pulse(w.plants,w.upper,True)
        w.step(**settings)
    empty = w.plants[:3,0].sum(axis=0)==0
    _, accepted = pulse(w.plants,w.upper,True)
    mask = gap_mask(4)
    cohort = mask & empty & (accepted[0]>0)
    return w, settings, cohort, accepted


def run(job):
    weather, pattern = job
    w, settings, cohort, accepted = recruit_start(job)
    initial, follow = [], []
    for treatment in ('base','remove','rain','both','reserve'):
        v = deepcopy(w)
        meta = dict(weather=weather,pattern=pattern,treatment=treatment)
        if treatment in ('remove','both'):
            v.plants[3,1,cohort] += v.plants[:3,1,cohort].sum(axis=0)
            v.plants[:3,1,cohort] = 0
        if treatment=='reserve':
            transfer = .2*accepted[0,cohort]
            v.plants[0,0,cohort] -= transfer
            v.plants[1,0,cohort] += transfer
        first_zero = np.zeros(cohort.sum(),int)
        for day in range(120,366):
            irrigate = treatment in ('rain','both') and day>180 and day%5==0
            v.step(pulse=5 if irrigate else 0,**settings)
            p = v.plants[:3,0,cohort]
            first_zero[(p.sum(axis=0)==0)&(first_zero==0)] = day
            if day in (120,180,240,365):
                for i,cell in enumerate(np.flatnonzero(cohort)):
                    initial.append(dict(**meta,cell=cell,day=day,shoot=p[0,i],
                                        reserve=p[1,i],buds=p[2,i],first_zero=first_zero[i]))
        if cohort.any():
            for block in (True,False):
                follow.extend(trace(deepcopy(v),settings,cohort,meta,block))
    return initial, follow


if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=3) as pool:
        data = list(pool.map(run,[(w,p) for w in range(3) for p in range(3)]))
    for i,name in enumerate(('dormancy','regeneration')):
        write(name+'.csv',[r for pair in data for r in pair[i]])

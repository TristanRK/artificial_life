"""Matched valley experiments with no seed pulses. Run python3 -m landscape.niches."""
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
import numpy as np
from .variability import scenario, association, field_groups, write
from .plants import establish

CLIMATES = dict(standard=(500,180), wetter=(750,180), longer=(500,300))
GROUPS = ('shallow','deep')
DOSE = .65


def introduce(w, newcomer, remove):
    v = deepcopy(w)
    if remove:
        resident = 1-newcomer
        v.plants[3,resident] += v.plants[:3,resident].sum(axis=0)
        v.plants[:3,resident] = 0
    v.plants[:,newcomer] = establish(v.soil.shape)[:,newcomer]*(DOSE/65)
    return v


def simulate(w, settings, years, meta, trial, initial=None, newcomer=None):
    rows = []
    for _ in range(years):
        peak = np.zeros_like(w.plants[0])
        for day in range(365):
            w.step(**settings)
            np.maximum(peak,w.plants[0],out=peak)
        if not abs(w.residual())<1e-7:
            raise ArithmeticError('Water balance failed')
        a,b = w.plants[:3].sum(axis=0)
        for texture in range(3):
            mask = w.soil==texture
            row = dict(**meta,trial=trial,year=w.day//365,texture=texture,
                       shallow=a[mask].mean(),deep=b[mask].mean(),
                       shallow_cells=int((a[mask]>.01).sum()),deep_cells=int((b[mask]>.01).sum()),
                       shallow_active=int((peak[0,mask]>=.01).sum()),
                       deep_active=int((peak[1,mask]>=.01).sum()),
                       shared=int(((a[mask]>.01)&(b[mask]>.01)).sum()),
                       resident='',gained='',retained='',invader_mass='')
            if initial is not None:
                eligible = mask & initial
                entrant = (a,b)[newcomer]
                resident = (b,a)[newcomer]
                gained = eligible & (entrant>DOSE)
                row.update(resident=int(eligible.sum()),gained=int(gained.sum()),
                           retained=int((gained & (resident>.01)).sum()),
                           invader_mass=entrant[eligible].sum())
            rows.append(row)
    return rows


def run(job):
    climate, soil, seed, trial = job
    w, settings = scenario(soil,seed,0,association(field_groups()))
    annual, wet_days = CLIMATES[climate]
    w.configure(dict(annual=annual,wet_days=wet_days))
    meta = dict(climate=climate,soil=soil,seed=seed)
    if trial=='mixed':
        return simulate(w,settings,10,meta,trial)
    resident = GROUPS.index(trial)
    newcomer = 1-resident
    w.plants[:,newcomer] = 0
    rows = simulate(w,settings,5,meta,trial)
    initial = w.plants[:3,resident].sum(axis=0)>.01
    for remove in (False,True):
        v = introduce(w,newcomer,remove)
        label = GROUPS[newcomer]+('_removed' if remove else '_invades')
        rows.extend(simulate(v,settings,5,meta,label,initial,newcomer))
    rows.extend(simulate(w,settings,5,meta,trial))
    return rows


if __name__=='__main__':
    jobs = [(c,s,i,t) for s in ('flat','patch') for c in CLIMATES
            for i in range(3) for t in (*GROUPS,'mixed')]
    with ProcessPoolExecutor(max_workers=4) as pool:
        write('niches.csv',[r for result in pool.map(run,jobs) for r in result])

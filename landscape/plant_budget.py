"""Paired biomass budgets for the original H04 shallow recruit cohort."""
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
import numpy as np
from .dormancy import recruit_start
from .dispersal import pulse
from .plants import Strategy
from .spatial_check import write

CASES = dict(base={}, growth=dict(storage=.1), storage=dict(storage=.4),
             slow=dict(restart=.06), wetter=dict(moisture=5.),
             upkeep=dict(upkeep=.006))
FLUX = ('growth','stored','regrowth','maintenance','discarded','mortality')


def simulate(w, settings, cohort, case, job):
    mask = np.stack([cohort,np.zeros_like(cohort)])
    strategy = Strategy(mask,**CASES[case])
    rows = []
    for year, start, stop in [(3,120,180),(3,181,365),(4,1,119),(4,120,180),(4,181,365)]:
        initial = w.plants[:3,0,cohort]
        totals = np.zeros((len(FLUX),cohort.sum()))
        above = np.zeros(cohort.sum(),bool)

        def collect(*values):
            for target, value in zip(totals,values):
                target += value[0,cohort]

        for day in range(start,stop+1):
            if year==4 and day==120:
                pulse(w.plants,w.upper,True,reject=mask)
            w.step(**settings,strategy=strategy,budget=collect)
            final = w.plants[:3,0,cohort]
            above |= final.sum(axis=0)>.01
        growth, stored, regrowth, maintenance, discarded, mortality = totals
        # Focal cells have negligible shoots, but check for seed export too.
        if year==4 and start==120 and np.any(initial[0]>15):
            raise ArithmeticError('Unexpected seed export from cohort')
        reserve_error = final[1]-initial[1]-stored+regrowth+maintenance+discarded
        mass_error = (final-initial).sum(axis=0)-growth+maintenance+mortality
        if not max(abs(reserve_error).max(),abs(mass_error).max(),abs(w.residual()))<1e-8:
            raise ArithmeticError('Cohort budget failed')
        for i,cell in enumerate(np.flatnonzero(cohort)):
            rows.append(dict(weather=job[0],pattern=job[1],cell=cell,case=case,
                             year=year,start=start,end=stop,initial=initial[:,i].sum(),
                             opening=initial[1,i],**dict(zip(FLUX,totals[:,i])),
                             shoot=final[0,i],reserve=final[1,i],buds=final[2,i],
                             deep=w.plants[:3,1,cohort][:,i].sum(),ever=int(above[i])))
    follow = []
    for year in range(5,11):
        peak = np.zeros(cohort.sum())
        for day in range(1,366):
            if day==120:
                pulse(w.plants,w.upper,True,reject=mask)
            w.step(**settings,strategy=strategy)
            peak = np.maximum(peak,w.plants[0,0,cohort])
        a,b = w.plants[:3].sum(axis=0)[:,cohort]
        if not abs(w.residual())<1e-7:
            raise ArithmeticError('Water budget failed')
        for i,cell in enumerate(np.flatnonzero(cohort)):
            follow.append(dict(weather=job[0],pattern=job[1],cell=cell,case=case,
                               year=year,peak=peak[i],shallow=a[i],deep=b[i]))
    return rows, follow


def run(job):
    w,settings,cohort,_ = recruit_start(job)
    if not cohort.any():
        return []
    return [simulate(deepcopy(w),settings,cohort,case,job) for case in CASES]


if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=3) as pool:
        data = pool.map(run,[(w,p) for w in range(3) for p in range(3)])
        pairs = [pair for group in data for pair in group]
        for i,name in enumerate(('plant_budget','strategy_decade')):
            write(name+'.csv',[r for pair in pairs for r in pair[i]])

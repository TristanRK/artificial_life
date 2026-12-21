"""Test whether the timing of moisture permission mediates shallow persistence."""
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
import numpy as np
from .plants import Strategy, ROOTS
from .variability import scenario, association, field_groups, write

CASES = dict(native={},swap={},low_water=dict(moisture=1.),high_water=dict(moisture=4.),
             low_cut=dict(extinction=.001),high_cut=dict(extinction=.1))
DAYS = 365*5


def simulate(job, stats, roots, case, driver, gates):
    soil,seed = job
    w,settings = scenario(soil,seed,0,stats)
    mask = np.zeros_like(w.plants[0],dtype=bool)
    mask[0] = True
    strategy = Strategy(mask,**CASES[case])
    silt = w.soil==1
    rows, traces = [], []
    meta = dict(soil=soil,seed=seed,roots=int(roots),case=case)
    flux = []
    for t in range(DAYS):
        year,day = divmod(t,365)
        if case=='native' and roots:
            driver[t] = w.plants[0,1]
        else:
            w.plants[0,1] = driver[t]
        if case=='swap':
            strategy = replace(strategy,wet_override=np.stack([gates[1-roots][t],mask[1]]))
        flux.clear()
        w.step(**settings,deep_uptake=roots,strategy=strategy,
               budget=lambda *args:flux.extend(args))
        wet = w.upper*ROOTS[0]+w.lower*(1-ROOTS[0])>strategy.moisture
        if case=='native':
            gates[roots][t] = wet
        if case=='swap':
            wet = strategy.wet_override[0]
        if day in (0,180):
            tally = np.zeros((10,*w.soil.shape))
            opening = prior_reserve.copy() if t else np.full_like(w.upper,35.)
        growth,bank,restart,upkeep,discard,loss = flux
        tally[0] += w.upper<=1e-9
        tally[1] += w.lower<=1e-9
        tally[2] += wet
        tally[3] += restart[0]>0
        for dst,src in zip(tally[4:],flux):
            dst += src[0]
        prior_reserve = w.plants[1,0]
        if day in (179,364):
            if not abs(w.residual())<1e-7:
                raise ArithmeticError('Water budget failed')
            error = prior_reserve-opening-tally[5]+tally[6]+tally[7]+tally[8]
            if not np.max(abs(error))<1e-8:
                raise ArithmeticError('Reserve budget failed')
            living = w.plants[:3,0].sum(axis=0)
            for label,area in [('all',mask[0]),('silt',silt)]:
                mass = living[area]
                rows.append(dict(**meta,year=year+1,day=day+1,area=label,
                                 occupied=int((mass>.01).sum()),positive=int((mass>0).sum()),
                                 loose=int((mass>.001).sum()),strict=int((mass>.1).sum()),
                                 living=mass.mean(),reserve=prior_reserve[area].mean(),
                                 **dict(zip(('dry_upper','dry_lower','permitted','restart_days',
                                             'growth','bank','restart','maintenance','discard','loss'),
                                            tally[:,area].mean(axis=1)))))
        if case in ('native','swap') and year<2 and (day+1)%5==0:
            traces.append(dict(**meta,year=year+1,day=day+1,upper=w.upper[silt].mean(),
                               lower=w.lower[silt].mean(),wet=wet[silt].mean(),
                               reserve=prior_reserve[silt].mean(),buds=w.plants[2,0,silt].mean(),
                               shoots=w.plants[0,0,silt].mean(),restart=tally[6,silt].mean()))
    return rows,traces


def run(job):
    stats = association(field_groups())
    driver = np.empty((DAYS,12,12))
    gates = np.empty((2,DAYS,12,12),bool)
    return [simulate(job,stats,roots,case,driver,gates)
            for case in CASES for roots in (1,0)]


if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=3) as pool:
        jobs = [(soil,seed) for seed in range(3) for soil in ('flat','patch')]
        results = [pair for group in pool.map(run,jobs) for pair in group]
        for i,name in enumerate(('regrowth_timing','regrowth_trace')):
            write(name+'.csv',[r for pair in results for r in pair[i]])

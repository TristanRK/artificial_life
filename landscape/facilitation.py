"""Paired canopy and root experiments. Run python3 -m landscape.facilitation."""
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from .variability import scenario, association, field_groups, write

# Shallow and deep initial fractions, deep shade, deep withdrawal, replay.
CASES = dict(mixed=(1,1,True,True,False), solo=(1,0,True,True,False),
             split=(.5,.5,True,True,False), half_solo=(.5,0,True,True,False),
             unshaded=(1,1,False,True,False), roots_only=(1,1,False,True,True),
             shade_only=(1,1,True,False,True), neither=(1,1,False,False,True))


def simulate(job, case, stats, driver):
    soil,seed = job
    w, settings = scenario(soil,seed,0,stats)
    shallow,deep,shade,roots,replay = CASES[case]
    w.plants[:,0] *= shallow
    w.plants[:,1] *= deep
    rows = []
    flux = np.zeros((5,*w.soil.shape))

    def collect(evap, upper, lower):
        flux[0] += evap
        flux[1:3] += upper
        flux[3:5] += lower

    for year in range(1,26 if case=='mixed' else 11):
        flux.fill(0)
        peak = np.zeros_like(w.upper)
        for day in range(365):
            if case=='mixed' and year<=10:
                driver[w.day] = w.plants[0,1]
            if replay:
                # Only shoots affect the other group. Deep biomass is prescribed
                # each dawn and is not a population outcome in these branches.
                w.plants[0,1] = driver[w.day]
            w.step(**settings,deep_shade=shade,deep_uptake=roots,water_observer=collect)
            np.maximum(peak,w.plants[0,0],out=peak)
        if not abs(w.residual())<1e-7:
            raise ArithmeticError('Water imbalance')
        a,b = w.plants[:3].sum(axis=0)
        if year==10:
            original = (a>.01)&(b>.01)
        for texture in range(3):
            mask = w.soil==texture
            shared = (a>.01)&(b>.01)&mask
            rows.append(dict(soil=soil,seed=seed,case=case,year=year,texture=texture,
                             shallow=a[mask].mean(),occupied=int((a[mask]>.01).sum()),
                             positive=int((a[mask]>0).sum()),active=int((peak[mask]>=.01).sum()),
                             shared='' if replay else int(shared.sum()),
                             original_shared=int((shared & original).sum()) if year>=10 and not replay else '',
                             **dict(zip(('evap','upper_s','upper_d','lower_s','lower_d'),
                                        flux[:,mask].mean(axis=1))),residual=w.residual()))
    return rows


def run(job):
    stats = association(field_groups())
    driver = np.empty((3650,12,12))
    return [row for case in CASES for row in simulate(job,case,stats,driver)]


if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=3) as pool:
        jobs = [(soil,seed) for seed in range(3) for soil in ('flat','patch')]
        write('facilitation.csv',[r for rows in pool.map(run,jobs) for r in rows])

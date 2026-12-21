"""H04b.6 soil checks. Run python3 -m landscape.soil_check."""
from concurrent.futures import ProcessPoolExecutor
import numpy as np

from .soil import SoilPhysics
from .spatial_check import valley, write
from .storm import Storm, Sheet

CASES = {'baseline': None, 'texture': SoilPhysics(),
         'lower': SoilPhysics(conductivity_sd=-1), 'higher': SoilPhysics(conductivity_sd=1),
         'canopy': SoilPhysics(canopy_gain=.5), 'litter': SoilPhysics(litter_gain=.5),
         'combined': SoilPhysics(canopy_gain=.5, litter_gain=.5),
         'gravity': SoilPhysics(capillary=False)}


def event(job):
    name, hours, start, interval = job
    w = valley(24)
    w.configure(dict(weather='manual'))
    # Standardise initial litter across treatments, including the control.
    w.plants[3].fill(50)
    w.upper *= 2*start
    w.lower *= 2*start
    w.ledger['initial'] = w.storage()
    w.step(20, storm=Storm(hours*3600, interval=interval), sheet=Sheet(), physics=CASES[name])
    if abs(w.residual()) > 1e-7:
        raise ArithmeticError('Event imbalance')
    return dict(mode=name, hours=hours, start=start, interval=interval,
                entry=w.entry.mean(), export=w.ledger['export'], ponded=w.surface.mean(),
                recharge=w.recharge.mean(), drainage=w.drain.mean(),
                sand=w.entry[w.soil==0].mean(), silt=w.entry[w.soil==1].mean(),
                clay=w.entry[w.soil==2].mean(), residual=w.residual())


def season(job):
    name, hours, seed = job
    w = valley(12, seed)
    rows = []
    for year in range(1, 4):
        for _ in range(365):
            w.step(sheet=Sheet(cell_m=8), storm=Storm(hours*3600), physics=CASES[name])
            if not abs(w.residual()) < 1e-7:
                raise ArithmeticError('Seasonal imbalance')
        daily = w.history[-365:]
        rows.append(dict(mode=name, hours=hours, seed=seed, year=year,
                         peak_shoots=max(r['shoots'] for r in daily),
                         residual=w.residual(), **{key:sum(r[key] for r in daily)
                         for key in ('rain','export','entry','recharge','drainage','uptake')}))
    return rows


def main():
    jobs = [(name,h,.5,60) for name in CASES for h in (1,12)]
    jobs += [('texture',h,start,dt) for h in (1,12)
             for start,dt in ((0,60),(1,60),(.5,15),(.5,300))]
    with ProcessPoolExecutor(max_workers=4) as pool:
        write('soil_events.csv',list(pool.map(event, jobs)))
        jobs = [(name,h,s) for name in ('baseline','texture','combined','lower')
                for h in (1,12) for s in range(3)]
        write('soil_seasons.csv',[r for result in pool.map(season,jobs) for r in result])


if __name__ == '__main__':
    main()

"""External scale and rainfall-response check, Magandana et al. 2020.
https://doi.org/10.3390/agronomy10111807 Figure 1 and Table 5.
"""
from concurrent.futures import ProcessPoolExecutor
from itertools import product
import numpy as np
from .hydrology import Catchment, Sheet
from .storm import Storm
from .soil import SoilPhysics
from .plants import establish, Strategy
from .access_robustness import Gate, REFERENCE
from .spatial_check import write

# Approximate bar heights, mm, September through February only.
MONTHS = (30,31,30,31,31,28)
RAIN = {2016:(0,55,91,123,169,178),2017:(2,24,6,13,67,161)}
REDUCTIONS = (0,15,30,60)
# Table 5 grass yields in kg/ha, in order of rainfall reduction.
YIELDS = {(2016,'spring'):(744,624,459,222),(2016,'summer'):(2164,2258,2064,679),
          (2017,'spring'):(659,719,576,171),(2017,'summer'):(1257,1124,1107,346)}


def rainfall(year,seed,events):
    rng = np.random.default_rng([year,seed,events])
    rain = np.zeros(sum(MONTHS))
    offset = 0
    for days,total in zip(MONTHS,RAIN[year]):
        dates = rng.choice(days,events,replace=False)
        rain[offset+dates] = total/events
        offset += days
    return rain


def clip(w,retain):
    harvested = w.plants[0]*(1-retain)
    w.plants[0] -= harvested
    return float(harvested.sum())


def simulate(job, daily=None, *, plant_rules=None):
    year,seed,events,soil,retain,rule,rest,cut = job
    if daily is None:
        rain = rainfall(year,seed,events)*(1-cut/100)
    else:
        if len(daily)!=365:
            raise ValueError('Expected 365 daily weather observations')
        rain = np.array([float(r['rain_mm']) for r in daily])*(1-cut/100)
    w = Catchment(n=1,kind='flat',soil=soil)
    w.configure(dict(boundary='column',weather='manual',demand=3.))
    if daily is not None:
        w.imported = [(p,float(r['demand_mm']),float(r['temp_c'])) for p,r in zip(rain,daily)]
        w.configure(dict(weather='csv'))
    w.plants = establish(w.soil.shape)
    clip(w,retain)
    mask = np.zeros_like(w.plants[0],dtype=bool)
    mask[0] = True
    strategy = None if rule=='native' else Strategy(mask,wet_rule=Gate(REFERENCE))
    settings = dict(sheet=Sheet(cell_m=7),storm=Storm(3600),physics=SoilPhysics(),
                    strategy=strategy)
    if plant_rules is not None:
        settings["rules"] = plant_rules
    rows = []
    for season in ('spring','summer'):
        start = w.day
        for _ in range(rest):
            w.step(pulse=float(rain[w.day]) if daily is None else 0.,**settings)
        if not abs(w.residual())<1e-7:
            raise ArithmeticError('Water budget failed')
        rows.append(dict(year=year,seed=seed,events=events,soil=soil,retain=retain,
                         rule=rule,rest=rest,cut=cut,season=season,
                         rain=rain[start:w.day].sum(),harvest=clip(w,retain),
                         residual=w.residual()))
    return rows


def jobs():
    return product(RAIN,range(3),(3,6),(0,1),(.1,.3),('native','access'),(70,90),REDUCTIONS)


if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=4) as pool:
        write('hatfield_runs.csv',[r for rows in pool.map(simulate,jobs()) for r in rows])

"""Matched clearance, drought and dispersal branches from a common first year."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product
import numpy as np
from .integrated import Integrated
from .dispersal import clear, GAP
from .spatial_check import write

TREATMENTS = ('off','blocked','runners','seeds','both','stop')
EVENTS = ('clear','drought','combined','intact')


def run(job):
    seed,event = job
    base = Integrated(n=12,strategies=('fast','saver'))
    base.configure(dict(weather='seasonal',climate_seed=seed))
    base.run(365)
    if event in ('clear','combined'):
        clear(base.plants)
    if event in ('drought','combined'):
        base.dry_until = 1095
    rows = []
    for treatment in TREATMENTS:
        w = base.branch()
        mode = 'both' if treatment in ('blocked','stop') else treatment
        w.set_movement(mode, (4,8,4,8) if treatment=='blocked' else None)
        for year in range(2,7):
            if treatment=='stop' and year==5:
                w.set_movement('off')
            for days,season in ((180,'wet'),(185,'dry')):
                before = w.plants.sum(axis=0).mean(axis=(1,2))
                w.run(days)
                history = w.history[-days:]
                for i,name in enumerate(w.strategies):
                    def flux(key):
                        return sum(d.get(name+'_'+key,0.) for d in history)
                    error = w.plants[:,i].sum(axis=0).mean()-before[i]-flux('growth')+flux('respiration')
                    if not abs(error)<1e-7 or not abs(w.residual())<1e-7:
                        raise ArithmeticError('Branch budget failed')
                    shoots = w.plants[0,i][GAP]
                    living = w.plants[:3,i].sum(axis=0)[GAP]
                    rows.append(dict(seed=seed,event=event,treatment=treatment,year=year,
                                     season=season,strategy=name,shoots=shoots.mean(),
                                     active=np.count_nonzero(shoots>.01),
                                     living=np.count_nonzero(living>.01),
                                     empty=np.count_nonzero(living==0),
                                     inner=w.plants[0,i,5:7,5:7].mean(),
                                     valley=w.plants[0,i].mean(),invested=flux('invested'),
                                     established=flux('established'),failed=flux('failed'),
                                     mass_error=error,water_error=w.residual()))
    return rows


if __name__ == '__main__':
    with ProcessPoolExecutor(4) as pool:
        trials = pool.map(run,product(range(6),EVENTS))
        write('recolonisation.csv',[row for rows in trials for row in rows])

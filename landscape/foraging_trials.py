"""Matched 30-day stationary, random and directed foraging trials."""
from itertools import product
import numpy as np
from .foraging import Movement
from .grazing import Grazer, GrazingTrial
from .integrated import Integrated
from .spatial_check import write


def scenario(weather, free=False):
    base = Integrated(n=12,strategies=('fast','saver'),movement='both')
    base.configure(dict(weather='seasonal',climate_seed=weather))
    base.run(120)
    for seed,count in product(range(4),(1,4,12)):
        cells = np.random.default_rng(200+seed).choice(144,12,replace=False)
        animals = [Grazer(str(i),*divmod(int(cell),12)) for i,cell in enumerate(cells[:count])]
        for policy in ('stationary','random','directed'):
            if free and policy=='stationary':
                continue
            rule = Movement(policy,cost_per_kg_m=0.) if free else Movement(policy)
            trial = GrazingTrial(base.branch(),animals,movement=rule,seed=seed+100)
            for day in range(1,31):
                trial.run(1)
                records = trial.history[-count:]
                def mean(key):
                    return sum(r[key] for r in records)/count
                positions = [(a.row,a.col) for a in trial.animals]
                yield dict(weather=weather,seed=seed,count=count,policy=policy,day=day,
                           intake_kg=mean('intake_kg'),distance_m=mean('distance_m'),
                           travel_mj=mean('travel_mj'),reserve_mj=mean('reserve_mj'),
                           unmet_mj=mean('unmet_mj'),
                           deficient=sum(r['unmet_mj']>1e-8 for r in records),
                           shared=sum(positions.count(p)>1 for p in positions),
                           occupied=len(set(positions)),
                           shoots=trial.world.plants[0].sum(axis=0).mean(),
                           water_error=trial.world.residual())


if __name__=='__main__':
    for free,name in [(False,'foraging.csv'),(True,'foraging_free.csv')]:
        write(name,[r for weather in range(6) for r in scenario(weather,free)])

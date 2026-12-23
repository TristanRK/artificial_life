"""A replenished forage control and paired seasonal population runs."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product

import numpy as np

from .annual_grazing import ENTRY_DAY, DAYS
from .foraging import Movement
from .grazing import Grazer, GrazingTrial, Physiology
from .integrated import Integrated
from .spatial_check import write


def run(task):
    n, weather = task
    world = Integrated(n=n, strategies=('fast','saver'), movement='both')
    world.configure(dict(weather='seasonal', climate_seed=weather))
    world.run(ENTRY_DAY)
    traits = Physiology(tissue_fraction=.1)
    rows = []
    for seed,reproduction in product(range(2),(False,True)):
        cells = np.random.default_rng(200+seed).choice(n*n,12 if n==12 else 16,replace=False)
        animals = [Grazer(str(i),*divmod(int(cell),n),traits.capacity_mj,traits)
                   for i,cell in enumerate(cells[:4])]
        trial = GrazingTrial(world.branch(),animals,seed=100+seed,
                             movement=Movement('directed'),starvation_days=14,
                             reproduction=reproduction).run(DAYS)
        rows.append(dict(n=n,weather=weather,seed=seed,reproduction=reproduction,
                         births=len(trial.births),deaths=len(trial.deaths),
                         matured=sum(r.get("matured",False) for r in trial.history),
                         peak=max([4]+[size for _,size in trial.population]),survivors=len(trial.animals)))
    return rows


def rich_control(days=150):
    world = Integrated(n=12)
    traits = Physiology(tissue_fraction=.1)
    trial = GrazingTrial(world,[Grazer('adult',5,5,traits.capacity_mj,traits)],
                         reproduction=True,starvation_days=14)
    for _ in range(days):
        world.plants[0,0,5,5] = 500.
        trial.run(1)
    return trial


if __name__=='__main__':
    rich = rich_control()
    print('Rich control birth days:',[event['day'] for event in rich.births])
    with ProcessPoolExecutor(3) as pool:
        write('maturation_trials.csv',[row for rows in pool.map(run,product((12,24),range(6))) for row in rows])

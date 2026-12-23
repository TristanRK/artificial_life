"""Paired four-grazer runs with the experimental starvation threshold."""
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
    for seed,buffer in product(range(2),(0.,.05)):
        cells = np.random.default_rng(200+seed).choice(n*n,12 if n==12 else 16,replace=False)
        animals = [Grazer(str(i),*divmod(int(cell),n),traits.capacity_mj,traits)
                   for i,cell in enumerate(cells[:4])]
        trial = GrazingTrial(world.branch(),animals,seed=100+seed,
                             movement=Movement('directed',travel_buffer_mj=buffer),
                             starvation_days=14).run(DAYS)
        deaths = sorted(event['day'] for event in trial.deaths)
        rows.append(dict(n=n,weather=weather,seed=seed,buffer_mj=buffer,
                         deaths=len(deaths),survivors=len(trial.animals),
                         first_death=min(deaths,default=None),last_death=max(deaths,default=None)))
    return rows


if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:
        write('starvation_trials.csv',[row for rows in pool.map(run,product((12,24),range(6))) for row in rows])

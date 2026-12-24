"""Matched two-year sensitivity of tissue energy density and storage efficiency."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product

import numpy as np

from .annual_grazing import ENTRY_DAY
from .foraging import Movement
from .grazing import Grazer, GrazingTrial, Physiology
from .integrated import Integrated
from .multiyear_trials import FOLLOW_DAYS, YEAR_DAYS, census
from .spatial_check import write

# Efficiency 1.0 is the model bound. Twice the 0.7 default is not allowed.
CASES = ((13.18, .7), (26.36, .7), (52.72, .7), (26.36, .35), (26.36, 1.))


def run(task):
    n, weather = task
    world = Integrated(n=n, strategies=('fast', 'saver'), movement='both')
    world.configure(dict(weather='seasonal', climate_seed=weather))
    world.run(ENTRY_DAY)
    rows = []
    for seed, reproduction, (density, efficiency) in product(range(2), (False, True), CASES):
        traits = Physiology(tissue_fraction=.1, tissue_mj_per_kg=density,
                            storage_efficiency=efficiency)
        cells = np.random.default_rng(200 + seed).choice(n * n, 12 if n == 12 else 16, replace=False)
        founders = [str(i) for i in range(4)]
        animals = [Grazer(name, *divmod(int(cell), n), traits.capacity_mj, traits)
                   for name, cell in zip(founders, cells[:4])]
        trial = GrazingTrial(world.branch(), animals, seed=100 + seed,
                             movement=Movement('directed'),
                             starvation_days=14, reproduction=reproduction)
        trial.run(YEAR_DAYS)
        year = census(trial, founders)
        trial.run(FOLLOW_DAYS - YEAR_DAYS)
        full = census(trial, founders)
        rows.append(dict(
            n=n, weather=weather, seed=seed, reproduction=reproduction,
            tissue_mj_per_kg=density, storage_efficiency=efficiency,
            tissue_capacity_mj=traits.tissue_capacity_mj,
            births_365=year['births'], deaths_365=year['deaths'],
            matured_365=year['matured'], survivors_365=year['survivors'],
            births=full['births'], deaths=full['deaths'], matured=full['matured'],
            peak=full['peak'], survivors=full['survivors'], juveniles=full['juveniles'],
            second_generation_births=full['second_generation_births'],
            extinction_day=full['extinction_day'],
            first_maturation_day=full['first_maturation_day'],
        ))
    return rows


if __name__ == '__main__':
    with ProcessPoolExecutor(3) as pool:
        write('tissue_energy.csv',
              [row for rows in pool.map(run, product((12, 24), range(6))) for row in rows])

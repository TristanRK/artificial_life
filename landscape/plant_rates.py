"""Matched two-year sensitivity of density plant rates other than shoot growth."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product

import numpy as np

from .annual_grazing import ENTRY_DAY
from .density import TRAITS
from .foraging import Movement
from .grazing import Grazer, GrazingTrial, Physiology
from .integrated import Integrated
from .multiyear_trials import FOLLOW_DAYS, YEAR_DAYS, census
from .spatial_check import write

SCALES = (.5, 1., 2.)
RATES = ('demand', 'stress', 'storage')


def apply(world, rate, scale):
    world.demand_scale = scale if rate == 'demand' else 1.
    world.stress_scale = scale if rate == 'stress' else 1.
    world.storage_scale = scale if rate == 'storage' else 1.


def run(task):
    n, weather = task
    rows = []
    for seed, reproduction, rate, scale in product(range(2), (False, True), RATES, SCALES):
        if scale == 1. and rate != 'demand':
            continue
        world = Integrated(n=n, strategies=('fast', 'saver'), movement='both')
        world.configure(dict(weather='seasonal', climate_seed=weather))
        apply(world, rate, scale)
        world.run(ENTRY_DAY)
        traits = Physiology(tissue_fraction=.1)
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
            rate='default' if scale == 1. else rate, scale=scale,
            demand_scale=world.demand_scale, stress_scale=world.stress_scale,
            storage_scale=world.storage_scale,
            fast_demand=TRAITS['fast'][0] * world.demand_scale,
            saver_demand=TRAITS['saver'][0] * world.demand_scale,
            fast_stress=TRAITS['fast'][4] * world.stress_scale,
            saver_stress=TRAITS['saver'][4] * world.stress_scale,
            fast_storage=TRAITS['fast'][5] * world.storage_scale,
            saver_storage=TRAITS['saver'][5] * world.storage_scale,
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
        write('plant_rates.csv',
              [row for rows in pool.map(run, product((12, 24), range(6))) for row in rows])

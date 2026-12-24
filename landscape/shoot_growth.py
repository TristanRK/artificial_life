"""Matched two-year sensitivity of the experimental shoot-growth rates."""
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


def run(task):
    n, weather = task
    rows = []
    for seed, reproduction, scale in product(range(2), (False, True), SCALES):
        world = Integrated(n=n, strategies=('fast', 'saver'), movement='both')
        world.configure(dict(weather='seasonal', climate_seed=weather))
        world.shoot_growth = scale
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
            shoot_growth=scale,
            fast_efficiency=TRAITS['fast'][3] * scale,
            saver_efficiency=TRAITS['saver'][3] * scale,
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
        write('shoot_growth.csv',
              [row for rows in pool.map(run, product((12, 24), range(6))) for row in rows])

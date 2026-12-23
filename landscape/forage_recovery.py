"""Diagnose why longer travel still fails to support dry-season recovery."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product

import numpy as np

from .annual_grazing import ENTRY_DAY
from .foraging import CELL_M, Movement
from .grazing import Grazer, GrazingTrial, Physiology
from .integrated import Integrated
from .multiyear_trials import FOLLOW_DAYS
from .spatial_check import write

CELL_M2 = CELL_M**2
RANGES_M = (16., 64.)
MEAL_KG = Physiology(tissue_fraction=.1).maintenance_mj / Physiology(tissue_fraction=.1).yield_mj
CENSUS_DAYS = (180, 240, 300)


def edible(world, residual=10.):
    return np.maximum(0., world.plants[0].sum(axis=0) - residual) * CELL_M2 / 1000


def start(n, weather, seed, range_m):
    world = Integrated(n=n, strategies=('fast', 'saver'), movement='both')
    world.configure(dict(weather='seasonal', climate_seed=weather))
    world.run(ENTRY_DAY)
    traits = Physiology(tissue_fraction=.1)
    cells = np.random.default_rng(200 + seed).choice(n * n, 12 if n == 12 else 16, replace=False)
    animals = [Grazer(str(i), *divmod(int(cell), n), traits.capacity_mj, traits)
               for i, cell in enumerate(cells[:4])]
    trial = GrazingTrial(world.branch(), animals, seed=100 + seed,
                         movement=Movement('directed', vision_m=range_m, travel_m=range_m),
                         starvation_days=14, reproduction=False)
    return trial, world.branch()


def run(task):
    n, weather = task
    floors, days = [], []
    for seed, range_m in product(range(2), RANGES_M):
        trial, ungrazed = start(n, weather, seed, range_m)
        seen = set()
        recorded_days = set()
        for _ in range(FOLLOW_DAYS):
            if trial.world.day in CENSUS_DAYS and trial.world.day not in recorded_days:
                recorded_days.add(trial.world.day)
                supply, control = edible(trial.world), edible(ungrazed)
                days.append(dict(
                    n=n, weather=weather, seed=seed, range_m=range_m, day=trial.world.day,
                    grazed_kg=float(supply.sum()), ungrazed_kg=float(control.sum()),
                    meal_cells=int(np.count_nonzero(supply >= MEAL_KG)),
                    ungrazed_meal_cells=int(np.count_nonzero(control >= MEAL_KG)),
                    herd=len(trial.animals),
                ))
            dawn = {animal.name: animal for animal in trial.animals}
            supply, control = edible(trial.world), edible(ungrazed)
            trial.run(1)
            ungrazed.run(1)
            today = {record['name']: record for record in trial.history if record['day'] == trial.world.day}
            for name, record in today.items():
                if name in seen:
                    continue
                if record['condition'] <= 1e-10 and record['unmet_mj'] > 1e-8:
                    seen.add(name)
                    animal = dawn[name]
                    floors.append(dict(
                        n=n, weather=weather, seed=seed, range_m=range_m, name=name,
                        day=record['day'],
                        local_kg=float(supply[animal.row, animal.col]),
                        grazed_kg=float(supply.sum()), ungrazed_kg=float(control.sum()),
                        max_cell_kg=float(supply.max()), ungrazed_max_cell_kg=float(control.max()),
                        meal_cells=int(np.count_nonzero(supply >= MEAL_KG)),
                        ungrazed_meal_cells=int(np.count_nonzero(control >= MEAL_KG)),
                    ))
    return floors, days


if __name__ == '__main__':
    with ProcessPoolExecutor(3) as pool:
        results = list(pool.map(run, product((12, 24), range(6))))
    write('forage_recovery.csv', [row for floors, _ in results for row in floors])
    write('forage_meals.csv', [row for _, days in results for row in days])

"""Diagnose why seasonal juveniles fail to grow, recover and mature."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from statistics import median

import numpy as np

from .annual_grazing import ENTRY_DAY
from .foraging import CELL_M, Movement
from .grazing import Grazer, GrazingTrial, Physiology
from .integrated import Integrated
from .multiyear_trials import FOLLOW_DAYS
from .spatial_check import write

CELL_M2 = CELL_M**2


def edible(world, residual=10.):
    return np.maximum(0., world.plants[0].sum(axis=0) - residual) * CELL_M2 / 1000


def nearest_meal_m(animal, supply):
    need = animal.traits.maintenance_mj / animal.traits.yield_mj
    rows, cols = np.where(supply >= need)
    if len(rows) == 0:
        return None
    return float((CELL_M * np.hypot(rows - animal.row, cols - animal.col)).min())


def start(n, weather, seed):
    world = Integrated(n=n, strategies=('fast', 'saver'), movement='both')
    world.configure(dict(weather='seasonal', climate_seed=weather))
    world.run(ENTRY_DAY)
    traits = Physiology(tissue_fraction=.1)
    cells = np.random.default_rng(200 + seed).choice(n * n, 12 if n == 12 else 16, replace=False)
    founders = [str(i) for i in range(4)]
    animals = [Grazer(name, *divmod(int(cell), n), traits.capacity_mj, traits)
               for name, cell in zip(founders, cells[:4])]
    trial = GrazingTrial(world.branch(), animals, seed=100 + seed,
                         movement=Movement('directed'), starvation_days=14,
                         reproduction=True)
    return trial, world.branch()


def run(task):
    n, weather = task
    rows = []
    for seed in range(2):
        trial, ungrazed = start(n, weather, seed)
        floor = {}
        window = {}
        for _ in range(FOLLOW_DAYS):
            dawn = {animal.name: animal for animal in trial.animals}
            supply = edible(trial.world)
            ungrazed_supply = edible(ungrazed)
            trial.run(1)
            ungrazed.run(1)
            today = {record['name']: record for record in trial.history if record['day'] == trial.world.day}
            for name, record in today.items():
                if not name.startswith('birth-'):
                    continue
                animal = dawn[name]
                nearest = nearest_meal_m(animal, supply)
                if name not in floor and record['condition'] <= 1e-10 and record['unmet_mj'] > 1e-8:
                    meal_cells = int(np.count_nonzero(
                        supply >= animal.traits.maintenance_mj / animal.traits.yield_mj))
                    floor[name] = dict(
                        first_floor_day=record['day'],
                        local_kg=float(supply[animal.row, animal.col]),
                        grazed_kg=float(supply.sum()),
                        ungrazed_kg=float(ungrazed_supply.sum()),
                        nearest_meal_m=nearest if nearest is not None else '',
                        meal_within_16m=int(nearest is not None and nearest <= trial.movement.travel_m),
                        meal_cells=meal_cells,
                        dawn_energy_mj=animal.reserve_mj + animal.tissue_mj,
                    )
                    window[name] = []
                if name in window and len(window[name]) < 14:
                    window[name].append(nearest)
        births = {birth['name']: birth for birth in trial.births}
        deaths = {death['name']: death for death in trial.deaths}
        history = {}
        for record in trial.history:
            history.setdefault(record['name'], []).append(record)
        for name, birth in births.items():
            records = history[name]
            death = deaths[name]
            growth = sum(record.get('growth_kg', 0.) for record in records)
            recovered = False
            first_floor = floor[name]['first_floor_day']
            recovered = any(record['day'] > first_floor and record['condition'] >= .9 for record in records)
            reach = window.get(name, [])
            rows.append(dict(
                n=n, weather=weather, seed=seed, name=name,
                birth_day=birth['day'], death_day=death['day'],
                lifespan_days=death['day'] - birth['day'],
                growth_kg=growth,
                peak_mass_kg=max(record['body_kg'] for record in records),
                recovered_90=int(recovered),
                first_floor_day=first_floor,
                local_kg=floor[name]['local_kg'],
                grazed_kg=floor[name]['grazed_kg'],
                ungrazed_kg=floor[name]['ungrazed_kg'],
                nearest_meal_m=floor[name]['nearest_meal_m'],
                meal_within_16m=floor[name]['meal_within_16m'],
                meal_cells=floor[name]['meal_cells'],
                dawn_energy_mj=floor[name]['dawn_energy_mj'],
                window_days_within_16m=sum(distance is not None and distance <= 16. for distance in reach),
                window_median_meal_m=median([distance for distance in reach if distance is not None])
                if any(distance is not None for distance in reach) else '',
            ))
    return rows


if __name__ == '__main__':
    with ProcessPoolExecutor(3) as pool:
        write('juvenile_failure.csv',
              [row for rows in pool.map(run, product((12, 24), range(6))) for row in rows])

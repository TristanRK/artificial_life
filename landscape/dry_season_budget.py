"""Dry-season budget of grazer consumption against shoot change."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product

import numpy as np

from .annual_grazing import ENTRY_DAY
from .foraging import CELL_M, Movement
from .grazing import Grazer, GrazingTrial, Physiology
from .integrated import Integrated
from .spatial_check import write

CELL_M2 = CELL_M**2
RANGES_M = (16., 64.)
DRY_START = 180
YEAR_END = 365
CENSUS_DAYS = (180, 240, 300, 365)
MEAL_KG = Physiology(tissue_fraction=.1).maintenance_mj / Physiology(tissue_fraction=.1).yield_mj
HERD_MEAL_KG = 4 * MEAL_KG


def shoots_kg(world):
    return float(world.plants[0].sum() * CELL_M2 / 1000)


def edible_kg(world, residual=10.):
    return float(np.maximum(0., world.plants[0].sum(axis=0) - residual).sum() * CELL_M2 / 1000)


def meal_cells(world, residual=10.):
    supply = np.maximum(0., world.plants[0].sum(axis=0) - residual) * CELL_M2 / 1000
    return int(np.count_nonzero(supply >= MEAL_KG))


def census(n, weather, seed, range_m, trial, ungrazed):
    return dict(
        n=n, weather=weather, seed=seed, range_m=range_m, day=trial.world.day,
        grazed_edible_kg=edible_kg(trial.world), ungrazed_edible_kg=edible_kg(ungrazed),
        grazed_meal_cells=meal_cells(trial.world), ungrazed_meal_cells=meal_cells(ungrazed),
        herd=len(trial.animals),
    )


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
    rows, days = [], []
    for seed, range_m in product(range(2), RANGES_M):
        trial, ungrazed = start(n, weather, seed, range_m)
        wet_intake = dry_intake = 0.
        wet_shoot_plant = dry_shoot_plant = 0.
        dry_days_below_herd = 0
        dry_days = 0
        opening = {}
        recorded = set()
        while trial.world.day < YEAR_END:
            day = trial.world.day
            if day in CENSUS_DAYS and day not in recorded:
                recorded.add(day)
                days.append(census(n, weather, seed, range_m, trial, ungrazed))
            if day == DRY_START:
                opening = dict(
                    grazed_shoots_180=shoots_kg(trial.world),
                    ungrazed_shoots_180=shoots_kg(ungrazed),
                    grazed_edible_180=edible_kg(trial.world),
                    ungrazed_edible_180=edible_kg(ungrazed),
                    herd_180=len(trial.animals),
                )
            before = shoots_kg(trial.world)
            trial.run(1)
            ungrazed.run(1)
            intake = sum(record['intake_kg'] for record in trial.history if record['day'] == trial.world.day)
            plant = shoots_kg(trial.world) - before + intake
            if day < DRY_START:
                wet_intake += intake
                wet_shoot_plant += plant
            else:
                dry_intake += intake
                dry_shoot_plant += plant
                dry_days += 1
                dry_days_below_herd += edible_kg(trial.world) < HERD_MEAL_KG
        if trial.world.day == YEAR_END and YEAR_END not in recorded:
            days.append(census(n, weather, seed, range_m, trial, ungrazed))
        rows.append(dict(
            n=n, weather=weather, seed=seed, range_m=range_m,
            wet_intake_kg=wet_intake, dry_intake_kg=dry_intake,
            wet_shoot_plant_kg=wet_shoot_plant, dry_shoot_plant_kg=dry_shoot_plant,
            grazed_shoots_180=opening['grazed_shoots_180'],
            ungrazed_shoots_180=opening['ungrazed_shoots_180'],
            grazed_edible_180=opening['grazed_edible_180'],
            ungrazed_edible_180=opening['ungrazed_edible_180'],
            herd_180=opening['herd_180'],
            grazed_shoots_365=shoots_kg(trial.world),
            ungrazed_shoots_365=shoots_kg(ungrazed),
            grazed_edible_365=edible_kg(trial.world),
            ungrazed_edible_365=edible_kg(ungrazed),
            ungrazed_dry_shoot_change_kg=shoots_kg(ungrazed) - opening['ungrazed_shoots_180'],
            dry_days=dry_days,
            dry_days_edible_below_herd_meal=dry_days_below_herd,
            extinction_day=next((day for day, size in trial.population if size == 0), ''),
            survivors=len(trial.animals),
        ))
    return rows, days


if __name__ == '__main__':
    with ProcessPoolExecutor(3) as pool:
        results = list(pool.map(run, product((12, 24), range(6))))
    write('dry_season_budget.csv', [row for rows, _ in results for row in rows])
    write('dry_season_meals.csv', [row for _, days in results for row in days])

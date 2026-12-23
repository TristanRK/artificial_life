"""One-founder travel-range check, 16 m against 64 m."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product

import numpy as np

from .annual_grazing import ENTRY_DAY
from .dry_season_budget import MEAL_KG, edible_kg, meal_cells, shoots_kg
from .foraging import CELL_M, Movement
from .grazing import Grazer, GrazingTrial, Physiology
from .integrated import Integrated
from .spatial_check import write

RANGES_M = (16., 64.)
DRY_START = 180
YEAR_END = 365
FOLLOW_END = 790
CENSUS_DAYS = (180, 240, 300, 365, 425, 545, 790)


def start(n, weather, seed, range_m):
    world = Integrated(n=n, strategies=('fast', 'saver'), movement='both')
    world.configure(dict(weather='seasonal', climate_seed=weather))
    world.run(ENTRY_DAY)
    traits = Physiology(tissue_fraction=.1)
    cells = np.random.default_rng(200 + seed).choice(n * n, 12 if n == 12 else 16, replace=False)
    animal = Grazer('0', *divmod(int(cells[0]), n), traits.capacity_mj, traits)
    trial = GrazingTrial(world.branch(), [animal], seed=100 + seed,
                         movement=Movement('directed', vision_m=range_m, travel_m=range_m),
                         starvation_days=14, reproduction=False)
    return trial, world.branch()


def nearest_meal_m(world, animal, residual=10.):
    supply = np.maximum(0., world.plants[0].sum(axis=0) - residual) * CELL_M * CELL_M / 1000
    meals = np.argwhere(supply >= MEAL_KG)
    if len(meals) == 0:
        return ''
    return float((CELL_M * np.hypot(meals[:, 0] - animal.row, meals[:, 1] - animal.col)).min())


def census(n, weather, seed, range_m, trial, ungrazed):
    return dict(
        n=n, weather=weather, seed=seed, range_m=range_m, day=trial.world.day,
        grazed_edible_kg=edible_kg(trial.world), ungrazed_edible_kg=edible_kg(ungrazed),
        grazed_meal_cells=meal_cells(trial.world), ungrazed_meal_cells=meal_cells(ungrazed),
        herd=len(trial.animals),
    )


def run(task):
    n, weather = task
    rows, days, floors = [], [], []
    for seed, range_m in product(range(2), RANGES_M):
        trial, ungrazed = start(n, weather, seed, range_m)
        wet_intake = dry_intake = later_intake = 0.
        snapshots = {}
        recorded = set()
        dawn = None
        while trial.world.day < FOLLOW_END:
            day = trial.world.day
            if trial.animals:
                nearest = nearest_meal_m(trial.world, trial.animals[0])
                dawn = dict(
                    n=n, weather=weather, seed=seed, range_m=range_m, day=day,
                    grazed_meal_cells=meal_cells(trial.world),
                    ungrazed_meal_cells=meal_cells(ungrazed),
                    nearest_meal_m=nearest,
                    meal_within_range=nearest != '' and nearest <= range_m,
                )
            if day in CENSUS_DAYS and day not in recorded:
                recorded.add(day)
                days.append(census(n, weather, seed, range_m, trial, ungrazed))
                snapshots[day] = dict(
                    herd=len(trial.animals),
                    grazed_edible=edible_kg(trial.world),
                    ungrazed_edible=edible_kg(ungrazed),
                    grazed_meals=meal_cells(trial.world),
                    ungrazed_meals=meal_cells(ungrazed),
                    grazed_shoots=shoots_kg(trial.world),
                    ungrazed_shoots=shoots_kg(ungrazed),
                )
            trial.run(1)
            ungrazed.run(1)
            intake = sum(record['intake_kg'] for record in trial.history if record['day'] == trial.world.day)
            if day < DRY_START:
                wet_intake += intake
            elif day < YEAR_END:
                dry_intake += intake
            else:
                later_intake += intake
            if dawn is not None and not trial.animals:
                floors.append(dawn)
                dawn = None
        if trial.world.day == FOLLOW_END and FOLLOW_END not in recorded:
            days.append(census(n, weather, seed, range_m, trial, ungrazed))
            snapshots[FOLLOW_END] = dict(
                herd=len(trial.animals),
                grazed_edible=edible_kg(trial.world),
                ungrazed_edible=edible_kg(ungrazed),
                grazed_meals=meal_cells(trial.world),
                ungrazed_meals=meal_cells(ungrazed),
                grazed_shoots=shoots_kg(trial.world),
                ungrazed_shoots=shoots_kg(ungrazed),
            )
        rows.append(dict(
            n=n, weather=weather, seed=seed, range_m=range_m,
            wet_intake_kg=wet_intake, dry_intake_kg=dry_intake, later_intake_kg=later_intake,
            herd_180=snapshots[180]['herd'], herd_365=snapshots[365]['herd'],
            herd_425=snapshots[425]['herd'], herd_790=snapshots[790]['herd'],
            grazed_meals_180=snapshots[180]['grazed_meals'],
            ungrazed_meals_180=snapshots[180]['ungrazed_meals'],
            grazed_meals_300=snapshots[300]['grazed_meals'],
            ungrazed_meals_300=snapshots[300]['ungrazed_meals'],
            grazed_meals_365=snapshots[365]['grazed_meals'],
            ungrazed_meals_365=snapshots[365]['ungrazed_meals'],
            extinction_day=next((day for day, size in trial.population if size == 0), ''),
            survivors_365=snapshots[365]['herd'],
            survivors_425=snapshots[425]['herd'],
            survivors_790=len(trial.animals),
        ))
    return rows, days, floors


if __name__ == '__main__':
    with ProcessPoolExecutor(3) as pool:
        results = list(pool.map(run, product((12, 24), range(6))))
    write('lone_travel.csv', [row for rows, _, _ in results for row in rows])
    write('lone_travel_meals.csv', [row for _, days, _ in results for row in days])
    write('lone_travel_floors.csv', [row for _, _, floors in results for row in floors])

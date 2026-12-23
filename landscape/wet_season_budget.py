"""Wet-season budget of grazer consumption against shoot change."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product

from .dry_season_budget import HERD_MEAL_KG, edible_kg, meal_cells, shoots_kg, start
from .integrated import Integrated
from .spatial_check import write

DRY_START = 180
CENSUS_DAYS = (60, 90, 120, 150, 180)
PLANT_DAYS = (0, 30, 60, 90, 120, 150, 180)


def census(n, weather, seed, range_m, trial, ungrazed):
    return dict(
        n=n, weather=weather, seed=seed, range_m=range_m, day=trial.world.day,
        grazed_edible_kg=edible_kg(trial.world), ungrazed_edible_kg=edible_kg(ungrazed),
        grazed_meal_cells=meal_cells(trial.world), ungrazed_meal_cells=meal_cells(ungrazed),
        herd=len(trial.animals),
    )


def plant_census(n, weather):
    world = Integrated(n=n, strategies=('fast', 'saver'), movement='both')
    world.configure(dict(weather='seasonal', climate_seed=weather))
    rows = []
    for day in range(DRY_START + 1):
        if day in PLANT_DAYS:
            rows.append(dict(
                n=n, weather=weather, day=day,
                shoots_kg=shoots_kg(world), edible_kg=edible_kg(world),
                meal_cells=meal_cells(world),
            ))
        if day < DRY_START:
            world.run(1)
    return rows


def run(task):
    n, weather = task
    rows, days = [], []
    for seed, range_m in product(range(2), (16., 64.)):
        trial, ungrazed = start(n, weather, seed, range_m)
        opening = dict(
            grazed_shoots_60=shoots_kg(trial.world),
            ungrazed_shoots_60=shoots_kg(ungrazed),
            grazed_edible_60=edible_kg(trial.world),
            ungrazed_edible_60=edible_kg(ungrazed),
            grazed_meal_cells_60=meal_cells(trial.world),
            ungrazed_meal_cells_60=meal_cells(ungrazed),
            herd_60=len(trial.animals),
        )
        wet_intake = wet_shoot_plant = 0.
        wet_days_below_herd = 0
        wet_days = 0
        recorded = set()
        while trial.world.day < DRY_START:
            day = trial.world.day
            if day in CENSUS_DAYS and day not in recorded:
                recorded.add(day)
                days.append(census(n, weather, seed, range_m, trial, ungrazed))
            before = shoots_kg(trial.world)
            trial.run(1)
            ungrazed.run(1)
            intake = sum(record['intake_kg'] for record in trial.history if record['day'] == trial.world.day)
            wet_intake += intake
            wet_shoot_plant += shoots_kg(trial.world) - before + intake
            wet_days += 1
            wet_days_below_herd += edible_kg(trial.world) < HERD_MEAL_KG
        if trial.world.day == DRY_START and DRY_START not in recorded:
            days.append(census(n, weather, seed, range_m, trial, ungrazed))
        rows.append(dict(
            n=n, weather=weather, seed=seed, range_m=range_m,
            **opening,
            wet_intake_kg=wet_intake,
            wet_shoot_plant_kg=wet_shoot_plant,
            grazed_shoots_180=shoots_kg(trial.world),
            ungrazed_shoots_180=shoots_kg(ungrazed),
            grazed_edible_180=edible_kg(trial.world),
            ungrazed_edible_180=edible_kg(ungrazed),
            grazed_meal_cells_180=meal_cells(trial.world),
            ungrazed_meal_cells_180=meal_cells(ungrazed),
            herd_180=len(trial.animals),
            ungrazed_wet_shoot_change_kg=shoots_kg(ungrazed) - opening['ungrazed_shoots_60'],
            grazed_wet_shoot_change_kg=shoots_kg(trial.world) - opening['grazed_shoots_60'],
            wet_days=wet_days,
            wet_days_edible_below_herd_meal=wet_days_below_herd,
            extinction_day=next((day for day, size in trial.population if size == 0), ''),
            survivors=len(trial.animals),
        ))
    return rows, days


if __name__ == '__main__':
    with ProcessPoolExecutor(3) as pool:
        results = list(pool.map(run, product((12, 24), range(6))))
    write('wet_season_budget.csv', [row for rows, _ in results for row in rows])
    write('wet_season_meals.csv', [row for _, days in results for row in days])
    write('wet_season_plants.csv',
          [row for n, weather in product((12, 24), range(6)) for row in plant_census(n, weather)])

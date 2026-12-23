"""Second-year rain recovery of maintenance meals for late 192 m founders."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product

from .dry_season_budget import MEAL_KG, edible_kg, meal_cells, shoots_kg
from .foraging import CELL_M, destinations
from .lone_travel import nearest_meal_m, start
from .spatial_check import write

RAIN_START = 365
RAIN_END = 425
RANGES_M = (16., 64.)


def local_meals(world, animal, range_m, residual=10.):
    if animal is None:
        return '', ''
    supply = world.plants[0].sum(axis=0)
    edible = (supply - residual).clip(min=0.) * CELL_M * CELL_M / 1000
    options = destinations(animal.row, animal.col, range_m, edible.shape)
    local = [float(edible[row, col]) for row, col, _ in options]
    return sum(value >= MEAL_KG for value in local), max(local)


def snapshot(world, ungrazed, stopped, animal, range_m):
    nearest = nearest_meal_m(world, animal) if animal is not None else ''
    meals_in_range, richest_in_range = local_meals(world, animal, range_m)
    return dict(
        grazed_shoots_kg=shoots_kg(world),
        ungrazed_shoots_kg=shoots_kg(ungrazed),
        stopped_shoots_kg=shoots_kg(stopped),
        grazed_edible_kg=edible_kg(world),
        ungrazed_edible_kg=edible_kg(ungrazed),
        stopped_edible_kg=edible_kg(stopped),
        grazed_meal_cells=meal_cells(world),
        ungrazed_meal_cells=meal_cells(ungrazed),
        stopped_meal_cells=meal_cells(stopped),
        nearest_meal_m=nearest,
        meal_within_range=nearest != '' and nearest <= range_m,
        meals_in_range=meals_in_range,
        richest_in_range_kg=richest_in_range,
    )


def run(task):
    weather = task
    rows, days = [], []
    for seed, range_m in product(range(2), RANGES_M):
        trial, ungrazed = start(24, weather, seed, range_m)
        while trial.world.day < RAIN_START:
            trial.run(1)
            ungrazed.run(1)
        alive_365 = len(trial.animals)
        opening_animal = trial.animals[0] if trial.animals else None
        stopped = trial.world.branch()
        opening = snapshot(trial.world, ungrazed, stopped, opening_animal, range_m)
        opening_condition = (
            opening_animal.tissue_mj / opening_animal.traits.tissue_capacity_mj
            if opening_animal is not None else ''
        )
        first_grazed_meal = ''
        first_stopped_meal = ''
        meal_days_while_alive = 0
        rain_intake = 0.
        while trial.world.day < RAIN_END:
            day = trial.world.day
            animal = trial.animals[0] if trial.animals else None
            state = snapshot(trial.world, ungrazed, stopped, animal, range_m)
            if state['grazed_meal_cells'] > 0 and first_grazed_meal == '':
                first_grazed_meal = day
            if state['stopped_meal_cells'] > 0 and first_stopped_meal == '':
                first_stopped_meal = day
            if animal is not None and state['grazed_meal_cells'] > 0:
                meal_days_while_alive += 1
            days.append(dict(
                n=24, weather=weather, seed=seed, range_m=range_m, day=day,
                herd=len(trial.animals), rain_intake_kg=0.,
                **state,
            ))
            trial.run(1)
            ungrazed.run(1)
            stopped.run(1)
            intake = sum(record['intake_kg'] for record in trial.history if record['day'] == trial.world.day)
            rain_intake += intake
            days[-1]['rain_intake_kg'] = intake
        extinction = next((day for day, size in trial.population if size == 0), '')
        rows.append(dict(
            n=24, weather=weather, seed=seed, range_m=range_m,
            alive_365=alive_365,
            condition_365=opening_condition,
            grazed_meals_365=opening['grazed_meal_cells'],
            ungrazed_meals_365=opening['ungrazed_meal_cells'],
            stopped_meals_365=opening['stopped_meal_cells'],
            grazed_shoots_365=opening['grazed_shoots_kg'],
            ungrazed_shoots_365=opening['ungrazed_shoots_kg'],
            first_grazed_meal_day=first_grazed_meal,
            first_stopped_meal_day=first_stopped_meal,
            meal_days_while_alive=meal_days_while_alive,
            rain_intake_kg=rain_intake,
            extinction_day=extinction,
            grazed_meals_425=meal_cells(trial.world),
            ungrazed_meals_425=meal_cells(ungrazed),
            stopped_meals_425=meal_cells(stopped),
            grazed_shoots_425=shoots_kg(trial.world),
            ungrazed_shoots_425=shoots_kg(ungrazed),
            stopped_shoots_425=shoots_kg(stopped),
            reachable_meal_before_death=any(
                row['herd'] == 1 and row['meal_within_range'] for row in days
                if row['seed'] == seed and row['range_m'] == range_m
            ),
        ))
    return rows, days


if __name__ == '__main__':
    with ProcessPoolExecutor(3) as pool:
        results = list(pool.map(run, range(6)))
    write('rain_meal_recovery.csv', [row for rows, _ in results for row in rows])
    write('rain_meal_days.csv', [row for _, days in results for row in days])

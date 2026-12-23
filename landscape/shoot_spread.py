"""Why recovering shoots stay below a meal-sized cell on the late founder landscapes."""
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from .dry_season_budget import MEAL_KG, edible_kg, meal_cells
from .foraging import CELL_M
from .lone_travel import start
from .partial_rain_intake import FOUNDERS, RANGE_M
from .rain_meal_recovery import RAIN_END, RAIN_START
from .spatial_check import write

CELL_M2 = CELL_M**2


def cell_edible(world, residual=10.):
    return np.maximum(0., world.plants[0].sum(axis=0) - residual) * CELL_M2 / 1000


def spread(world):
    edible = cell_edible(world)
    total = float(edible.sum())
    richest = float(edible.max())
    return dict(
        edible_kg=edible_kg(world),
        occupied_cells=int(np.count_nonzero(edible > 0)),
        richest_kg=richest,
        p90_kg=float(np.percentile(edible, 90)),
        meal_cells=meal_cells(world),
        richest_share=richest / total if total else 0.,
    )


def run_founder(seed_pair):
    weather, seed = seed_pair
    trial, ungrazed = start(24, weather, seed, RANGE_M)
    while trial.world.day < RAIN_START:
        trial.run(1)
        ungrazed.run(1)
    stopped = trial.world.branch()
    days = []
    first = dict(grazed='', stopped='', ungrazed='')
    while trial.world.day < RAIN_END:
        day = trial.world.day
        branches = dict(grazed=trial.world, ungrazed=ungrazed, stopped=stopped)
        row = dict(weather=weather, seed=seed, day=day, herd=len(trial.animals))
        for name, world in branches.items():
            stats = spread(world)
            for key, value in stats.items():
                row[f'{name}_{key}'] = value
            if first[name] == '' and stats['richest_kg'] >= MEAL_KG:
                first[name] = day
        days.append(row)
        if trial.animals:
            trial.run(1)
        else:
            trial.world.run(1)
        ungrazed.run(1)
        stopped.run(1)
    extinction = next(day for day, size in trial.population if size == 0)
    opening = days[0]
    death = next(row for row in days if row['day'] == extinction)
    summary = dict(
        weather=weather, seed=seed, range_m=RANGE_M,
        extinction_day=extinction,
        grazed_richest_365=opening['grazed_richest_kg'],
        ungrazed_richest_365=opening['ungrazed_richest_kg'],
        grazed_meals_365=opening['grazed_meal_cells'],
        ungrazed_meals_365=opening['ungrazed_meal_cells'],
        grazed_occupied_365=opening['grazed_occupied_cells'],
        ungrazed_occupied_365=opening['ungrazed_occupied_cells'],
        grazed_richest_share_365=opening['grazed_richest_share'],
        ungrazed_richest_share_365=opening['ungrazed_richest_share'],
        grazed_richest_death=death['grazed_richest_kg'],
        stopped_richest_death=death['stopped_richest_kg'],
        ungrazed_richest_death=death['ungrazed_richest_kg'],
        grazed_edible_death=death['grazed_edible_kg'],
        first_grazed_meal_day=first['grazed'],
        first_stopped_meal_day=first['stopped'],
        first_ungrazed_meal_day=first['ungrazed'],
    )
    return summary, days


if __name__ == '__main__':
    with ProcessPoolExecutor(2) as pool:
        results = list(pool.map(run_founder, FOUNDERS))
    write('shoot_spread.csv', [summary for summary, _ in results])
    write('shoot_spread_days.csv', [row for _, days in results for row in days])

"""Daily recovery of the richest depleted cell from day 365 to the meal crossing."""
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from .dry_season_budget import MEAL_KG
from .lone_travel import start
from .partial_rain_intake import FOUNDERS, RANGE_M
from .rain_meal_recovery import RAIN_END, RAIN_START
from .shoot_spread import cell_edible
from .spatial_check import write


def richest_cell(world):
    edible = cell_edible(world)
    row, col = np.unravel_index(int(np.argmax(edible)), edible.shape)
    return int(row), int(col), float(edible[row, col])


def run_founder(seed_pair):
    weather, seed = seed_pair
    trial, ungrazed = start(24, weather, seed, RANGE_M)
    while trial.world.day < RAIN_START:
        trial.run(1)
        ungrazed.run(1)
    stopped = trial.world.branch()
    row, col, opening = richest_cell(stopped)
    days = []
    previous = None
    first_stopped = ''
    first_grazed = ''
    while trial.world.day < RAIN_END:
        day = trial.world.day
        grazed = float(cell_edible(trial.world)[row, col])
        stopped_kg = float(cell_edible(stopped)[row, col])
        ungrazed_kg = float(cell_edible(ungrazed)[row, col])
        stopped_max = float(cell_edible(stopped).max())
        gain = '' if previous is None else stopped_kg - previous
        if first_stopped == '' and stopped_kg >= MEAL_KG:
            first_stopped = day
        if first_grazed == '' and grazed >= MEAL_KG:
            first_grazed = day
        days.append(dict(
            weather=weather, seed=seed, day=day, herd=len(trial.animals),
            row=row, col=col,
            grazed_kg=grazed, stopped_kg=stopped_kg, ungrazed_kg=ungrazed_kg,
            stopped_landscape_max_kg=stopped_max,
            stopped_gain_kg=gain,
            stopped_still_richest=stopped_kg >= stopped_max - 1e-12,
        ))
        previous = stopped_kg
        if trial.animals:
            trial.run(1)
        else:
            trial.world.run(1)
        ungrazed.run(1)
        stopped.run(1)
    extinction = next(day for day, size in trial.population if size == 0)
    gains = [row['stopped_gain_kg'] for row in days if row['stopped_gain_kg'] != '' and row['day'] <= first_stopped]
    death = next(row for row in days if row['day'] == extinction)
    summary = dict(
        weather=weather, seed=seed, range_m=RANGE_M,
        row=row, col=col,
        opening_kg=opening,
        gap_kg=MEAL_KG - opening,
        extinction_day=extinction,
        stopped_kg_death=death['stopped_kg'],
        grazed_kg_death=death['grazed_kg'],
        first_stopped_meal_day=first_stopped,
        first_grazed_meal_day=first_grazed,
        days_to_stopped_meal=int(first_stopped) - RAIN_START,
        days_after_death=int(first_stopped) - extinction,
        median_stopped_gain_kg=float(np.median(gains)),
        min_stopped_gain_kg=float(np.min(gains)),
        max_stopped_gain_kg=float(np.max(gains)),
        stopped_richest_dawns=sum(row['stopped_still_richest'] for row in days if row['day'] <= first_stopped),
        follow_dawns_to_meal=sum(1 for row in days if row['day'] <= first_stopped),
    )
    return summary, days


if __name__ == '__main__':
    with ProcessPoolExecutor(2) as pool:
        results = list(pool.map(run_founder, FOUNDERS))
    write('cell_recovery.csv', [summary for summary, _ in results])
    write('cell_recovery_days.csv', [row for _, days in results for row in days])

"""Whether the founder still occupies the cell that later crosses a meal after the tissue floor."""
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from .dry_season_budget import MEAL_KG
from .foraging import CELL_M
from .lone_travel import start
from .partial_rain_intake import FOUNDERS, RANGE_M
from .rain_meal_recovery import RAIN_END, RAIN_START
from .shoot_spread import cell_edible
from .spatial_check import write


def meal_cells(world):
    edible = cell_edible(world)
    hits = np.argwhere(edible >= MEAL_KG)
    return [(int(row), int(col), float(edible[row, col])) for row, col in hits]


def richest_cell(world):
    edible = cell_edible(world)
    row, col = np.unravel_index(int(np.argmax(edible)), edible.shape)
    return int(row), int(col), float(edible[row, col])


def distance_m(origin, target):
    return float(CELL_M * np.hypot(origin[0] - target[0], origin[1] - target[1]))


def nearest_meal(origin, meals):
    if not meals:
        return '', '', ''
    ranked = sorted(meals, key=lambda cell: (distance_m(origin, cell[:2]), -cell[2]))
    row, col, kg = ranked[0]
    return row, col, distance_m(origin, (row, col))


def run_founder(seed_pair):
    weather, seed = seed_pair
    trial, ungrazed = start(24, weather, seed, RANGE_M)
    while trial.world.day < RAIN_START:
        trial.run(1)
        ungrazed.run(1)
    stopped = trial.world.branch()
    days = []
    trap = None
    floor_day = ''
    first_trapped_day = ''
    first_stopped_meals = []
    first_grazed_meals = []
    first_stopped_meal_day = ''
    first_grazed_meal_day = ''
    while trial.world.day < RAIN_END:
        day = trial.world.day
        animal = trial.animals[0] if trial.animals else None
        occupied = (animal.row, animal.col) if animal is not None else trap
        grazed = cell_edible(trial.world)
        stopped_edible = cell_edible(stopped)
        grazed_meals = meal_cells(trial.world)
        stopped_meals = meal_cells(stopped)
        grazed_row, grazed_col, grazed_kg = richest_cell(trial.world)
        stopped_row, stopped_col, stopped_kg = richest_cell(stopped)
        if first_stopped_meal_day == '' and stopped_meals:
            first_stopped_meal_day = day
            first_stopped_meals = stopped_meals
        if first_grazed_meal_day == '' and grazed_meals:
            first_grazed_meal_day = day
            first_grazed_meals = grazed_meals
        nearest_stopped = nearest_meal(occupied, stopped_meals) if occupied is not None else ('', '', '')
        nearest_grazed = nearest_meal(occupied, grazed_meals) if occupied is not None else ('', '', '')
        days.append(dict(
            weather=weather, seed=seed, day=day, herd=len(trial.animals),
            row='' if animal is None else animal.row,
            col='' if animal is None else animal.col,
            tissue_mj='' if animal is None else animal.tissue_mj,
            occupied_row='' if occupied is None else occupied[0],
            occupied_col='' if occupied is None else occupied[1],
            occupied_grazed_kg='' if occupied is None else float(grazed[occupied]),
            occupied_stopped_kg='' if occupied is None else float(stopped_edible[occupied]),
            grazed_richest_row=grazed_row, grazed_richest_col=grazed_col, grazed_richest_kg=grazed_kg,
            stopped_richest_row=stopped_row, stopped_richest_col=stopped_col, stopped_richest_kg=stopped_kg,
            grazed_meal_cells=len(grazed_meals), stopped_meal_cells=len(stopped_meals),
            occupies_stopped_meal=bool(animal is not None and any(
                (animal.row, animal.col) == cell[:2] for cell in stopped_meals)),
            occupies_grazed_meal=bool(animal is not None and any(
                (animal.row, animal.col) == cell[:2] for cell in grazed_meals)),
            nearest_stopped_meal_row=nearest_stopped[0],
            nearest_stopped_meal_col=nearest_stopped[1],
            nearest_stopped_meal_m=nearest_stopped[2],
            nearest_grazed_meal_row=nearest_grazed[0],
            nearest_grazed_meal_col=nearest_grazed[1],
            nearest_grazed_meal_m=nearest_grazed[2],
        ))
        if trial.animals:
            trial.run(1)
            record = next(item for item in trial.history if item['day'] == trial.world.day)
            if floor_day == '' and record['condition'] <= 1e-10:
                floor_day = day
            if first_trapped_day == '' and record['distance_m'] == 0:
                first_trapped_day = day
                trap = (record['row'], record['col'])
        else:
            trial.world.run(1)
        ungrazed.run(1)
        stopped.run(1)
    extinction = next(day for day, size in trial.population if size == 0)
    trapped = next(row for row in days if row['day'] == first_trapped_day)
    last_alive = next(row for row in days if row['day'] == extinction - 1)
    occupied = (trapped['occupied_row'], trapped['occupied_col'])
    stopped_row, stopped_col, stopped_distance = nearest_meal(occupied, first_stopped_meals)
    grazed_row, grazed_col, grazed_distance = nearest_meal(occupied, first_grazed_meals)
    after_floor = [row for row in days if first_trapped_day <= row['day'] < extinction]
    trap_stopped_meal = next(
        (row['day'] for row in days if row['occupied_stopped_kg'] != '' and row['occupied_stopped_kg'] >= MEAL_KG),
        '',
    )
    trap_grazed_meal = next(
        (row['day'] for row in days if row['occupied_grazed_kg'] != '' and row['occupied_grazed_kg'] >= MEAL_KG),
        '',
    )
    summary = dict(
        weather=weather, seed=seed, range_m=RANGE_M,
        floor_day=floor_day,
        first_trapped_day=first_trapped_day,
        trap_row=occupied[0], trap_col=occupied[1],
        extinction_day=extinction,
        trapped_dawns=len(after_floor),
        occupied_cells_after_floor=len({(row['row'], row['col']) for row in after_floor}),
        occupied_grazed_kg_trapped=trapped['occupied_grazed_kg'],
        occupied_stopped_kg_trapped=trapped['occupied_stopped_kg'],
        occupied_grazed_kg_last_alive=last_alive['occupied_grazed_kg'],
        occupied_stopped_kg_last_alive=last_alive['occupied_stopped_kg'],
        first_stopped_meal_day=first_stopped_meal_day,
        first_stopped_meal_cells=len(first_stopped_meals),
        nearest_stopped_meal_row=stopped_row,
        nearest_stopped_meal_col=stopped_col,
        nearest_stopped_meal_m=stopped_distance,
        occupies_first_stopped_meal=any(
            (row['row'], row['col']) == cell[:2]
            for row in after_floor for cell in first_stopped_meals
        ),
        first_grazed_meal_day=first_grazed_meal_day,
        first_grazed_meal_cells=len(first_grazed_meals),
        nearest_grazed_meal_row=grazed_row,
        nearest_grazed_meal_col=grazed_col,
        nearest_grazed_meal_m=grazed_distance,
        occupies_first_grazed_meal=any(
            (row['row'], row['col']) == cell[:2]
            for row in after_floor for cell in first_grazed_meals
        ),
        trap_cell_first_stopped_meal_day=trap_stopped_meal,
        trap_cell_first_grazed_meal_day=trap_grazed_meal,
        dawns_occupying_a_meal=sum(row['occupies_stopped_meal'] or row['occupies_grazed_meal'] for row in after_floor),
    )
    return summary, days


if __name__ == '__main__':
    with ProcessPoolExecutor(2) as pool:
        results = list(pool.map(run_founder, FOUNDERS))
    write('floor_occupancy.csv', [summary for summary, _ in results])
    write('floor_occupancy_days.csv', [row for _, days in results for row in days])

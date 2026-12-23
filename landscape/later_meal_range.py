"""Whether later meal cells lie within 64 m of the trapped cell, and within the 16 m default."""
from concurrent.futures import ProcessPoolExecutor

from .floor_occupancy import distance_m, meal_cells, nearest_meal
from .lone_travel import start
from .partial_rain_intake import FOUNDERS, RANGE_M
from .rain_meal_recovery import RAIN_END, RAIN_START
from .spatial_check import write

DEFAULT_M = 16.


def range_counts(origin, meals):
    if origin is None or not meals:
        return dict(nearest_row='', nearest_col='', nearest_m='', within_16=0, within_64=0)
    row, col, nearest = nearest_meal(origin, meals)
    distances = [distance_m(origin, cell[:2]) for cell in meals]
    return dict(
        nearest_row=row, nearest_col=col, nearest_m=nearest,
        within_16=sum(distance <= DEFAULT_M for distance in distances),
        within_64=sum(distance <= RANGE_M for distance in distances),
    )


def first_day(days, predicate):
    return next((row['day'] for row in days if predicate(row)), '')


def run_founder(seed_pair):
    weather, seed = seed_pair
    trial, ungrazed = start(24, weather, seed, RANGE_M)
    while trial.world.day < RAIN_START:
        trial.run(1)
        ungrazed.run(1)
    stopped = trial.world.branch()
    days = []
    trap = None
    first_trapped_day = ''
    while trial.world.day < RAIN_END:
        day = trial.world.day
        animal = trial.animals[0] if trial.animals else None
        occupied = (animal.row, animal.col) if animal is not None else trap
        grazed_meals = meal_cells(trial.world)
        stopped_meals = meal_cells(stopped)
        grazed = range_counts(occupied, grazed_meals)
        stopped_range = range_counts(occupied, stopped_meals)
        days.append(dict(
            weather=weather, seed=seed, day=day, herd=len(trial.animals),
            trap_row='' if occupied is None else occupied[0],
            trap_col='' if occupied is None else occupied[1],
            grazed_meal_cells=len(grazed_meals),
            stopped_meal_cells=len(stopped_meals),
            grazed_nearest_row=grazed['nearest_row'],
            grazed_nearest_col=grazed['nearest_col'],
            grazed_nearest_m=grazed['nearest_m'],
            grazed_within_16=grazed['within_16'],
            grazed_within_64=grazed['within_64'],
            stopped_nearest_row=stopped_range['nearest_row'],
            stopped_nearest_col=stopped_range['nearest_col'],
            stopped_nearest_m=stopped_range['nearest_m'],
            stopped_within_16=stopped_range['within_16'],
            stopped_within_64=stopped_range['within_64'],
        ))
        if trial.animals:
            trial.run(1)
            record = next(item for item in trial.history if item['day'] == trial.world.day)
            if first_trapped_day == '' and record['distance_m'] == 0:
                first_trapped_day = day
                trap = (record['row'], record['col'])
        else:
            trial.world.run(1)
        ungrazed.run(1)
        stopped.run(1)
    extinction = next(day for day, size in trial.population if size == 0)
    alive = [row for row in days if row['day'] < extinction]
    first_stopped = first_day(days, lambda row: row['stopped_meal_cells'] > 0)
    first_grazed = first_day(days, lambda row: row['grazed_meal_cells'] > 0)
    stopped_open = next(row for row in days if row['day'] == first_stopped)
    grazed_open = next(row for row in days if row['day'] == first_grazed)
    summary = dict(
        weather=weather, seed=seed, range_m=RANGE_M, default_m=DEFAULT_M,
        trap_row=trap[0], trap_col=trap[1],
        first_trapped_day=first_trapped_day,
        extinction_day=extinction,
        alive_stopped_meals=max(row['stopped_meal_cells'] for row in alive),
        alive_grazed_meals=max(row['grazed_meal_cells'] for row in alive),
        first_stopped_meal_day=first_stopped,
        first_stopped_nearest_m=stopped_open['stopped_nearest_m'],
        first_stopped_within_16=stopped_open['stopped_within_16'],
        first_stopped_within_64=stopped_open['stopped_within_64'],
        first_stopped_within_64_day=first_day(days, lambda row: row['stopped_within_64'] > 0),
        first_stopped_within_16_day=first_day(days, lambda row: row['stopped_within_16'] > 0),
        first_grazed_meal_day=first_grazed,
        first_grazed_nearest_m=grazed_open['grazed_nearest_m'],
        first_grazed_within_16=grazed_open['grazed_within_16'],
        first_grazed_within_64=grazed_open['grazed_within_64'],
        first_grazed_within_64_day=first_day(days, lambda row: row['grazed_within_64'] > 0),
        first_grazed_within_16_day=first_day(days, lambda row: row['grazed_within_16'] > 0),
        stopped_meals_424=days[-1]['stopped_meal_cells'],
        stopped_within_16_424=days[-1]['stopped_within_16'],
        stopped_within_64_424=days[-1]['stopped_within_64'],
        grazed_meals_424=days[-1]['grazed_meal_cells'],
        grazed_within_16_424=days[-1]['grazed_within_16'],
        grazed_within_64_424=days[-1]['grazed_within_64'],
    )
    return summary, days


if __name__ == '__main__':
    with ProcessPoolExecutor(2) as pool:
        results = list(pool.map(run_founder, FOUNDERS))
    write('later_meal_range.csv', [summary for summary, _ in results])
    write('later_meal_range_days.csv', [row for _, days in results for row in days])

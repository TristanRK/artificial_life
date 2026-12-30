"""Paired one-bout and two-bout lifecycle controls."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product

from .forage_access import edible_stock
from .multiyear_trials import FOLLOW_DAYS, YEAR_DAYS, census
from .scenario import build, scenario
from .spatial_check import write


def live_animal_days(trial):
    days = 0
    previous = 0
    for _, size in trial.population:
        days += size
        previous = size
    return days or previous


def summarize(trial, founders, year):
    unmet = sum(record['unmet_mj'] for record in trial.history)
    travel = sum(record.get('distance_m', 0.) for record in trial.history)
    intake = sum(record['intake_kg'] for record in trial.history)
    animal_days = max(1, len(trial.history))
    full = census(trial, founders)
    return dict(
        survivors_365=year['survivors'],
        deaths_365=year['deaths'],
        survivors=full['survivors'],
        deaths=full['deaths'],
        extinction_day=full['extinction_day'],
        animal_days=len(trial.history),
        unmet_mj_per_animal_day=unmet / animal_days,
        travel_m=travel,
        intake_kg=intake,
        edible_kg=float(edible_stock(trial.world.plants).sum()),
    )


def run(task):
    n, weather, seed, bouts, buffer = task
    spec = scenario(n, weather, seed, False)
    trial, _, config = build(spec)
    trial.bouts = bouts
    trial.movement = type(trial.movement)('directed', travel_buffer_mj=buffer)
    founders = [str(i) for i in range(spec.founders)]
    trial.run(YEAR_DAYS)
    year = census(trial, founders)
    trial.run(FOLLOW_DAYS - YEAR_DAYS)
    row = dict(n=n, weather=weather, seed=seed, bouts=bouts, travel_buffer_mj=buffer,
               version=config['version'])
    row.update(summarize(trial, founders, year))
    return row


def paired(rows):
    index = {(row['n'], row['weather'], row['seed'], row['travel_buffer_mj'], row['bouts']): row
             for row in rows}
    pairs = []
    for n, weather, seed, buffer in product((12, 24), range(6), range(2), (0., .05)):
        one = index[n, weather, seed, buffer, 1]
        two = index[n, weather, seed, buffer, 2]
        pairs.append(dict(
            n=n, weather=weather, seed=seed, travel_buffer_mj=buffer,
            survivors_365_one=one['survivors_365'], survivors_365_two=two['survivors_365'],
            survivors_one=one['survivors'], survivors_two=two['survivors'],
            extinction_one=one['extinction_day'], extinction_two=two['extinction_day'],
            unmet_one=one['unmet_mj_per_animal_day'], unmet_two=two['unmet_mj_per_animal_day'],
            travel_one=one['travel_m'], travel_two=two['travel_m'],
            intake_one=one['intake_kg'], intake_two=two['intake_kg'],
            edible_one=one['edible_kg'], edible_two=two['edible_kg'],
        ))
    return pairs


if __name__ == '__main__':
    jobs = list(product((12, 24), range(6), range(2), (1, 2), (0., .05)))
    with ProcessPoolExecutor(3) as pool:
        rows = list(pool.map(run, jobs))
    write('milestone_b1_runs.csv', rows)
    write('milestone_b1_pairs.csv', paired(rows))
    one = [row for row in rows if row['bouts'] == 1]
    two = [row for row in rows if row['bouts'] == 2]
    print('runs', len(rows))
    print('survivors_365', sum(row['survivors_365'] for row in one), sum(row['survivors_365'] for row in two))
    print('survivors_730', sum(row['survivors'] for row in one), sum(row['survivors'] for row in two))
    print('mean unmet', 
          sum(row['unmet_mj_per_animal_day'] for row in one) / len(one),
          sum(row['unmet_mj_per_animal_day'] for row in two) / len(two))

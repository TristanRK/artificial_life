"""Paired one-bout and two-bout lifecycle controls."""
from concurrent.futures import ProcessPoolExecutor
from csv import DictReader
from itertools import product
from pathlib import Path

from .forage_access import edible_stock
from .multiyear_trials import FOLLOW_DAYS, YEAR_DAYS, census
from .scenario import build, scenario
from .spatial_check import write

ROOT = Path(__file__).resolve().parents[1]
HISTORICAL = ROOT / 'docs/landscape/seasonal/milestone_b1_runs.csv'
MATCHED_DAYS = (180, 240, 300)


def summarize(trial, founders, year, snapshots):
    unmet = sum(record['unmet_mj'] for record in trial.history)
    travel = sum(record.get('distance_m', 0.) for record in trial.history)
    intake = sum(record['intake_kg'] for record in trial.history)
    second_distance = sum(record.get('second_distance_m', 0.) for record in trial.history)
    second_intake = sum(record.get('second_intake_kg', 0.) for record in trial.history)
    saturated_travel = sum(
        record.get('second_distance_m', 0.)
        for record in trial.history
        if record.get('bout_intake_kg', 0.) + 1e-9 >= record.get('request_kg', 0.))
    animal_days = max(1, len(trial.history))
    full = census(trial, founders)
    row = dict(
        survivors_365=year['survivors'],
        deaths_365=year['deaths'],
        survivors=full['survivors'],
        deaths=full['deaths'],
        extinction_day=full['extinction_day'],
        animal_days=len(trial.history),
        unmet_mj_per_animal_day=unmet / animal_days,
        travel_m=travel,
        intake_kg=intake,
        second_distance_m=second_distance,
        second_intake_kg=second_intake,
        saturated_second_distance_m=saturated_travel,
        edible_kg=snapshots.get('extinction', float(edible_stock(trial.world.plants).sum())),
        edible_790_kg=float(edible_stock(trial.world.plants).sum()),
    )
    for day in MATCHED_DAYS:
        row[f'edible_{day}_kg'] = snapshots.get(day, '')
    return row


def run(task):
    n, weather, seed, bouts, buffer = task
    spec = scenario(n, weather, seed, False)
    trial, _, config = build(spec)
    trial.bouts = bouts
    trial.movement = type(trial.movement)('directed', travel_buffer_mj=buffer)
    config = dict(config, bouts=bouts, travel_buffer_mj=buffer,
                  rules=dict(config['rules'], feeding=(
                      'two bouts before the plant update' if bouts == 2
                      else 'one bout before the plant update')))
    trial.scenario = config
    founders = [str(i) for i in range(spec.founders)]
    snapshots = {}
    extinction_edible = None
    target = YEAR_DAYS
    while trial.world.day < spec.entry_day + FOLLOW_DAYS:
        if trial.animals:
            trial.run(1)
        else:
            trial.world.step()
        if trial.world.day in MATCHED_DAYS and trial.animals:
            snapshots[trial.world.day] = float(edible_stock(trial.world.plants).sum())
        if extinction_edible is None and not trial.animals:
            extinction_edible = float(edible_stock(trial.world.plants).sum())
        if trial.world.day == spec.entry_day + YEAR_DAYS:
            year = census(trial, founders)
    snapshots['extinction'] = extinction_edible if extinction_edible is not None else float(
        edible_stock(trial.world.plants).sum())
    row = dict(n=n, weather=weather, seed=seed, bouts=bouts, travel_buffer_mj=buffer,
               version=config['version'], bout_rule=config['rules']['feeding'])
    row.update(summarize(trial, founders, year, snapshots))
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
            edible_extinction_one=one['edible_kg'], edible_extinction_two=two['edible_kg'],
            edible_180_one=one['edible_180_kg'], edible_180_two=two['edible_180_kg'],
            edible_240_one=one['edible_240_kg'], edible_240_two=two['edible_240_kg'],
            edible_300_one=one['edible_300_kg'], edible_300_two=two['edible_300_kg'],
            second_distance_m=two['second_distance_m'],
            second_intake_kg=two['second_intake_kg'],
            saturated_second_distance_m=two['saturated_second_distance_m'],
        ))
    return pairs


def compare_controls(rows):
    with HISTORICAL.open() as handle:
        historical = {
            (int(row['n']), int(row['weather']), int(row['seed']), row['travel_buffer_mj'], row['bouts']): row
            for row in DictReader(handle)
        }
    mismatches = []
    for row in rows:
        if row['bouts'] != 1:
            continue
        expected = historical[row['n'], row['weather'], row['seed'], str(row['travel_buffer_mj']), '1']
        for field in ('survivors_365', 'survivors', 'extinction_day', 'animal_days'):
            if str(row[field]) != expected[field]:
                mismatches.append((row['n'], row['weather'], row['seed'], row['travel_buffer_mj'], field,
                                   row[field], expected[field]))
        for field in ('unmet_mj_per_animal_day', 'travel_m', 'intake_kg'):
            if abs(float(row[field]) - float(expected[field])) > 1e-8:
                mismatches.append((row['n'], row['weather'], row['seed'], row['travel_buffer_mj'], field,
                                   row[field], expected[field]))
    return mismatches


if __name__ == '__main__':
    jobs = list(product((12, 24), range(6), range(2), (1, 2), (0., .05)))
    with ProcessPoolExecutor(3) as pool:
        rows = list(pool.map(run, jobs))
    write('milestone_b1_corrected_runs.csv', rows)
    write('milestone_b1_corrected_pairs.csv', paired(rows))
    mismatches = compare_controls(rows)
    one = [row for row in rows if row['bouts'] == 1]
    two = [row for row in rows if row['bouts'] == 2]
    print('runs', len(rows))
    print('control mismatches', len(mismatches))
    print('survivors_365', sum(row['survivors_365'] for row in one), sum(row['survivors_365'] for row in two))
    print('survivors_730', sum(row['survivors'] for row in one), sum(row['survivors'] for row in two))
    print('saturated second distance', sum(row['saturated_second_distance_m'] for row in two))
    print('mean unmet',
          sum(row['unmet_mj_per_animal_day'] for row in one) / len(one),
          sum(row['unmet_mj_per_animal_day'] for row in two) / len(two))
    if mismatches:
        print(mismatches[:8])

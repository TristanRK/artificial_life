"""C3.1 seasonal classification, rainfall recovery and local stranding."""
from concurrent.futures import ProcessPoolExecutor
from csv import DictReader
from itertools import product
from pathlib import Path
import json

from .c1_feasibility import longest_streak
from .c2_access import run_arm
from .c3_feeding import (
    DISCOVERY, LOCAL_PATH_M, LOCAL_VISION_M, apply_path, charge_travel,
    choose_local_path, run_case, season, season_year, settle_and_step,
    withdrawal_days)
from .forage_access import MEAL_KG, edible_stock
from .foraging import Movement, destinations
from .multiyear_trials import FOLLOW_DAYS
from .scenario import build, scenario
from .spatial_check import write
from .weather import DEFAULTS, storms

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/landscape/seasonal'
VERSION = 'c3.1-seasonal-1'
C3_RUNS = OUT / 'milestone_c3_runs.csv'
C3_DAYS = OUT / 'milestone_c3_days.csv'
C3_WITHDRAWALS = OUT / 'milestone_c3_withdrawals.csv'
NUMERIC_DAY_KEYS = (
    'intake_kg', 'stock_kg', 'unpaid_maintenance_mj', 'paid_maintenance_mj',
    'reserve_mj', 'tissue_mj', 'request_kg',
)
DAILY_COMPARE_KEYS = (
    'weather', 'seed', 'arm', 'dawn_day', 'intake_kg', 'stock_kg', 'path',
    'cells_used', 'unpaid_maintenance_mj', 'reserve_mj', 'tissue_mj',
)
SHORTAGE_FIELDS = (
    'version', 'kind', 'weather', 'seed', 'arm', 'start', 'end', 'days',
    'start_phase', 'end_phase', 'crosses_boundary', 'unfinished', 'rain_mm',
    'first_rain_day', 'shoot_return_day', 'unmet_kg', 'first_paid_day',
    'reserve_recovery_day', 'tissue_recovery_day', 'sustained_maintenance_day',
)
WINDOWS = (
    ('wet', 60, 179),
    ('dry', 180, 364),
    ('wet', 365, 544),
    ('dry', 545, 729),
    ('wet', 730, 789),
)
REVIEW_COUNTS = {
    (0, 'richest'): (0, 0, 0, 15, 14),
    (0, 'proportional'): (0, 0, 0, 11, 15),
    (1, 'richest'): (0, 3, 2, 12, 12),
    (1, 'proportional'): (0, 0, 0, 15, 13),
    (2, 'richest'): (0, 0, 0, 11, 15),
    (2, 'proportional'): (0, 0, 0, 8, 16),
    (3, 'richest'): (0, 43, 60, 0, 0),
    (3, 'proportional'): (0, 32, 59, 0, 0),
    (4, 'richest'): (0, 43, 14, 0, 0),
    (4, 'proportional'): (0, 34, 13, 0, 0),
    (5, 'richest'): (0, 42, 10, 0, 0),
    (5, 'proportional'): (0, 28, 10, 0, 0),
}
TISSUE_CAPACITY = 185. * 0.1 * 26.36
RESERVE_CAPACITY = 100.05


def rain_mm(weather, day, wet_days=None, events=None, annual=None):
    wet_days = DEFAULTS['wet_days'] if wet_days is None else wet_days
    events = DEFAULTS['events'] if events is None else events
    annual = DEFAULTS['annual'] if annual is None else annual
    year, offset = divmod(day, 365)
    fraction = storms(weather, year, events, wet_days)[offset]
    return annual * fraction


def first_rain_day(weather, start, end):
    return next((day for day in range(start, end + 1) if rain_mm(weather, day) > 1e-12), '')


def filled(row):
    return {field: row.get(field, '') for field in SHORTAGE_FIELDS}


def same_value(left, right, key):
    if key in NUMERIC_DAY_KEYS:
        return abs(float(left) - float(right)) <= 1e-7
    if left in (None, '') and right in (None, ''):
        return True
    return str(left) == str(right)


def window_counts(rows):
    counts = []
    for phase, start, end in WINDOWS:
        counts.append(sum(row['short'] and start <= int(row['dawn_day']) <= end for row in rows))
    return tuple(counts)


def annotate(row):
    day = int(row['dawn_day'])
    row = dict(row)
    row['version'] = VERSION
    row['year'] = season_year(day)
    row['phase'] = season(day)
    row['season'] = season(day)
    if 'weather' in row:
        row['rain_mm'] = rain_mm(int(row['weather']), day)
    return row


def episodes(rows, flag_key, day_key='dawn_day'):
    found = []
    current = None
    for row in rows:
        flag = row[flag_key] in (True, 'True', 'true')
        day = int(row[day_key])
        if flag and current is None:
            current = dict(start=day, end=day, days=1, rows=[row])
        elif flag:
            current['end'] = day
            current['days'] += 1
            current['rows'].append(row)
        elif current is not None:
            found.append(current)
            current = None
    if current is not None:
        current['unfinished'] = True
        found.append(current)
    for item in found:
        item.setdefault('unfinished', False)
        item['start_phase'] = season(item['start'])
        item['end_phase'] = season(item['end'])
        item['crosses_boundary'] = item['start_phase'] != item['end_phase'] or (
            season_year(item['start']) != season_year(item['end']))
    return found


def recovery_after(days, start_index, paid_key, reserve_key, tissue_key):
    first_paid = ''
    reserve_day = ''
    tissue_day = ''
    sustained = ''
    paid_run = 0
    for row in days[start_index:]:
        paid = float(row[paid_key]) <= 1e-8
        if paid and first_paid == '':
            first_paid = int(row['dawn_day'])
        if float(row[reserve_key]) + 1e-8 >= RESERVE_CAPACITY and reserve_day == '':
            reserve_day = int(row['dawn_day'])
        if float(row[tissue_key]) + 1e-8 >= TISSUE_CAPACITY and tissue_day == '':
            tissue_day = int(row['dawn_day'])
        paid_run = paid_run + 1 if paid else 0
        if paid_run >= 14 and sustained == '':
            sustained = int(row['dawn_day'])
    return dict(
        first_paid_day=first_paid,
        reserve_recovery_day=reserve_day,
        tissue_recovery_day=tissue_day,
        sustained_maintenance_day=sustained,
        unfinished=first_paid == '' or sustained == '' or tissue_day == '',
    )


def compare_original_runs(summaries):
    with C3_RUNS.open() as handle:
        original = {
            (row['weather'], row['seed'], row['arm']): row
            for row in DictReader(handle)
        }
    mismatches = []
    for row in summaries:
        expected = original[str(row['weather']), str(row['seed']), row['arm']]
        for field in ('extinction_day', 'survivors', 'live_dawns'):
            left = '' if row[field] is None else str(row[field])
            if left != expected[field]:
                mismatches.append((row['weather'], row['seed'], row['arm'], field, left, expected[field]))
        if abs(float(row['intake_kg']) - float(expected['intake_kg'])) > 1e-8:
            mismatches.append((row['weather'], row['seed'], row['arm'], 'intake_kg'))
    return mismatches


def compare_original_days(days):
    with C3_DAYS.open() as handle:
        original = list(DictReader(handle))
    mismatches = []
    if len(original) != len(days):
        return [('length', len(days), len(original))]
    for left, right in zip(days, original):
        for key in DAILY_COMPARE_KEYS:
            if not same_value(left[key], right[key], key):
                mismatches.append((left['weather'], left['seed'], left['arm'], left['dawn_day'], key))
    return mismatches


def compare_original_withdrawals(results):
    with C3_WITHDRAWALS.open() as handle:
        original = {
            (row['weather'], row['seed'], row['policy']): row
            for row in DictReader(handle)
        }
    mismatches = []
    for item in results:
        summary = item['summary']
        expected = original[str(summary['weather']), str(summary['seed']), summary['policy']]
        for field in ('short_days', 'longest_shortage', 'first_shortage'):
            if str(summary[field]) != expected[field]:
                mismatches.append((summary['weather'], summary['seed'], summary['policy'], field,
                                   summary[field], expected[field]))
        if abs(float(summary['unmet_kg']) - float(expected['unmet_kg'])) > 1e-8:
            mismatches.append((summary['weather'], summary['seed'], summary['policy'], 'unmet_kg'))
        if abs(float(summary['carryover_365_kg']) - float(expected['carryover_365_kg'])) > 1e-7:
            mismatches.append((summary['weather'], summary['seed'], summary['policy'], 'carryover_365_kg'))
        if abs(float(summary['carryover_730_kg']) - float(expected['carryover_730_kg'])) > 1e-7:
            mismatches.append((summary['weather'], summary['seed'], summary['policy'], 'carryover_730_kg'))
    return mismatches


def duplicate_daily(days):
    rows = []
    arms = sorted({row['arm'] for row in days})
    for weather, arm in product(range(6), arms):
        left = [row for row in days if int(row['weather']) == weather and int(row['seed']) == 0 and row['arm'] == arm]
        right = [row for row in days if int(row['weather']) == weather and int(row['seed']) == 1 and row['arm'] == arm]
        same = len(left) == len(right)
        if same:
            for a, b in zip(left, right):
                for key in DAILY_COMPARE_KEYS:
                    if key in ('weather', 'seed', 'arm'):
                        continue
                    if not same_value(a[key], b[key], key):
                        same = False
        rows.append(dict(weather=weather, arm=arm, daily_match=same, days_0=len(left), days_1=len(right)))
    return rows


def paired_outcomes(summaries, baseline):
    rows = []
    controls = {
        'baseline_one_bout': {(row['weather'], row['seed']): row for row in baseline},
        'unlimited_global': {
            (int(row['weather']), int(row['seed'])): row
            for row in summaries if row['arm'] == 'unlimited'
        },
    }
    for control_name, control in controls.items():
        for arm in ('cap_1', 'cap_2', 'cap_3', 'unlimited', 'local_route'):
            if control_name == 'unlimited_global' and arm == 'unlimited':
                continue
            for weather, placement in DISCOVERY:
                treated = next(row for row in summaries
                               if int(row['weather']) == weather and int(row['seed']) == placement
                               and row['arm'] == arm)
                matched = control[weather, placement]
                treated_alive = int(treated['survivors']) > 0
                control_alive = int(matched['survivors']) > 0
                if treated_alive and control_alive:
                    outcome = 'both_survive'
                elif (not treated_alive) and (not control_alive):
                    outcome = 'both_die'
                elif treated_alive and not control_alive:
                    outcome = 'rescue'
                else:
                    outcome = 'harm'
                rows.append(dict(
                    version=VERSION, weather=weather, placement=placement,
                    control=control_name, treatment=arm, outcome=outcome,
                    control_survivors=int(matched['survivors']),
                    treatment_survivors=int(treated['survivors']),
                    control_extinction=matched['extinction_day'],
                    treatment_extinction=treated['extinction_day'],
                ))
    return rows


def local_stock(world, animal, residual=10.):
    stock = edible_stock(world.plants, residual)
    local = 0.
    best = 0.
    for row, col, _ in destinations(animal.row, animal.col, LOCAL_VISION_M, world.z.shape):
        value = float(stock[row, col])
        local += value
        best = max(best, value)
    return float(stock.sum()), local, best


def trace_local(weather, placement):
    spec = scenario(24, weather, placement, False, founders=1)
    trial, _, _ = build(spec)
    trial.movement = Movement('directed', vision_m=LOCAL_VISION_M, travel_m=LOCAL_PATH_M)
    rows = []
    while trial.animals and trial.world.day < spec.entry_day + FOLLOW_DAYS:
        animal = trial.animals[0]
        dawn = trial.world.day
        global_kg, local_kg, best_local = local_stock(trial.world, animal, trial.residual)
        choice = choose_local_path(trial.world, animal, trial.residual, trial.movement)
        energy = animal.reserve_mj + animal.tissue_mj
        dawn_row, dawn_col = animal.row, animal.col
        moved, _ = charge_travel(animal, choice['travel_mj'])
        end_row, end_col = choice['path'][-1]
        moved = type(moved)(moved.name, end_row, end_col, moved.reserve_mj, moved.traits,
                            moved.failures, moved.tissue_loss_mj, moved.juvenile, moved.adult_body_kg)
        intake, strategy, cells = apply_path(trial.world, choice['path'], choice['request'], trial.residual)
        record = settle_and_step(trial, moved, choice['request'], intake, strategy, choice['travel_mj'],
                                 animal.reserve_mj, animal.tissue_mj)
        rows.append(dict(
            version=VERSION, weather=weather, seed=placement, dawn_day=dawn,
            year=season_year(dawn), phase=season(dawn), rain_mm=rain_mm(weather, dawn),
            row=dawn_row, col=dawn_col, end_row=end_row, end_col=end_col,
            global_edible_kg=global_kg, local_edible_kg=local_kg, best_local_cell_kg=best_local,
            affordable_paths=choice['considered'], path_length_m=choice['length_m'],
            path=' '.join(f'{row}:{col}' for row, col in choice['path']),
            dawn_energy_mj=energy, dawn_reserve_mj=animal.reserve_mj, dawn_tissue_mj=animal.tissue_mj,
            intake_kg=intake, request_kg=choice['request'], cells_used=len(cells),
            unpaid_maintenance_mj=record['unmet_mj'], reserve_mj=record['reserve_mj'],
            tissue_mj=record['tissue_mj'],
        ))
    return rows


def compare_stranding(stranding):
    with C3_DAYS.open() as handle:
        original = [row for row in DictReader(handle)
                    if row['weather'] == '5' and row['seed'] == '1' and row['arm'] == 'local_route']
    mismatches = []
    if len(original) != len(stranding):
        return [('length', len(stranding), len(original))]
    for left, right in zip(stranding, original):
        for key in ('dawn_day', 'intake_kg', 'stock_kg', 'path'):
            left_key = 'global_edible_kg' if key == 'stock_kg' else key
            if not same_value(left[left_key], right[key], 'intake_kg' if key in ('intake_kg', 'stock_kg') else key):
                mismatches.append((left['dawn_day'], key, left[left_key], right[key]))
    return mismatches


def contrast_weather3():
    result = withdrawal_days((3, 0, 'richest'))
    rows = []
    for row in result['days']:
        day = int(row['dawn_day'])
        if 300 <= day <= 430:
            rows.append(dict(
                version=VERSION, weather=3, policy='richest', dawn_day=day,
                year=season_year(day), phase=season(day), rain_mm=rain_mm(3, day),
                stock_kg=row['stock_kg'], unmet_kg=row['unmet_kg'], short=row['short'],
            ))
    return rows


def shortage_report(withdrawal_results, animal_days):
    rows = []
    for item in withdrawal_results:
        summary = item['summary']
        days = [annotate(dict(row, short=row['short'])) for row in item['days']]
        for episode in episodes(days, 'short'):
            rain_during = sum(rain_mm(summary['weather'], day) for day in range(episode['start'], episode['end'] + 1))
            after = [row for row in days if int(row['dawn_day']) > episode['end']]
            stock_return = next((int(row['dawn_day']) for row in after
                                 if float(row['stock_kg']) + 1e-9 >= MEAL_KG), '')
            rows.append(filled(dict(
                version=VERSION, kind='withdrawal', weather=summary['weather'],
                seed=summary['seed'], arm=summary['policy'],
                start=episode['start'], end=episode['end'], days=episode['days'],
                start_phase=episode['start_phase'], end_phase=episode['end_phase'],
                crosses_boundary=episode['crosses_boundary'],
                unfinished=episode['unfinished'],
                rain_mm=rain_during,
                first_rain_day=first_rain_day(summary['weather'], episode['start'], episode['end']),
                shoot_return_day=stock_return,
                unmet_kg=sum(float(row['unmet_kg']) for row in episode['rows']),
            )))
    grouped = {}
    for row in animal_days:
        grouped.setdefault((row['weather'], row['seed'], row['arm']), []).append(row)
    for key, days in grouped.items():
        flagged = [dict(row, unpaid=float(row['unpaid_maintenance_mj']) > 1e-8) for row in days]
        for episode in episodes(flagged, 'unpaid'):
            start_index = next(i for i, row in enumerate(days) if int(row['dawn_day']) == episode['start'])
            recovery = recovery_after(
                days, start_index + episode['days'],
                'unpaid_maintenance_mj', 'reserve_mj', 'tissue_mj')
            rain_during = sum(rain_mm(int(key[0]), day) for day in range(episode['start'], episode['end'] + 1))
            rows.append(filled(dict(
                version=VERSION, kind='animal', weather=key[0], seed=key[1], arm=key[2],
                start=episode['start'], end=episode['end'], days=episode['days'],
                start_phase=episode['start_phase'], end_phase=episode['end_phase'],
                crosses_boundary=episode['crosses_boundary'],
                unfinished=episode['unfinished'] or recovery['unfinished'],
                rain_mm=rain_during,
                first_rain_day=first_rain_day(int(key[0]), episode['start'], episode['end']),
                first_paid_day=recovery['first_paid_day'],
                reserve_recovery_day=recovery['reserve_recovery_day'],
                tissue_recovery_day=recovery['tissue_recovery_day'],
                sustained_maintenance_day=recovery['sustained_maintenance_day'],
            )))
    return rows


if __name__ == '__main__':
    arms = ('cap_1', 'cap_2', 'cap_3', 'unlimited', 'local_route')
    jobs = [(weather, placement, arm) for weather, placement in DISCOVERY for arm in arms]
    withdrawal_jobs = [(weather, placement, policy)
                       for weather, placement in DISCOVERY for policy in ('proportional', 'richest')]
    baseline_jobs = [(weather, placement, 'baseline') for weather, placement in DISCOVERY]
    with ProcessPoolExecutor(3) as pool:
        cases = list(pool.map(run_case, jobs))
        withdrawals = list(pool.map(withdrawal_days, withdrawal_jobs))
        baselines = list(pool.map(run_arm, baseline_jobs))
    summaries = [item['summary'] for item in cases]
    days = [annotate(row) for item in cases for row in item['days']]
    withdrawal_days_rows = [annotate(row) for item in withdrawals for row in item['days']]
    baseline = [dict(item['summary'], weather=item['summary']['weather'],
                     seed=item['summary']['seed']) for item in baselines]
    run_mismatches = compare_original_runs(summaries)
    day_mismatches = compare_original_days(days)
    withdrawal_mismatches = compare_original_withdrawals(withdrawals)
    duplicates = duplicate_daily(days)
    pairs = paired_outcomes(summaries, baseline)
    shortages = shortage_report(withdrawals, days)
    stranding = trace_local(5, 1)
    stranding_mismatches = compare_stranding(stranding)
    contrast = contrast_weather3()
    review = []
    for weather, policy in REVIEW_COUNTS:
        sample = [row for row in withdrawal_days_rows
                  if int(row['weather']) == weather and int(row['seed']) == 0 and row['policy'] == policy]
        counts = window_counts(sample)
        review.append(dict(
            weather=weather, policy=policy, counts=counts,
            match=counts == REVIEW_COUNTS[weather, policy],
            unmet_kg=sum(float(row['unmet_kg']) for row in sample),
            longest=longest_streak([row['short'] in (True, 'True') for row in sample]),
            carryover_365=next(float(row['stock_kg']) for row in sample if int(row['dawn_day']) == 365),
            carryover_730=next(float(row['stock_kg']) for row in sample if int(row['dawn_day']) == 730),
        ))
    write('milestone_c31_days.csv', days)
    write('milestone_c31_withdrawals.csv', withdrawal_days_rows)
    write('milestone_c31_shortages.csv', shortages)
    write('milestone_c31_pairs.csv', pairs)
    write('milestone_c31_duplicates.csv', duplicates)
    write('milestone_c31_stranding.csv', stranding)
    write('milestone_c31_weather3.csv', contrast)
    report = dict(
        version=VERSION,
        review_matches=all(row['match'] for row in review),
        review=review,
        run_mismatches=run_mismatches,
        day_mismatches=len(day_mismatches),
        withdrawal_mismatches=withdrawal_mismatches,
        stranding_mismatches=stranding_mismatches,
        global_daily_duplicates=all(row['daily_match'] for row in duplicates if row['arm'] != 'local_route'),
        local_daily_duplicates=all(row['daily_match'] for row in duplicates if row['arm'] == 'local_route'),
        first_shortage_phases=sorted({
            next(item['start_phase'] for item in shortages
                 if item['kind'] == 'withdrawal'
                 and int(item['weather']) == weather
                 and int(item['seed']) == 0
                 and item['arm'] == policy)
            for weather, policy in REVIEW_COUNTS
        }),
        stranding_last=stranding[-1] if stranding else None,
        stranding_dawn_227=next((row for row in stranding if int(row['dawn_day']) == 227), None),
        pair_counts={
            outcome: sum(row['outcome'] == outcome for row in pairs)
            for outcome in ('both_survive', 'both_die', 'rescue', 'harm')
        },
        wet_shortage_days=sum(row['short'] in (True, 'True') and row['phase'] == 'wet'
                              for row in withdrawal_days_rows if int(row['seed']) == 0),
        shortage_days=sum(row['short'] in (True, 'True') for row in withdrawal_days_rows if int(row['seed']) == 0),
        reserved_weather=[6, 7],
        defaults=dict(bouts=1, travel_m=16, vision_m=16, exploration=0.1),
    )
    (OUT / 'milestone_c31_summary.json').write_text(json.dumps(report, indent=2, default=str) + '\n')
    print(json.dumps({
        'review_matches': report['review_matches'],
        'run_mismatches': len(run_mismatches),
        'day_mismatches': report['day_mismatches'],
        'withdrawal_mismatches': len(withdrawal_mismatches),
        'stranding_mismatches': len(stranding_mismatches),
        'global_daily_duplicates': report['global_daily_duplicates'],
        'local_daily_duplicates': report['local_daily_duplicates'],
        'pair_counts': report['pair_counts'],
        'wet_shortage_days': report['wet_shortage_days'],
        'shortage_days': report['shortage_days'],
        'first_shortage_phases': report['first_shortage_phases'],
        'stranding_dawn_227': report['stranding_dawn_227'],
        'review': review,
    }, indent=2, default=str))

"""C2 access, meal pooling and withdrawal diagnostics."""
from concurrent.futures import ProcessPoolExecutor
from csv import DictReader
from itertools import product
from pathlib import Path
import json
import math

import numpy as np

from .c1_feasibility import first_true, longest_streak
from .forage_access import MEAL_KG, edible_stock, withdraw_global
from .foraging import CELL_M, Movement, destinations
from .grazing import settle
from .multiyear_trials import FOLLOW_DAYS, census
from .scenario import build, scenario
from .spatial_check import write

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/landscape/seasonal'
C1_DAYS = OUT / 'milestone_c1_days.csv'
C1_RUNS = OUT / 'milestone_c1_runs.csv'
VERSION = 'c2-access-1'
CELL_M2 = CELL_M ** 2
DISCOVERY = tuple(product(range(6), range(2)))
ARMS = (
    'baseline',
    'directed_zero_explore_16',
    'free_travel_16',
    'free_grid_272',
    'pooled_request',
)
REVIEW_FREE = {
    (0, 0): 382, (0, 1): 379, (1, 0): 366, (1, 1): 363,
    (2, 0): 378, (2, 1): 380, (3, 0): 321, (3, 1): 319,
    (4, 0): 328, (4, 1): 331, (5, 0): 336, (5, 1): 333,
}
REVIEW_BASE = {
    (0, 0): 372, (0, 1): 350, (1, 0): 336, (1, 1): 322,
    (2, 0): 342, (2, 1): 321, (3, 0): 300, (3, 1): 306,
    (4, 0): 315, (4, 1): 290, (5, 0): 291, (5, 1): 298,
}
REVIEW_WITHDRAWAL = {0: 719, 1: 715, 2: 722, 3: 333, 4: 331, 5: 337}
REVIEW_NO_CELL = {
    (0, 0): 52, (0, 1): 58, (1, 0): 54, (1, 1): 54,
    (2, 0): 60, (2, 1): 61, (3, 0): 45, (3, 1): 47,
    (4, 0): 50, (4, 1): 55, (5, 0): 55, (5, 1): 55,
}


def arm_movement(arm):
    if arm == 'baseline':
        return Movement('directed', vision_m=16., travel_m=16.)
    if arm == 'directed_zero_explore_16':
        return Movement('directed', vision_m=16., travel_m=16., exploration=0.)
    if arm == 'free_travel_16':
        return Movement('directed', vision_m=16., travel_m=16., exploration=0., cost_per_kg_m=0.)
    if arm in ('free_grid_272', 'pooled_request'):
        return Movement('directed', vision_m=272., travel_m=272., exploration=0., cost_per_kg_m=0.)
    raise ValueError('Unknown C2 arm')


def debit_cell(plants, row, col, amount, residual=10.):
    shoots = plants[0, :, row, col]
    total = float(shoots.sum())
    available = max(0., total - residual) * CELL_M2 / 1000
    taken = min(available, amount)
    if taken <= 0 or total <= 0:
        return 0., np.zeros_like(shoots)
    fractions = shoots / total
    remaining = np.maximum(0., shoots - fractions * taken * 1000 / CELL_M2)
    plants[0, :, row, col] = remaining
    return taken, fractions * taken


def cell_order(stock):
    rows, cols = stock.shape
    return sorted((( -float(stock[row, col]), row, col)
                   for row in range(rows) for col in range(cols)))


def withdraw_richest(plants, demand, residual=10.):
    """Remove a fixed edible meal from the richest cells first."""
    stock = edible_stock(plants, residual)
    remaining = demand
    taken = 0.
    for _, row, col in cell_order(stock):
        if remaining <= 1e-15:
            break
        bite, _ = debit_cell(plants, row, col, remaining, residual)
        taken += bite
        remaining -= bite
    return taken


def pool_request(world, animal, residual=10.):
    """Take one animal request from the richest cells, without a travel debit."""
    request = animal.request()
    stock = edible_stock(world.plants, residual)
    remaining = request
    intake = 0.
    strategy = np.zeros(world.plants.shape[1])
    cells = []
    for _, row, col in cell_order(stock):
        if remaining <= 1e-15:
            break
        bite, mix = debit_cell(world.plants, row, col, remaining, residual)
        if bite <= 0:
            continue
        intake += bite
        strategy += mix
        remaining -= bite
        cells.append((row, col, bite))
    return request, intake, strategy, cells


def opportunities(world, animal, movement, residual=10.):
    stock = edible_stock(world.plants, residual)
    energy = animal.reserve_mj + animal.tissue_mj
    unit = animal.mass_kg * movement.cost_per_kg_m
    reach = movement.travel_m
    in_range = []
    affordable = []
    for row, col, distance in destinations(animal.row, animal.col, reach, world.z.shape):
        value = float(stock[row, col])
        in_range.append(value)
        if distance * unit <= energy + 1e-12:
            affordable.append(value)
    return dict(
        total_kg=float(stock.sum()),
        best_cell_kg=float(stock.max()) if stock.size else 0.,
        best_range_kg=max(in_range) if in_range else 0.,
        best_affordable_kg=max(affordable) if affordable else 0.,
        zero_energy=energy <= 1e-8,
    )


def run_arm(task):
    weather, placement, arm = task
    spec = scenario(24, weather, placement, False, founders=1)
    trial, _, config = build(spec)
    trial.movement = arm_movement(arm)
    end_day = spec.entry_day + FOLLOW_DAYS
    days = []
    first_deficit = ''
    first_zero = ''
    while trial.world.day < end_day and trial.animals:
        animal = trial.animals[0]
        dawn = trial.world.day
        opp = opportunities(trial.world, animal, trial.movement, trial.residual)
        if opp['zero_energy'] and first_zero == '':
            first_zero = dawn
        before_plants = trial.world.plants.copy()
        if arm == 'pooled_request':
            request, intake, strategy, cells = pool_request(trial.world, animal, trial.residual)
            updated, settled = settle(animal, intake, trial.movement, request_kg=request)
            trial.animals = [updated]
            record = dict(
                day=trial.world.day + 1, name=animal.name, request_kg=request, intake_kg=intake,
                travel_mj=0., spent_mj=settled['spent_mj'], unmet_mj=settled['unmet_mj'],
                assimilated_mj=settled['assimilated_mj'], dawn_mj=animal.reserve_mj,
                reserve_mj=settled['reserve_mj'], dawn_tissue_mj=animal.tissue_mj,
                tissue_mj=settled['tissue_mj'], heat_mj=settled['heat_mj'],
                maintenance_mj=animal.traits.maintenance_mj, cells=len(cells),
            )
            for index, tag in enumerate(trial.world.strategies):
                record[tag + '_kg'] = float(strategy[index])
            records = [record]
            shoot_before = float(before_plants[0].sum() * CELL_M2 / 1000)
            shoot_after = float(trial.world.plants[0].sum() * CELL_M2 / 1000)
            if abs(shoot_before - shoot_after - intake) > 1e-8:
                raise ArithmeticError('Pooled meal mass closure failed')
            error = (record['dawn_mj'] + record['assimilated_mj'] - record['travel_mj']
                     - record['spent_mj'] - record['reserve_mj']
                     + record['dawn_tissue_mj'] - record['tissue_mj'] - record['heat_mj'])
            if abs(error) > 1e-10:
                raise ArithmeticError('Pooled meal energy closure failed')
        else:
            trial.run(1)
            record = trial.history[-1]
            records = [record]
            request = record['request_kg']
            intake = record['intake_kg']
        if arm == 'pooled_request':
            trial.world.step()
            if trial.starvation_days is not None:
                trial.apply_starvation(records)
            trial.history.extend(records)
            trial.population.append((trial.world.day, len(trial.animals)))
        if intake + 1e-9 < MEAL_KG and first_deficit == '':
            first_deficit = dawn
        days.append(dict(
            version=VERSION, weather=weather, seed=placement, arm=arm, dawn_day=dawn,
            zero_energy=opp['zero_energy'],
            total_kg=opp['total_kg'], best_cell_kg=opp['best_cell_kg'],
            best_range_kg=opp['best_range_kg'], best_affordable_kg=opp['best_affordable_kg'],
            total_covers=opp['total_kg'] + 1e-9 >= MEAL_KG,
            best_cell_covers=opp['best_cell_kg'] + 1e-9 >= MEAL_KG,
            best_range_covers=opp['best_range_kg'] + 1e-9 >= MEAL_KG,
            best_affordable_covers=opp['best_affordable_kg'] + 1e-9 >= MEAL_KG,
            request_kg=request, intake_kg=intake,
            travel_mj=record.get('travel_mj', 0.),
            paid_maintenance_mj=record.get('spent_mj', 0.),
            unmet_mj=record.get('unmet_mj', 0.),
            required_maintenance_mj=record.get('spent_mj', 0.) + record.get('unmet_mj', 0.),
            maintenance_mj=record.get('spent_mj', 0.) + record.get('unmet_mj', 0.),
        ))
    full = census(trial, ['0'])
    mobile = [row for row in days if not row['zero_energy']]
    summary = dict(
        version=VERSION, weather=weather, seed=placement, arm=arm,
        extinction_day=full['extinction_day'], survivors=full['survivors'],
        live_dawns=len(days),
        zero_energy_dawns=sum(row['zero_energy'] for row in days),
        mobile_dawns=len(mobile),
        first_deficit=first_deficit, first_zero_energy=first_zero,
        request_kg=sum(row['request_kg'] for row in days),
        intake_kg=sum(row['intake_kg'] for row in days),
        travel_mj=sum(row['travel_mj'] for row in days),
        paid_maintenance_mj=sum(row['paid_maintenance_mj'] for row in days),
        required_maintenance_mj=sum(row['required_maintenance_mj'] for row in days),
        maintenance_mj=sum(row['required_maintenance_mj'] for row in days),
        unmet_mj=sum(row['unmet_mj'] for row in days),
        mobile_total_short=sum(not row['total_covers'] for row in mobile),
        mobile_best_cell_short=sum(row['total_covers'] and not row['best_cell_covers'] for row in mobile),
        mobile_range_short=sum(row['best_cell_covers'] and not row['best_range_covers'] for row in mobile),
        mobile_affordable_short=sum(
            row['best_range_covers'] and not row['best_affordable_covers'] for row in mobile),
        all_dawn_no_full_cell=sum(not row['best_cell_covers'] for row in days),
        mobile_no_full_cell=sum(not row['best_cell_covers'] for row in mobile),
        bouts=1, founders=1, n=24,
    )
    return dict(config=config, summary=summary, days=days)


def withdrawal_run(task):
    weather, placement, policy = task
    spec = scenario(24, weather, placement, False, founders=1)
    _, world, config = build(spec)
    demand = MEAL_KG
    end_day = spec.entry_day + FOLLOW_DAYS
    days = []
    while world.day < end_day:
        dawn = world.day
        stock = float(edible_stock(world.plants).sum())
        taken = (withdraw_richest(world.plants, demand) if policy == 'richest'
                 else withdraw_global(world.plants, demand))
        world.step()
        days.append(dict(
            version=VERSION, weather=weather, seed=placement, policy=policy,
            dawn_day=dawn, edible_kg=stock, taken_kg=taken,
            unmet_kg=max(0., demand - taken),
            short=taken + 1e-9 < demand,
        ))
    flags = [row['short'] for row in days]
    dawn_days = [row['dawn_day'] for row in days]
    carry_365 = next(row['edible_kg'] for row in days if row['dawn_day'] == 365)
    carry_730 = next(row['edible_kg'] for row in days if row['dawn_day'] == 730)
    return dict(
        version=VERSION, weather=weather, seed=placement, policy=policy,
        demand_kg=demand, unmet_kg=sum(row['unmet_kg'] for row in days),
        short_days=sum(flags), longest_shortage=longest_streak(flags),
        first_shortage=first_true(dawn_days, flags),
        carryover_365_kg=carry_365, carryover_730_kg=carry_730,
        covers=sum(flags) == 0, config=config,
    )


def classify_c1_herds(path=C1_DAYS):
    flagged = mixed = mobile = 0
    with path.open() as handle:
        for row in DictReader(handle):
            if row['mobile_access_short'] != 'True':
                continue
            flagged += 1
            zero = int(float(row['zero_energy_animals']))
            live = int(float(row['live']))
            if zero and zero < live:
                mixed += 1
            elif zero == 0:
                mobile += 1
    return dict(flagged_herd_days=flagged, mixed_herd_days=mixed, fully_mobile_herd_days=mobile)


def corrected_c1_decision(runs_path=C1_RUNS):
    with runs_path.open() as handle:
        rows = [row for row in DictReader(handle) if row['n'] == '24' and row['founders'] == '1']
    survivors = sum(int(row['survivors_730']) > 0 for row in rows)
    extinctions = sum(row['extinction_day'] != '' for row in rows)
    ungrazed = sum(row['ungrazed_covers_fixed'] == 'True' for row in rows)
    replenished = sum(row['replenished_covers_fixed'] == 'True' for row in rows)
    withdrawal = sum(row['withdrawal_covers_fixed'] == 'True' for row in rows)
    mixed = 0 < survivors < len(rows)
    return dict(
        decision='sustained_supply_unresolved',
        reason=('Ungrazed daily stock and the replenished return are not a consumptive schedule. '
                'Proportional withdrawal failed on every low-density run. '
                'C2 tests access, meal size and a second withdrawal policy.'),
        low_density_runs=len(rows),
        ungrazed_daily_stock_cover=ungrazed,
        replenished_cover=replenished,
        proportional_withdrawal_cover=withdrawal,
        survivors=survivors,
        extinctions=extinctions,
        mixed_survival=mixed,
        review='docs/landscape/seasonal/MilestoneC1Review.md',
    )


def review_table(summaries, withdrawals):
    rows = []
    index = {(row['weather'], row['seed'], row['arm']): row for row in summaries}
    withdrawal = {(row['weather'], row['seed']): row for row in withdrawals if row['policy'] == 'proportional'}
    for weather, placement in DISCOVERY:
        base = index[weather, placement, 'baseline']
        free = index[weather, placement, 'free_grid_272']
        rows.append(dict(
            weather=weather, placement=placement,
            baseline_extinction=base['extinction_day'],
            free_travel_extinction=free['extinction_day'],
            first_withdrawal_shortage=withdrawal[weather, placement]['first_shortage'],
            free_travel_no_full_cell=free['all_dawn_no_full_cell'],
            baseline_match=str(base['extinction_day']) == str(REVIEW_BASE[weather, placement]),
            free_match=str(free['extinction_day']) == str(REVIEW_FREE[weather, placement]),
            withdrawal_match=str(withdrawal[weather, placement]['first_shortage']) == str(
                REVIEW_WITHDRAWAL[weather]),
            no_cell_match=free['mobile_no_full_cell'] == REVIEW_NO_CELL[weather, placement],
        ))
    return rows


def decide(summaries, withdrawals):
    pooled = [row for row in summaries if row['arm'] == 'pooled_request']
    free = [row for row in summaries if row['arm'] == 'free_grid_272']
    pooled_survivors = sum(row['survivors'] > 0 for row in pooled)
    free_survivors = sum(row['survivors'] > 0 for row in free)
    richest_fail = sum(not row['covers'] for row in withdrawals if row['policy'] == 'richest')
    proportional_fail = sum(not row['covers'] for row in withdrawals if row['policy'] == 'proportional')
    paired_rescue = pooled_survivors > 0
    withdrawal_failure = bool(richest_fail and proportional_fail)
    if paired_rescue and withdrawal_failure:
        decision = 'report_rescue_and_withdrawal_failure_separately'
        reason = ('Pooling rescued survival on at least one case, and both fixed '
                  'withdrawal policies also failed.')
    elif paired_rescue:
        decision = 'investigate_feasible_local_routes'
        reason = 'Pooling the request across cells rescued survival on at least one discovery case.'
    elif withdrawal_failure:
        decision = 'quantify_seasonal_deficits_and_review_standing_dry_evidence'
        reason = 'Pooling did not rescue survival, and both fixed withdrawal policies failed.'
    else:
        decision = 'review_mixed_access_and_withdrawal_results'
        reason = 'Pooling and withdrawal outcomes did not fall into one decision branch.'
    return dict(
        decision=decision, reason=reason,
        paired_rescue=paired_rescue, withdrawal_failure=withdrawal_failure,
        pooled_survivors=pooled_survivors, free_grid_survivors=free_survivors,
        richest_failed_runs=richest_fail, proportional_failed_runs=proportional_fail,
        pooled_extinctions=sum(row['extinction_day'] != '' for row in pooled),
        mean_pooled_extinction=_mean_extinction(pooled),
        mean_free_extinction=_mean_extinction(free),
    )


def _mean_extinction(rows):
    values = [int(row['extinction_day']) for row in rows if row['extinction_day'] != '']
    return sum(values) / len(values) if values else ''


def weather_report(summaries, withdrawals):
    rows = []
    for weather in range(6):
        arms = {arm: [row for row in summaries if row['weather'] == weather and row['arm'] == arm]
                for arm in ARMS}
        rich = [row for row in withdrawals if row['weather'] == weather and row['policy'] == 'richest']
        prop = [row for row in withdrawals if row['weather'] == weather and row['policy'] == 'proportional']
        rows.append(dict(
            version=VERSION, weather=weather,
            baseline_survivors=sum(row['survivors'] for row in arms['baseline']),
            pooled_survivors=sum(row['survivors'] for row in arms['pooled_request']),
            free_grid_survivors=sum(row['survivors'] for row in arms['free_grid_272']),
            mean_baseline_extinction=_mean_extinction(arms['baseline']),
            mean_pooled_extinction=_mean_extinction(arms['pooled_request']),
            mean_free_extinction=_mean_extinction(arms['free_grid_272']),
            richest_unmet_kg=sum(row['unmet_kg'] for row in rich) / len(rich),
            proportional_unmet_kg=sum(row['unmet_kg'] for row in prop) / len(prop),
            richest_longest_shortage=sum(row['longest_shortage'] for row in rich) / len(rich),
            proportional_longest_shortage=sum(row['longest_shortage'] for row in prop) / len(prop),
            richest_carryover_365_kg=sum(row['carryover_365_kg'] for row in rich) / len(rich),
            proportional_carryover_365_kg=sum(row['carryover_365_kg'] for row in prop) / len(prop),
            early_baseline_death=sum(
                row['extinction_day'] != '' and int(row['extinction_day']) < 365
                for row in arms['baseline']),
        ))
    return rows


if __name__ == '__main__':
    herds = classify_c1_herds()
    corrected = corrected_c1_decision()
    arm_jobs = [(weather, placement, arm) for weather, placement in DISCOVERY for arm in ARMS]
    withdrawal_jobs = [(weather, placement, policy)
                       for weather, placement in DISCOVERY for policy in ('proportional', 'richest')]
    with ProcessPoolExecutor(3) as pool:
        arm_results = list(pool.map(run_arm, arm_jobs))
        withdrawals = list(pool.map(withdrawal_run, withdrawal_jobs))
    summaries = [item['summary'] for item in arm_results]
    days = [row for item in arm_results for row in item['days']]
    table = review_table(summaries, withdrawals)
    weather = weather_report(summaries, withdrawals)
    decision = decide(summaries, withdrawals)
    write('milestone_c2_runs.csv', summaries)
    write('milestone_c2_days.csv', days)
    write('milestone_c2_withdrawals.csv', [{k: v for k, v in row.items() if k != 'config'}
                                           for row in withdrawals])
    write('milestone_c2_review_table.csv', table)
    write('milestone_c2_weather.csv', weather)
    report = dict(
        version=VERSION,
        c1_herds=herds,
        c1_corrected_decision=corrected,
        review_matches=all(row['baseline_match'] and row['free_match']
                           and row['withdrawal_match'] and row['no_cell_match'] for row in table),
        review_table=table,
        decision=decision,
        weather=weather,
        defaults=dict(bouts=1, travel_m=16, vision_m=16, exploration=0.1, pooled_in_app=False),
        reserved_weather=[6, 7],
    )
    (OUT / 'milestone_c2_summary.json').write_text(json.dumps(report, indent=2, default=str) + '\n')
    print(json.dumps({
        'review_matches': report['review_matches'],
        'c1_herds': herds,
        'decision': decision,
        'weather': weather,
    }, indent=2, default=str))

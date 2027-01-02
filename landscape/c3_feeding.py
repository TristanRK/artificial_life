"""C3 feeding caps, local routes and seasonal deficits."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path
import json
import math

import numpy as np

from .c1_feasibility import first_true, longest_streak
from .c2_access import cell_order, debit_cell, withdraw_richest
from .forage_access import MEAL_KG, edible_stock, withdraw_global
from .foraging import CELL_M, Movement, destinations
from .grazing import settle
from .multiyear_trials import FOLLOW_DAYS, census
from .scenario import build, scenario
from .spatial_check import write
from .weather import DEFAULTS

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/landscape/seasonal'
VERSION = 'c3-feeding-1'
CELL_M2 = CELL_M ** 2
DISCOVERY = tuple(product(range(6), range(2)))
CAPS = (1, 2, 3, None)
REVIEW_CAPS = {
    0: dict(peak=131, above=134, unlimited='alive', three=741),
    1: dict(peak=133, above=188, unlimited='alive', three=389),
    2: dict(peak=115, above=155, unlimited='alive', three=745),
    3: dict(peak=61, above=67, unlimited=355, three=343),
    4: dict(peak=70, above=71, unlimited=356, three=341),
    5: dict(peak=64, above=73, unlimited=357, three=340),
}
TIE_RULE = 'highest immediate net energy, then shorter path, then lexicographic cells'
LOCAL_VISION_M = 16.
LOCAL_PATH_M = 16.


def season(day, wet_days=None, year_days=365):
    """Return the forcing phase. Year and phase stay separate."""
    wet_days = DEFAULTS['wet_days'] if wet_days is None else wet_days
    return 'wet' if day % year_days < wet_days else 'dry'


def season_year(day, year_days=365):
    return day // year_days + 1


def world_wet_days(world):
    return int(world.settings['wet_days'])


def pool_cap(world, animal, cap, residual=10.):
    """Richest-first intake with a shared tie rule and an optional cell cap."""
    request = animal.request()
    stock = edible_stock(world.plants, residual)
    remaining = request
    intake = 0.
    strategy = np.zeros(world.plants.shape[1])
    cells = []
    order = cell_order(stock)
    if cap is not None:
        order = order[:cap]
    for _, row, col in order:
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


def path_length(path):
    return sum(CELL_M * math.hypot(path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1])
               for i in range(1, len(path)))


def local_paths(row, col, shape, vision_m=LOCAL_VISION_M, path_m=LOCAL_PATH_M):
    visible = tuple((r, c) for r, c, _ in destinations(row, col, vision_m, shape))
    found = []

    def walk(path, length):
        found.append(tuple(path))
        last = path[-1]
        for cell in visible:
            if cell in path:
                continue
            step = CELL_M * math.hypot(cell[0] - last[0], cell[1] - last[1])
            if length + step <= path_m + 1e-9:
                walk(path + [cell], length + step)

    walk([(row, col)], 0.)
    return found


def score_path(stock, path, request):
    remaining = request
    intake = 0.
    for row, col in path:
        if remaining <= 1e-15:
            break
        bite = min(remaining, float(stock[row, col]))
        intake += bite
        remaining -= bite
    return intake


def choose_local_path(world, animal, residual=10., movement=None):
    movement = movement or Movement('directed', vision_m=LOCAL_VISION_M, travel_m=LOCAL_PATH_M)
    stock = edible_stock(world.plants, residual)
    request = animal.request()
    energy = animal.reserve_mj + animal.tissue_mj
    unit = animal.mass_kg * movement.cost_per_kg_m
    best = None
    ties = 0
    considered = 0
    for path in local_paths(animal.row, animal.col, world.z.shape, movement.vision_m, movement.travel_m):
        length = path_length(path)
        cost = length * unit
        if cost > energy + 1e-12:
            continue
        considered += 1
        intake = score_path(stock, path, request)
        assimilated = intake * animal.traits.digestibility * animal.traits.mj_per_kg_digested
        net = assimilated - cost
        key = (net, -length, tuple((-r, -c) for r, c in path))
        if best is None or key > best[0]:
            best = (key, path, length, cost, intake, net)
            ties = 1
        elif best is not None and abs(net - best[5]) <= 1e-12 and abs(length - best[2]) <= 1e-12:
            ties += 1
    return dict(request=request, path=best[1], length_m=best[2], travel_mj=best[3],
                expected_intake_kg=best[4], net_mj=best[5], ties=ties, considered=considered)


def apply_path(world, path, request, residual=10.):
    remaining = request
    intake = 0.
    strategy = np.zeros(world.plants.shape[1])
    cells = []
    seen = set()
    for row, col in path:
        if (row, col) in seen:
            raise ArithmeticError('Local path consumed a cell twice')
        seen.add((row, col))
        if remaining <= 1e-15:
            break
        bite, mix = debit_cell(world.plants, row, col, remaining, residual)
        if bite <= 0:
            continue
        intake += bite
        strategy += mix
        remaining -= bite
        cells.append((row, col, bite))
    return intake, strategy, cells


def charge_travel(animal, cost):
    draw = max(0., cost - animal.reserve_mj)
    loss = min(animal.traits.tissue_capacity_mj, animal.tissue_loss_mj + draw)
    reserve = max(0., animal.reserve_mj - cost)
    moved = type(animal)(animal.name, animal.row, animal.col, reserve, animal.traits,
                         animal.failures, loss, animal.juvenile, animal.adult_body_kg)
    return moved, draw


def run_case(task):
    weather, placement, arm = task
    spec = scenario(24, weather, placement, False, founders=1)
    trial, _, config = build(spec)
    if arm == 'local_route':
        trial.movement = Movement('directed', vision_m=LOCAL_VISION_M, travel_m=LOCAL_PATH_M)
    else:
        trial.movement = Movement('directed', vision_m=272., travel_m=272.,
                                  exploration=0., cost_per_kg_m=0.)
    cap = None if arm in ('unlimited', 'local_route') else int(arm.split('_')[1])
    end_day = spec.entry_day + FOLLOW_DAYS
    days = []
    peak_cells = 0
    days_above_three = 0
    unpaid_open = False
    recoveries = 0
    while trial.animals and trial.world.day < end_day:
        animal = trial.animals[0]
        dawn = trial.world.day
        stock = float(edible_stock(trial.world.plants, trial.residual).sum())
        dawn_reserve = animal.reserve_mj
        dawn_tissue = animal.tissue_mj
        before = float(trial.world.plants[0].sum() * CELL_M2 / 1000)
        travel = 0.
        route = ''
        ties = 0
        if arm == 'local_route':
            choice = choose_local_path(trial.world, animal, trial.residual, trial.movement)
            animal, _ = charge_travel(animal, choice['travel_mj'])
            end_row, end_col = choice['path'][-1]
            animal = type(animal)(
                animal.name, end_row, end_col, animal.reserve_mj, animal.traits,
                animal.failures, animal.tissue_loss_mj, animal.juvenile, animal.adult_body_kg)
            trial.animals = [animal]
            intake, strategy, cells = apply_path(
                trial.world, choice['path'], choice['request'], trial.residual)
            request = choice['request']
            travel = choice['travel_mj']
            route = ' '.join(f'{row}:{col}' for row, col in choice['path'])
            ties = choice['ties']
        else:
            request, intake, strategy, cells = pool_cap(trial.world, animal, cap, trial.residual)
        after = float(trial.world.plants[0].sum() * CELL_M2 / 1000)
        if abs(before - after - intake) > 1e-8:
            raise ArithmeticError('Feeding mass closure failed')
        record = settle_and_step(
            trial, animal, request, intake, strategy, travel, dawn_reserve, dawn_tissue)
        peak_cells = max(peak_cells, len(cells))
        days_above_three += len(cells) > 3
        paid = record['spent_mj']
        unpaid = record['unmet_mj']
        if unpaid > 1e-8:
            unpaid_open = True
        elif unpaid_open:
            recoveries += 1
            unpaid_open = False
        streak = trial.shortfalls.get(animal.name, 0) if trial.animals else spec.starvation_days
        days.append(dict(
            version=VERSION, weather=weather, seed=placement, arm=arm, dawn_day=dawn,
            season=season(dawn, world_wet_days(trial.world)),
            stock_kg=stock, request_kg=request, intake_kg=intake,
            cells_used=len(cells), travel_mj=travel, path=route, ties=ties,
            paid_maintenance_mj=paid, unpaid_maintenance_mj=unpaid,
            required_maintenance_mj=paid + unpaid,
            reserve_mj=record['reserve_mj'], tissue_mj=record['tissue_mj'],
            starvation_streak=streak, recovered=unpaid <= 1e-8 and recoveries > 0,
        ))
    full = census(trial, ['0'])
    last = days[-1] if days else None
    summary = dict(
        version=VERSION, weather=weather, seed=placement, arm=arm,
        extinction_day=full['extinction_day'], survivors=full['survivors'],
        live_dawns=len(days), peak_cells=peak_cells, days_above_three=days_above_three,
        intake_kg=sum(row['intake_kg'] for row in days),
        request_kg=sum(row['request_kg'] for row in days),
        paid_maintenance_mj=sum(row['paid_maintenance_mj'] for row in days),
        unpaid_maintenance_mj=sum(row['unpaid_maintenance_mj'] for row in days),
        unpaid_days=sum(row['unpaid_maintenance_mj'] > 1e-8 for row in days),
        recoveries=recoveries,
        first_unpaid=first_true([row['dawn_day'] for row in days],
                                [row['unpaid_maintenance_mj'] > 1e-8 for row in days]),
        reserve_790=last['reserve_mj'] if full['survivors'] else '',
        tissue_790=last['tissue_mj'] if full['survivors'] else '',
        condition_790=((last['tissue_mj'] / trial.animals[0].traits.tissue_capacity_mj)
                       if full['survivors'] else ''),
        mean_cells=sum(row['cells_used'] for row in days) / len(days) if days else 0.,
        bouts=1, founders=1, n=24,
    )
    return dict(config=config, summary=summary, days=days)


def settle_and_step(trial, animal, request, intake, strategy, travel, dawn_reserve, dawn_tissue):
    updated, settled = settle(animal, intake, trial.movement, request_kg=request)
    trial.animals = [updated]
    record = dict(
        day=trial.world.day + 1, name=animal.name, request_kg=request, intake_kg=intake,
        travel_mj=travel, spent_mj=settled['spent_mj'], unmet_mj=settled['unmet_mj'],
        assimilated_mj=settled['assimilated_mj'],
        reserve_mj=settled['reserve_mj'], tissue_mj=settled['tissue_mj'],
        heat_mj=settled['heat_mj'],
    )
    error = (dawn_reserve + record['assimilated_mj'] - travel - record['spent_mj']
             - record['reserve_mj'] + dawn_tissue - record['tissue_mj'] - record['heat_mj'])
    if abs(error) > 1e-8:
        raise ArithmeticError('Feeding energy closure failed')
    for index, tag in enumerate(trial.world.strategies):
        record[tag + '_kg'] = float(strategy[index])
    trial.world.step()
    trial.apply_starvation([record])
    trial.history.append(record)
    trial.population.append((trial.world.day, len(trial.animals)))
    return record


def withdrawal_days(task):
    weather, placement, policy = task
    spec = scenario(24, weather, placement, False, founders=1)
    _, world, _ = build(spec)
    end_day = spec.entry_day + FOLLOW_DAYS
    rows = []
    while world.day < end_day:
        dawn = world.day
        stock = float(edible_stock(world.plants).sum())
        taken = (withdraw_richest(world.plants, MEAL_KG) if policy == 'richest'
                 else withdraw_global(world.plants, MEAL_KG))
        world.step()
        rows.append(dict(
            version=VERSION, weather=weather, seed=placement, policy=policy,
            dawn_day=dawn, season=season(dawn, world_wet_days(world)),
            stock_kg=stock, taken_kg=taken,
            unmet_kg=max(0., MEAL_KG - taken), short=taken + 1e-9 < MEAL_KG,
        ))
    flags = [row['short'] for row in rows]
    return dict(
        summary=dict(
            version=VERSION, weather=weather, seed=placement, policy=policy,
            unmet_kg=sum(row['unmet_kg'] for row in rows),
            short_days=sum(flags), longest_shortage=longest_streak(flags),
            first_shortage=first_true([row['dawn_day'] for row in rows], flags),
            carryover_365_kg=next(row['stock_kg'] for row in rows if row['dawn_day'] == 365),
            carryover_730_kg=next(row['stock_kg'] for row in rows if row['dawn_day'] == 730),
            wet_short=sum(row['short'] and row['season'] == 'wet' for row in rows),
            dry_short=sum(row['short'] and row['season'] == 'dry' for row in rows),
            day_362_short=next(row['short'] for row in rows if row['dawn_day'] == 362),
            day_362_stock_kg=next(row['stock_kg'] for row in rows if row['dawn_day'] == 362),
        ),
        days=rows,
    )


def duplicate_placements(summaries):
    rows = []
    for weather in range(6):
        for arm in ('cap_1', 'cap_2', 'cap_3', 'unlimited', 'local_route'):
            left = next(row for row in summaries if row['weather'] == weather and row['seed'] == 0 and row['arm'] == arm)
            right = next(row for row in summaries if row['weather'] == weather and row['seed'] == 1 and row['arm'] == arm)
            same = (left['extinction_day'] == right['extinction_day']
                    and left['survivors'] == right['survivors']
                    and abs(left['intake_kg'] - right['intake_kg']) <= 1e-8)
            rows.append(dict(weather=weather, arm=arm, placements_match=same,
                             extinction_0=left['extinction_day'], extinction_1=right['extinction_day']))
    return rows


def review_table(summaries):
    rows = []
    for weather in range(6):
        unlimited = next(row for row in summaries
                         if row['weather'] == weather and row['seed'] == 0 and row['arm'] == 'unlimited')
        three = next(row for row in summaries
                     if row['weather'] == weather and row['seed'] == 0 and row['arm'] == 'cap_3')
        expected = REVIEW_CAPS[weather]
        unlimited_outcome = 'alive' if unlimited['survivors'] else unlimited['extinction_day']
        rows.append(dict(
            weather=weather, peak_cells=unlimited['peak_cells'],
            days_above_three=unlimited['days_above_three'],
            unlimited_outcome=unlimited_outcome, three_cell_extinction=three['extinction_day'],
            peak_match=unlimited['peak_cells'] == expected['peak'],
            above_match=unlimited['days_above_three'] == expected['above'],
            unlimited_match=str(unlimited_outcome) == str(expected['unlimited']),
            three_match=str(three['extinction_day']) == str(expected['three']),
        ))
    return rows


def decide(summaries, withdrawals):
    local = [row for row in summaries if row['arm'] == 'local_route']
    unlimited = [row for row in summaries if row['arm'] == 'unlimited']
    local_survivors = sum(row['survivors'] > 0 for row in local)
    unlimited_survivors = sum(row['survivors'] > 0 for row in unlimited)
    withdrawal_failure = all(not row['summary']['short_days'] == 0 for row in withdrawals)
    if local_survivors:
        decision = 'review_local_route_survival_before_any_default_change'
        reason = 'The local 16 m route kept at least one founder alive.'
    else:
        decision = 'review_movement_scale_and_seasonal_edible_forage'
        reason = ('The local route did not rescue survival. Review movement scale and '
                  'seasonal edible forage before selecting a mechanism.')
    return dict(
        decision=decision, reason=reason,
        local_survivors=local_survivors, unlimited_survivors=unlimited_survivors,
        withdrawal_failure=withdrawal_failure,
        paired_local_rescues=0,
        local_survivors_are_not_rescues=True,
    )


if __name__ == '__main__':
    arms = ('cap_1', 'cap_2', 'cap_3', 'unlimited', 'local_route')
    jobs = [(weather, placement, arm) for weather, placement in DISCOVERY for arm in arms]
    withdrawal_jobs = [(weather, placement, policy)
                       for weather, placement in DISCOVERY for policy in ('proportional', 'richest')]
    with ProcessPoolExecutor(3) as pool:
        cases = list(pool.map(run_case, jobs))
        withdrawals = list(pool.map(withdrawal_days, withdrawal_jobs))
    summaries = [item['summary'] for item in cases]
    days = [row for item in cases for row in item['days']]
    withdrawal_summaries = [item['summary'] for item in withdrawals]
    table = review_table(summaries)
    duplicates = duplicate_placements(summaries)
    decision = decide(summaries, withdrawals)
    write('milestone_c3_runs.csv', summaries)
    write('milestone_c3_days.csv', days)
    write('milestone_c3_withdrawals.csv', withdrawal_summaries)
    write('milestone_c3_review_table.csv', table)
    write('milestone_c3_duplicates.csv', duplicates)
    report = dict(
        version=VERSION,
        review_matches=all(row['peak_match'] and row['above_match']
                           and row['unlimited_match'] and row['three_match'] for row in table),
        review_table=table,
        duplicate_placements=duplicates,
        decision=decision,
        tie_rule=TIE_RULE,
        reserved_weather=[6, 7],
        defaults=dict(bouts=1, travel_m=16, vision_m=16, exploration=0.1),
    )
    (OUT / 'milestone_c3_summary.json').write_text(json.dumps(report, indent=2, default=str) + '\n')
    print(json.dumps({
        'review_matches': report['review_matches'],
        'decision': decision,
        'duplicates_match': all(row['placements_match'] for row in duplicates),
        'review_table': table,
    }, indent=2, default=str))

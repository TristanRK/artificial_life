"""C1 resource feasibility on the one-bout lifecycle control."""
from concurrent.futures import ProcessPoolExecutor
from csv import DictReader
from itertools import product
from pathlib import Path
import json

from .forage_access import (
    MEAL_KG, compare_day, edible_stock, restore_shoots, withdraw_shoots)
from .foraging import CELL_M
from .multiyear_trials import FOLLOW_DAYS, YEAR_DAYS, census, run as census_run
from .scenario import build, scenario
from .spatial_check import write

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/landscape/seasonal'
CENSUS = OUT / 'multiyear_trials.csv'
B1_CONTROLS = OUT / 'milestone_b1_corrected_runs.csv'
VERSION = 'c1-resource-1'
TREATMENTS = ((12, 1), (12, 4), (24, 1), (24, 4), (24, 16))
DISCOVERY_WEATHER = tuple(range(6))
CONFIRMATION_WEATHER = (6, 7)
PLACEMENTS = (0, 1)
FIXED_DAYS = (180, 365, 425, 730, 790)
DRY_END_DAYS = (365, 730)
EQUAL_DENSITY = (((12, 1), (24, 4)), ((12, 4), (24, 16)))
CELL_M2 = CELL_M ** 2


def season(day):
    if day < 180:
        return 'wet'
    if day < 365:
        return 'dry'
    return 'next_rain'


def shoot_kg(world):
    return float(world.plants[0].sum() * CELL_M2 / 1000)


def edible_kg(world):
    return float(edible_stock(world.plants).sum())


def longest_streak(flags):
    longest = current = 0
    for flag in flags:
        current = current + 1 if flag else 0
        longest = max(longest, current)
    return longest


def first_true(days, flags):
    return next((day for day, flag in zip(days, flags) if flag), '')


def demand_kg(founders):
    return founders * MEAL_KG


def run(task):
    n, founders, weather, seed = task
    spec = scenario(n, weather, seed, False, founders=founders)
    trial, ungrazed, config = build(spec)
    withdrawn = ungrazed.branch()
    replenished = ungrazed.branch()
    demand = config['demand_kg']
    area = config['area_ha']
    end_day = spec.entry_day + FOLLOW_DAYS
    days = []
    snapshots = {track: {} for track in ('grazed', 'ungrazed', 'withdrawal', 'replenished')}
    shoot_snapshots = {track: {} for track in ('grazed', 'ungrazed')}
    extinction_edible = None
    extinction_ungrazed = None
    survivors_365 = None
    while trial.world.day < end_day:
        dawn = trial.world.day
        live = len(trial.animals)
        live_demand = live * MEAL_KG
        grazed_edible = edible_kg(trial.world)
        ungrazed_edible = edible_kg(ungrazed)
        withdrawal_edible = edible_kg(withdrawn)
        replenished_edible = edible_kg(replenished)
        zero_energy = sum(
            animal.reserve_mj + animal.tissue_mj <= 1e-8 for animal in trial.animals)
        mobile = live - zero_energy
        access = compare_day(trial.world.plants, trial.animals, trial.residual, trial.movement) if live else None
        before = len(trial.history)
        if trial.animals:
            trial.run(1)
            realized = sum(record['intake_kg'] for record in trial.history[before:])
        else:
            trial.world.step()
            realized = 0.
        ungrazed.step()
        taken, _ = withdraw_shoots(withdrawn.plants, demand)
        withdrawn.step()
        replenished_taken, debit = withdraw_shoots(replenished.plants, demand)
        debit_kg = float(debit.sum() * CELL_M2 / 1000)
        replenished.step()
        restored = restore_shoots(replenished.plants, debit)
        post_extinction = live == 0
        if extinction_edible is None and not trial.animals:
            extinction_edible = edible_kg(trial.world)
            extinction_ungrazed = edible_kg(ungrazed)
        row = dict(
            version=VERSION,
            n=n, founders=founders, weather=weather, seed=seed,
            density_per_ha=config['density_per_ha'],
            dawn_day=dawn, day=trial.world.day, season=season(dawn),
            live=live, post_extinction=post_extinction,
            fixed_demand_kg=demand, live_demand_kg=live_demand,
            grazed_edible_kg=grazed_edible,
            ungrazed_edible_kg=ungrazed_edible,
            withdrawal_edible_kg=withdrawal_edible,
            replenished_edible_kg=replenished_edible,
            grazed_balance_fixed_kg=grazed_edible - demand,
            grazed_balance_live_kg=grazed_edible - live_demand,
            ungrazed_balance_kg=ungrazed_edible - demand,
            withdrawal_balance_kg=withdrawal_edible - demand,
            replenished_balance_kg=replenished_edible - demand,
            grazed_short_fixed=grazed_edible + 1e-9 < demand,
            grazed_short_live=live > 0 and grazed_edible + 1e-9 < live_demand,
            ungrazed_short=ungrazed_edible + 1e-9 < demand,
            withdrawal_short=withdrawal_edible + 1e-9 < demand,
            replenished_short=replenished_edible + 1e-9 < demand,
            withdrawal_taken_kg=taken,
            replenished_taken_kg=replenished_taken,
            replenished_debit_kg=debit_kg,
            replenished_restored_kg=restored,
            realized_kg=realized,
            one_stop_kg=0. if access is None else access['one_stop_kg'],
            local_kg=0. if access is None else access['local_kg'],
            zero_energy_animals=zero_energy,
            mobile_animals=mobile,
            mobile_access_short=bool(
                live and mobile and access['one_stop_kg'] + 1e-9 < live_demand),
            zero_energy_day=bool(live and zero_energy == live),
            grazed_shoot_kg=shoot_kg(trial.world),
            ungrazed_shoot_kg=shoot_kg(ungrazed),
        )
        days.append(row)
        if trial.world.day in FIXED_DAYS:
            snapshots['grazed'][trial.world.day] = edible_kg(trial.world)
            snapshots['ungrazed'][trial.world.day] = edible_kg(ungrazed)
            snapshots['withdrawal'][trial.world.day] = edible_kg(withdrawn)
            snapshots['replenished'][trial.world.day] = edible_kg(replenished)
            shoot_snapshots['grazed'][trial.world.day] = shoot_kg(trial.world)
            shoot_snapshots['ungrazed'][trial.world.day] = shoot_kg(ungrazed)
        if trial.world.day == spec.entry_day + YEAR_DAYS:
            survivors_365 = len(trial.animals)
    full = census(trial, [str(i) for i in range(founders)])
    dawn_days = [row['dawn_day'] for row in days]
    summary = dict(
        version=VERSION,
        n=n, width_m=config['width_m'], founders=founders, weather=weather, seed=seed,
        area_ha=area, density_per_ha=config['density_per_ha'],
        demand_kg=demand, bouts=trial.bouts, reproduction=spec.reproduction,
        starvation_days=spec.starvation_days, shoot_growth=spec.shoot_growth,
        survivors_365=survivors_365,
        survivors_730=full['survivors'],
        extinction_day=full['extinction_day'],
        animal_days=len(trial.history),
        realized_kg=sum(row['realized_kg'] for row in days),
        fixed_demand_kg=demand * len(days),
        live_demand_kg=sum(row['live_demand_kg'] for row in days),
        first_ungrazed_shortage=first_true(dawn_days, [row['ungrazed_short'] for row in days]),
        first_withdrawal_shortage=first_true(dawn_days, [row['withdrawal_short'] for row in days]),
        first_replenished_shortage=first_true(dawn_days, [row['replenished_short'] for row in days]),
        first_grazed_fixed_shortage=first_true(dawn_days, [row['grazed_short_fixed'] for row in days]),
        first_grazed_live_shortage=first_true(dawn_days, [row['grazed_short_live'] for row in days]),
        longest_ungrazed_shortage=longest_streak([row['ungrazed_short'] for row in days]),
        longest_withdrawal_shortage=longest_streak([row['withdrawal_short'] for row in days]),
        longest_replenished_shortage=longest_streak([row['replenished_short'] for row in days]),
        longest_grazed_fixed_shortage=longest_streak([row['grazed_short_fixed'] for row in days]),
        ungrazed_short_days=sum(row['ungrazed_short'] for row in days),
        withdrawal_short_days=sum(row['withdrawal_short'] for row in days),
        replenished_short_days=sum(row['replenished_short'] for row in days),
        grazed_fixed_short_days=sum(row['grazed_short_fixed'] for row in days),
        mean_ungrazed_balance_kg=sum(row['ungrazed_balance_kg'] for row in days) / len(days),
        mean_withdrawal_balance_kg=sum(row['withdrawal_balance_kg'] for row in days) / len(days),
        mean_replenished_balance_kg=sum(row['replenished_balance_kg'] for row in days) / len(days),
        min_ungrazed_balance_kg=min(row['ungrazed_balance_kg'] for row in days),
        min_withdrawal_balance_kg=min(row['withdrawal_balance_kg'] for row in days),
        zero_energy_animal_days=sum(row['zero_energy_animals'] for row in days),
        mobile_access_short_days=sum(row['mobile_access_short'] for row in days),
        zero_energy_herd_days=sum(row['zero_energy_day'] for row in days),
        live_herd_days=sum(row['live'] > 0 for row in days),
        net_shoot_loss_365_kg='',
        net_shoot_loss_730_kg='',
        extinction_edible_kg=extinction_edible if extinction_edible is not None else edible_kg(trial.world),
        extinction_ungrazed_kg=extinction_ungrazed if extinction_ungrazed is not None else edible_kg(ungrazed),
        post_extinction_edible_790_kg=edible_kg(trial.world),
        post_extinction_ungrazed_790_kg=edible_kg(ungrazed),
        post_extinction_recovery_kg=(
            edible_kg(trial.world) - (extinction_edible if extinction_edible is not None else edible_kg(trial.world))),
        replenished_restore_error_kg=max(
            abs(row['replenished_restored_kg'] - row['replenished_debit_kg'])
            for row in days),
    )
    for dry_end in DRY_END_DAYS:
        summary[f'ungrazed_edible_{dry_end}_kg'] = snapshots['ungrazed'][dry_end]
        summary[f'grazed_edible_{dry_end}_kg'] = snapshots['grazed'][dry_end]
        summary[f'withdrawal_edible_{dry_end}_kg'] = snapshots['withdrawal'][dry_end]
        summary[f'replenished_edible_{dry_end}_kg'] = snapshots['replenished'][dry_end]
        summary[f'carryover_{dry_end}_kg_ha'] = snapshots['ungrazed'][dry_end] / area
        summary[f'carryover_{dry_end}_kg_founder'] = snapshots['ungrazed'][dry_end] / founders
        summary[f'grazed_carryover_{dry_end}_kg_ha'] = snapshots['grazed'][dry_end] / area
        summary[f'grazed_carryover_{dry_end}_kg_founder'] = snapshots['grazed'][dry_end] / founders
        summary[f'net_shoot_loss_{dry_end}_kg'] = (
            shoot_snapshots['ungrazed'][dry_end] - shoot_snapshots['grazed'][dry_end])
        summary[f'grazed_carryover_{dry_end}_post_extinction'] = (
            summary['extinction_day'] != '' and int(summary['extinction_day']) <= dry_end)
    for day in FIXED_DAYS:
        for track, values in snapshots.items():
            summary[f'{track}_edible_{day}_kg'] = values[day]
    summary['ungrazed_covers_fixed'] = summary['ungrazed_short_days'] == 0
    summary['withdrawal_covers_fixed'] = summary['withdrawal_short_days'] == 0
    summary['replenished_covers_fixed'] = summary['replenished_short_days'] == 0
    summary['withdrawal_policy_specific'] = (
        summary['ungrazed_covers_fixed'] and not summary['withdrawal_covers_fixed'])
    return dict(config=config, summary=summary, days=days, snapshots=snapshots)


def pair_rows(results):
    index = {
        (item['summary']['n'], item['summary']['founders'], item['summary']['weather'],
         item['summary']['seed']): item
        for item in results
    }
    rows = []
    treatments = list(TREATMENTS)
    for weather, seed in product(DISCOVERY_WEATHER, PLACEMENTS):
        for left_i, left in enumerate(treatments):
            for right in treatments[left_i + 1:]:
                a = index[left[0], left[1], weather, seed]
                b = index[right[0], right[1], weather, seed]
                both_alive = 0
                compared = 0
                for day_a, day_b in zip(a['days'], b['days']):
                    compared += 1
                    both_alive += day_a['live'] > 0 and day_b['live'] > 0
                equal = (left, right) in EQUAL_DENSITY or (right, left) in EQUAL_DENSITY
                row = dict(
                    version=VERSION, weather=weather, seed=seed,
                    left_n=left[0], left_founders=left[1],
                    right_n=right[0], right_founders=right[1],
                    equal_density=equal,
                    days=compared,
                    both_alive_days=both_alive,
                    left_extinction=a['summary']['extinction_day'],
                    right_extinction=b['summary']['extinction_day'],
                )
                for day in FIXED_DAYS:
                    row[f'left_grazed_{day}'] = a['summary'][f'grazed_edible_{day}_kg']
                    row[f'right_grazed_{day}'] = b['summary'][f'grazed_edible_{day}_kg']
                    row[f'left_ungrazed_{day}'] = a['summary'][f'ungrazed_edible_{day}_kg']
                    row[f'right_ungrazed_{day}'] = b['summary'][f'ungrazed_edible_{day}_kg']
                rows.append(row)
    return rows


def block_table(summaries):
    rows = []
    for founders, n in ((founders, n) for n, founders in TREATMENTS):
        sample = [row for row in summaries if row['n'] == n and row['founders'] == founders]
        rows.append(dict(
            version=VERSION,
            n=n, founders=founders,
            density_per_ha=sample[0]['density_per_ha'],
            runs=len(sample),
            survivors_365=sum(row['survivors_365'] for row in sample),
            survivors_730=sum(row['survivors_730'] for row in sample),
            extinct_runs=sum(row['extinction_day'] != '' for row in sample),
            ungrazed_cover_runs=sum(row['ungrazed_covers_fixed'] for row in sample),
            withdrawal_cover_runs=sum(row['withdrawal_covers_fixed'] for row in sample),
            replenished_cover_runs=sum(row['replenished_covers_fixed'] for row in sample),
            mean_first_ungrazed_shortage=_mean_day(sample, 'first_ungrazed_shortage'),
            mean_first_withdrawal_shortage=_mean_day(sample, 'first_withdrawal_shortage'),
            mean_longest_ungrazed_shortage=sum(row['longest_ungrazed_shortage'] for row in sample) / len(sample),
            mean_longest_withdrawal_shortage=sum(row['longest_withdrawal_shortage'] for row in sample) / len(sample),
            mean_ungrazed_short_days=sum(row['ungrazed_short_days'] for row in sample) / len(sample),
            mean_withdrawal_short_days=sum(row['withdrawal_short_days'] for row in sample) / len(sample),
            mean_replenished_short_days=sum(row['replenished_short_days'] for row in sample) / len(sample),
            mean_zero_energy_animal_days=sum(row['zero_energy_animal_days'] for row in sample) / len(sample),
            mean_mobile_access_short_days=sum(row['mobile_access_short_days'] for row in sample) / len(sample),
            mean_carryover_365_kg_ha=sum(row['carryover_365_kg_ha'] for row in sample) / len(sample),
            mean_carryover_365_kg_founder=sum(row['carryover_365_kg_founder'] for row in sample) / len(sample),
            mean_grazed_carryover_365_kg_founder=sum(
                row['grazed_carryover_365_kg_founder'] for row in sample) / len(sample),
            mean_net_shoot_loss_365_kg=sum(row['net_shoot_loss_365_kg'] for row in sample) / len(sample),
            mean_post_extinction_recovery_kg=sum(row['post_extinction_recovery_kg'] for row in sample) / len(sample),
        ))
    return rows


def weather_table(summaries):
    rows = []
    for weather in DISCOVERY_WEATHER:
        sample = [row for row in summaries if row['weather'] == weather]
        low = [row for row in sample if row['n'] == 24 and row['founders'] == 1]
        rows.append(dict(
            version=VERSION, weather=weather, runs=len(sample),
            survivors_730=sum(row['survivors_730'] for row in sample),
            low_density_ungrazed_cover=sum(row['ungrazed_covers_fixed'] for row in low),
            low_density_withdrawal_cover=sum(row['withdrawal_covers_fixed'] for row in low),
            low_density_survivors_730=sum(row['survivors_730'] for row in low),
            mean_low_density_ungrazed_short_days=sum(row['ungrazed_short_days'] for row in low) / len(low),
            mean_low_density_mobile_access_short_days=sum(
                row['mobile_access_short_days'] for row in low) / len(low),
        ))
    return rows


def _mean_day(sample, field):
    values = [row[field] for row in sample if row[field] != '']
    return sum(values) / len(values) if values else ''


def examples(results):
    index = {
        (item['summary']['n'], item['summary']['founders'], item['summary']['weather'],
         item['summary']['seed']): item
        for item in results
    }
    low = index[24, 1, 0, 0]
    high = index[12, 4, 0, 0]
    tight = min(
        (item for item in results if item['summary']['n'] == 24 and item['summary']['founders'] == 1),
        key=lambda item: item['summary']['min_ungrazed_balance_kg'])
    return dict(
        low_density_supply=_example(
            tight, 'tightest low-density ungrazed dawn still above fixed demand',
            min(tight['days'], key=lambda row: row['ungrazed_balance_kg'])),
        access_or_mobility=_example(
            low, 'mobile one-stop intake below live demand while grazed stock covers it',
            next(row for row in low['days'] if row['mobile_access_short'])),
        zero_energy=_example(
            low, 'zero movement energy before extinction',
            next(row for row in low['days'] if row['zero_energy_animals'])),
        withdrawal_policy=_example(
            low, 'global withdrawal short while ungrazed stock covers demand',
            next(row for row in low['days'] if row['withdrawal_short'])),
        high_density_collapse=_example(
            high, 'four founders on 96 m miss a mobile meal while stock remains',
            next(row for row in high['days'] if row['mobile_access_short'])),
    )


def _example(item, reason, day):
    summary = item['summary']
    steps = day['dawn_day'] - 60
    return dict(
        reason=reason,
        n=summary['n'], founders=summary['founders'], weather=summary['weather'],
        seed=summary['seed'], dawn_day=day['dawn_day'],
        live=day['live'], ungrazed_edible_kg=day['ungrazed_edible_kg'],
        grazed_edible_kg=day['grazed_edible_kg'],
        withdrawal_edible_kg=day['withdrawal_edible_kg'],
        one_stop_kg=day['one_stop_kg'], live_demand_kg=day['live_demand_kg'],
        zero_energy_animals=day['zero_energy_animals'],
        command=(
            f"python3 -c \"from landscape.c1_feasibility import run; "
            f"item=run(({summary['n']}, {summary['founders']}, {summary['weather']}, {summary['seed']})); "
            f"print(next(row for row in item['days'] if row['dawn_day']=={day['dawn_day']}))\""
        ),
    )


def compare_census():
    published = {}
    with CENSUS.open() as handle:
        for row in DictReader(handle):
            published[int(row['n']), int(row['weather']), int(row['seed']), row['reproduction']] = row
    mismatches = []
    produced = []
    with ProcessPoolExecutor(3) as pool:
        for block in pool.map(census_run, product((12, 24), range(6))):
            produced.extend(block)
    for row in produced:
        expected = published[row['n'], row['weather'], row['seed'], str(row['reproduction'])]
        for field, value in row.items():
            left = '' if value is None else str(value)
            if left != expected[field]:
                mismatches.append((row['n'], row['weather'], row['seed'], field, left, expected[field]))
    return len(produced), mismatches


def compare_four_founder_controls(summaries):
    if not B1_CONTROLS.exists():
        return []
    with B1_CONTROLS.open() as handle:
        historical = {
            (int(row['n']), int(row['weather']), int(row['seed'])): row
            for row in DictReader(handle)
            if row['bouts'] == '1' and row['travel_buffer_mj'] in ('0', '0.0')
        }
    mismatches = []
    for row in summaries:
        if row['founders'] != 4:
            continue
        expected = historical[row['n'], row['weather'], row['seed']]
        if str(row['extinction_day']) != expected['extinction_day']:
            mismatches.append((row['n'], row['weather'], row['seed'], row['extinction_day'],
                               expected['extinction_day']))
        if str(row['survivors_730']) != expected['survivors']:
            mismatches.append((row['n'], row['weather'], row['seed'], 'survivors',
                               row['survivors_730'], expected['survivors']))
    return mismatches


def decide(summaries):
    low = [row for row in summaries if row['founders'] == 1 and row['n'] == 24]
    low_cover = sum(row['ungrazed_covers_fixed'] for row in low)
    low_alive = sum(row['survivors_730'] > 0 for row in low)
    low_extinct = sum(row['extinction_day'] != '' for row in low)
    if low_cover == len(low) and low_extinct:
        decision = 'isolate_access_and_mobility'
        reason = ('Low-density ungrazed supply covered the one-founder schedule, '
                  'and the animals still failed.')
    elif low_cover < len(low):
        decision = 'examine_seasonal_budget_and_standing_dry_forage'
        reason = ('Even the lowest-density ungrazed supply failed the fixed schedule '
                  'on at least one run.')
    else:
        decision = 'review_mixed_low_density_outcomes'
        reason = 'Low-density supply and survival did not fall into one decision branch.'
    return dict(
        decision=decision, reason=reason,
        low_density_runs=len(low),
        low_density_ungrazed_cover=low_cover,
        low_density_survivors=low_alive,
        low_density_extinctions=low_extinct,
    )


if __name__ == '__main__':
    jobs = list(product(TREATMENTS, DISCOVERY_WEATHER, PLACEMENTS))
    jobs = [(n, founders, weather, seed) for (n, founders), weather, seed in jobs]
    with ProcessPoolExecutor(3) as pool:
        results = list(pool.map(run, jobs))
    summaries = [item['summary'] for item in results]
    days = [row for item in results for row in item['days']]
    pairs = pair_rows(results)
    blocks = block_table(summaries)
    weather = weather_table(summaries)
    census_rows, census_mismatches = compare_census()
    control_mismatches = compare_four_founder_controls(summaries)
    decision = decide(summaries)
    write('milestone_c1_runs.csv', summaries)
    write('milestone_c1_days.csv', days)
    write('milestone_c1_pairs.csv', pairs)
    write('milestone_c1_blocks.csv', blocks)
    write('milestone_c1_weather.csv', weather)
    manifest = {
        f"{item['summary']['n']}-{item['summary']['founders']}-{item['summary']['weather']}-{item['summary']['seed']}":
        item['config']
        for item in results
    }
    report = dict(
        version=VERSION,
        runs=len(summaries),
        days=len(days),
        pairs=len(pairs),
        discovery_weather=list(DISCOVERY_WEATHER),
        confirmation_weather_reserved=list(CONFIRMATION_WEATHER),
        census_rows=census_rows,
        census_mismatches=census_mismatches,
        four_founder_control_mismatches=control_mismatches,
        decision=decision,
        examples=examples(results),
        blocks=blocks,
        weather=weather,
        defaults=dict(bouts=1, founders_default=4, travel_buffer_mj=0., reproduction=False),
        limits=dict(
            withdrawal='global edible withdrawal ignores location, travel and shared cells',
            replenished='returns the dawn shoot debit after the plant update; not a plant process',
            ungrazed='seasonal stock reference, not a reachable-food claim',
            confirmation='weather seeds 6 and 7 reserved and not used in this table',
        ),
    )
    (OUT / 'milestone_c1_manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    (OUT / 'milestone_c1_summary.json').write_text(json.dumps(report, indent=2, default=str) + '\n')
    print(json.dumps({
        'runs': report['runs'],
        'census_mismatches': len(census_mismatches),
        'control_mismatches': len(control_mismatches),
        'decision': decision,
        'blocks': blocks,
    }, indent=2, default=str))

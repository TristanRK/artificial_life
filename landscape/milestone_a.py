"""Milestone A census reproduction and forage diagnosis."""
from concurrent.futures import ProcessPoolExecutor
from csv import DictReader
from itertools import product
from pathlib import Path
import json

from .forage_access import (
    DEMAND_KG, MEAL_KG, compare_day, edible_stock, withdraw_global)
from .multiyear_trials import census, run
from .scenario import build, scenario
from .spatial_check import write

ROOT = Path(__file__).resolve().parents[1]
CENSUS = ROOT / 'docs/landscape/seasonal/multiyear_trials.csv'
CONTROL_END = 425
RAIN_DAY = 365
DIAGNOSTIC_VERSION = 'milestone-a-b0'


def season(day):
    if day < 180:
        return 'wet'
    if day < RAIN_DAY:
        return 'dry'
    return 'next_rain'


def published_census():
    with CENSUS.open() as handle:
        return list(DictReader(handle))


def compare_census():
    published = {
        (int(row['n']), int(row['weather']), int(row['seed']), row['reproduction'] == 'True'): row
        for row in published_census()
    }
    mismatches = []
    rows = []
    with ProcessPoolExecutor(3) as pool:
        produced = [row for block in pool.map(run, product((12, 24), range(6))) for row in block]
    for row in produced:
        key = (row['n'], row['weather'], row['seed'], row['reproduction'])
        expected = published[key]
        rows.append(row)
        for field, value in row.items():
            left = '' if value is None else str(value)
            if left != expected[field]:
                mismatches.append(dict(key=key, field=field, got=left, expected=expected[field]))
        if set(row) != set(expected):
            mismatches.append(dict(key=key, field='keys', got=sorted(row), expected=sorted(expected)))
    return rows, mismatches


def depletion_reference(spec):
    """Withdraw the four-founder meal from global edible stock, then step plants.

    Limits: the reference ignores animal location, travel, shared cells and
    the plant response to a spatial bite. A covered day means only that the
    standing edible stock could supply that day's global withdrawal.
    """
    _, world, _ = build(spec)
    withdrawn = 0.
    short_days = 0
    days = 0
    stocks = {spec.entry_day: float(edible_stock(world.plants).sum())}
    while world.day < RAIN_DAY:
        taken = withdraw_global(world.plants, DEMAND_KG)
        withdrawn += taken
        short_days += taken + 1e-9 < DEMAND_KG
        days += 1
        world.step()
        if world.day in (180, RAIN_DAY):
            stocks[world.day] = float(edible_stock(world.plants).sum())
    return dict(
        depletion_days=days,
        depletion_withdrawn_kg=withdrawn,
        depletion_short_days=short_days,
        depletion_edible_180=stocks[180],
        depletion_edible_365=stocks[RAIN_DAY],
        depletion_covers_demand=short_days == 0,
    )


def diagnose(task):
    n, weather, seed = task
    spec = scenario(n, weather, seed, False)
    trial, control, config = build(spec)
    trial.record_ledger = True
    founders = [str(i) for i in range(spec.founders)]
    days = []
    while trial.world.day < CONTROL_END and trial.animals:
        dawn_day = trial.world.day
        dawn_survivors = len(trial.animals)
        grazed = compare_day(trial.world.plants, trial.animals, trial.residual, trial.movement)
        ungrazed = compare_day(control.plants, trial.animals, trial.residual, trial.movement)
        before = len(trial.history)
        trial.run(1)
        control.step()
        ledger = trial.ledger[-1]
        realized = sum(record['intake_kg'] for record in trial.history[before:])
        days.append(dict(
            version=DIAGNOSTIC_VERSION,
            n=n, weather=weather, seed=seed,
            dawn_day=dawn_day, day=trial.world.day,
            season=season(dawn_day), event_season=season(trial.world.day),
            survivors=dawn_survivors,
            complete_herd=dawn_survivors == spec.founders,
            demand_kg=DEMAND_KG,
            living_demand_kg=dawn_survivors * MEAL_KG,
            meal_kg=MEAL_KG,
            realized_kg=realized,
            grazed_edible_kg=grazed['edible_kg'],
            grazed_global_kg=grazed['global_kg'],
            grazed_local_kg=grazed['local_kg'],
            grazed_one_stop_kg=grazed['one_stop_kg'],
            grazed_two_stop_kg=grazed['two_stop_kg'],
            ungrazed_edible_kg=ungrazed['edible_kg'],
            ungrazed_global_kg=ungrazed['global_kg'],
            ungrazed_local_kg=ungrazed['local_kg'],
            ungrazed_one_stop_kg=ungrazed['one_stop_kg'],
            ungrazed_two_stop_kg=ungrazed['two_stop_kg'],
            **{key: ledger[key] for key in (
                'dawn_edible_kg', 'removals_kg', 'next_dawn_edible_kg', 'growth_kg',
                'allocation_kg', 'senescence_kg', 'dispersal_kg', 'gross_production_kg',
                'net_edible_change_kg', 'removal_closure_kg', 'mass_closure_kg',
                'shoot_closure_kg', 'adult_demand_mj', 'juvenile_demand_mj',
                'reserve_change_mj', 'zero_movement_energy_days', 'deaths',
                'meal_crossings', 'residual_crossings')},
        ))
    deaths_before_rain = sum(death['day'] < RAIN_DAY for death in trial.deaths)
    _, ungrazed, _ = build(spec)
    entry_edible = float(edible_stock(ungrazed.plants).sum())
    positive_gain = 0.
    previous = entry_edible
    growth = 0.
    growth_to_rain = 0.
    account_to_rain = entry_edible
    stocks = {spec.entry_day: entry_edible}
    while ungrazed.day < CONTROL_END:
        ungrazed.step()
        day_growth = ungrazed.history[-1]['growth'] * ungrazed.z.size * 64 / 1000
        growth += day_growth
        current = float(edible_stock(ungrazed.plants).sum())
        positive_gain += max(0., current - previous)
        previous = current
        if ungrazed.day <= RAIN_DAY:
            growth_to_rain += day_growth
            account_to_rain = entry_edible + positive_gain
        if ungrazed.day in (180, RAIN_DAY, CONTROL_END):
            stocks[ungrazed.day] = current
    demand_to_rain = DEMAND_KG * (RAIN_DAY - spec.entry_day)
    depletion = depletion_reference(spec)
    return dict(
        config=config,
        summary=dict(
            version=DIAGNOSTIC_VERSION,
            n=n, weather=weather, seed=seed,
            days=len(days),
            extinction_day=census(trial, founders)['extinction_day'],
            deaths_before_rain=deaths_before_rain,
            zero_movement_energy_days=sum(row['zero_movement_energy_days'] for row in days),
            removals_kg=sum(row['removals_kg'] for row in days),
            realized_kg=sum(row['realized_kg'] for row in days),
            fixed_demand_kg=DEMAND_KG * len(days),
            living_demand_kg=sum(row['living_demand_kg'] for row in days),
            incomplete_herd_days=sum(not row['complete_herd'] for row in days),
            one_stop_kg=sum(row['grazed_one_stop_kg'] for row in days),
            two_stop_kg=sum(row['grazed_two_stop_kg'] for row in days),
            gross_production_kg=sum(row['gross_production_kg'] for row in days),
            ungrazed_growth_kg=sum(
                control.history[i]['growth'] * control.z.size * 64 / 1000
                for i in range(spec.entry_day, min(len(control.history), CONTROL_END))),
            max_removal_closure=max((abs(row['removal_closure_kg']) for row in days), default=0.),
            max_mass_closure=max((abs(row['mass_closure_kg']) for row in days), default=0.),
            max_shoot_closure=max((abs(row['shoot_closure_kg']) for row in days), default=0.),
            ungrazed_edible_60=stocks[spec.entry_day],
            ungrazed_edible_180=stocks[180],
            ungrazed_edible_365=stocks[RAIN_DAY],
            ungrazed_edible_425=stocks[CONTROL_END],
            ungrazed_growth_to_365=growth_to_rain,
            ungrazed_growth_to_425=growth,
            ungrazed_edible_account=account_to_rain,
            demand_to_365=demand_to_rain,
            edible_account_covers_demand=account_to_rain >= demand_to_rain,
            **depletion,
        ),
        days=days,
        replay=dict(n=n, weather=weather, seed=seed, end_day=trial.world.day,
                    animals=[dict(name=a.name, row=a.row, col=a.col) for a in trial.animals]),
    )


def cause_matrix(days, complete_only=False):
    rows = []
    for n in (12, 24):
        for name in ('wet', 'dry', 'next_rain'):
            sample = [row for row in days if row['n'] == n and row['season'] == name
                      and (row['complete_herd'] or not complete_only)]
            if not sample:
                continue
            demand_key = 'living_demand_kg'
            rows.append(dict(
                version=DIAGNOSTIC_VERSION,
                herd='complete' if complete_only else 'survivors',
                n=n, season=name, days=len(sample),
                stock_below_demand=sum(row['grazed_edible_kg'] < row[demand_key] for row in sample),
                ungrazed_stock_below_demand=sum(
                    row['ungrazed_edible_kg'] < row[demand_key] for row in sample),
                local_miss=sum(row['grazed_global_kg'] + 1e-9 >= row[demand_key]
                               and row['grazed_local_kg'] + 1e-9 < row[demand_key] for row in sample),
                one_stop_miss=sum(row['grazed_global_kg'] + 1e-9 >= row[demand_key]
                                  and row['grazed_one_stop_kg'] + 1e-9 < row[demand_key]
                                  for row in sample),
                two_stop_gain=sum(row['grazed_two_stop_kg'] > row['grazed_one_stop_kg'] + 1e-9
                                  for row in sample),
                two_stop_loss=sum(row['grazed_two_stop_kg'] + 1e-9 < row['grazed_one_stop_kg']
                                  for row in sample),
                realized_below_two_stop=sum(
                    row['realized_kg'] + 1e-9 < row['grazed_two_stop_kg'] for row in sample),
                realized_below_demand=sum(row['realized_kg'] + 1e-9 < row[demand_key]
                                          for row in sample),
                zero_movement_energy_days=sum(row['zero_movement_energy_days'] for row in sample),
                deaths=sum(row['deaths'] for row in sample),
                mean_dawn_edible_kg=sum(row['dawn_edible_kg'] for row in sample) / len(sample),
                mean_ungrazed_edible_kg=sum(row['ungrazed_edible_kg'] for row in sample) / len(sample),
                mean_growth_kg=sum(row['growth_kg'] for row in sample) / len(sample),
                mean_net_edible_change_kg=sum(row['net_edible_change_kg'] for row in sample) / len(sample),
            ))
    return rows


if __name__ == '__main__':
    census_rows, mismatches = compare_census()
    write('milestone_b0_census.csv', census_rows)
    with ProcessPoolExecutor(3) as pool:
        results = list(pool.map(diagnose, product((12, 24), range(6), range(2))))
    days = [row for result in results for row in result['days']]
    summaries = [result['summary'] for result in results]
    matrix = cause_matrix(days) + cause_matrix(days, complete_only=True)
    write('milestone_b0_ledger.csv', days)
    write('milestone_b0_runs.csv', summaries)
    write('milestone_b0_causes.csv', matrix)
    example = next(result for result in results if result['summary']['n'] == 12
                   and result['summary']['weather'] == 0 and result['summary']['seed'] == 0)
    manifest = {
        f"{result['summary']['n']}-{result['summary']['weather']}-{result['summary']['seed']}":
        result['config']
        for result in results
    }
    report = dict(
        version=DIAGNOSTIC_VERSION,
        census_rows=len(census_rows),
        census_mismatches=mismatches,
        runs=len(summaries),
        ledger_days=len(days),
        wet_dawn_days={
            n: sum(row['n'] == n and row['season'] == 'wet' for row in days)
            for n in (12, 24)
        },
        incomplete_herd_days={
            n: sum(row['n'] == n and not row['complete_herd'] for row in days)
            for n in (12, 24)
        },
        max_removal_closure=max(row['max_removal_closure'] for row in summaries),
        max_mass_closure=max(row['max_mass_closure'] for row in summaries),
        max_shoot_closure=max(row['max_shoot_closure'] for row in summaries),
        deaths_before_rain=sum(row['deaths_before_rain'] for row in summaries),
        depletion_covers={
            n: sum(row['n'] == n and row['depletion_covers_demand'] for row in summaries)
            for n in (12, 24)
        },
        example=example['replay'],
        causes=matrix,
        labels=dict(
            allocation='net reserve and dormant change',
            dispersal='residual litter change after senescence',
            closures='removal, mass and shoot residuals are related identities',
            edible_account='ungrazed positive-gains stock index, not a carrying-capacity claim',
        ),
    )
    out = ROOT / 'docs/landscape/seasonal'
    (out / 'milestone_b0_summary.json').write_text(json.dumps(report, indent=2, default=float) + '\n')
    (out / 'milestone_b0_manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(json.dumps({key: report[key] for key in report if key != 'causes'}, indent=2))
    print('mismatches', len(mismatches))

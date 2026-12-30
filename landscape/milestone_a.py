"""Milestone A census reproduction and forage diagnosis."""
from concurrent.futures import ProcessPoolExecutor
from csv import DictReader
from itertools import product
from pathlib import Path
import json

from .forage_access import DEMAND_KG, MEAL_KG, compare_day, edible_stock
from .multiyear_trials import FOLLOW_DAYS, YEAR_DAYS, census, run
from .scenario import build, scenario
from .spatial_check import write

ROOT = Path(__file__).resolve().parents[1]
CENSUS = ROOT / 'docs/landscape/seasonal/multiyear_trials.csv'
CONTROL_END = 425
RAIN_DAY = 365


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
    return rows, mismatches


def diagnose(task):
    n, weather, seed = task
    spec = scenario(n, weather, seed, False)
    trial, control, config = build(spec)
    trial.record_ledger = True
    founders = [str(i) for i in range(spec.founders)]
    days = []
    while trial.world.day < CONTROL_END and trial.animals:
        grazed = compare_day(trial.world.plants, trial.animals, trial.residual, trial.movement)
        ungrazed = compare_day(control.plants, trial.animals, trial.residual, trial.movement)
        before = len(trial.history)
        trial.run(1)
        control.step()
        ledger = trial.ledger[-1]
        realized = sum(record['intake_kg'] for record in trial.history[before:])
        day = trial.world.day
        days.append(dict(
            n=n, weather=weather, seed=seed, day=day, season=season(day),
            survivors=len(trial.animals),
            demand_kg=DEMAND_KG,
            meal_kg=MEAL_KG,
            realized_kg=realized,
            grazed_edible_kg=grazed['edible_kg'],
            grazed_global_kg=grazed['global_kg'],
            grazed_local_kg=grazed['local_kg'],
            grazed_two_stop_kg=grazed['two_stop_kg'],
            ungrazed_edible_kg=ungrazed['edible_kg'],
            ungrazed_global_kg=ungrazed['global_kg'],
            ungrazed_local_kg=ungrazed['local_kg'],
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
    # Rebuild the ungrazed reference from the entry day so annual production
    # is independent of the day the grazed herd dies.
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
    return dict(
        config=config,
        summary=dict(
            n=n, weather=weather, seed=seed,
            days=len(days),
            extinction_day=census(trial, founders)['extinction_day'],
            deaths_before_rain=deaths_before_rain,
            zero_movement_energy_days=sum(row['zero_movement_energy_days'] for row in days),
            removals_kg=sum(row['removals_kg'] for row in days),
            realized_kg=sum(row['realized_kg'] for row in days),
            fixed_demand_kg=DEMAND_KG * len(days),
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
        ),
        days=days,
        replay=dict(n=n, weather=weather, seed=seed, end_day=trial.world.day,
                    animals=[dict(name=a.name, row=a.row, col=a.col) for a in trial.animals]),
    )


def cause_matrix(days):
    rows = []
    for n in (12, 24):
        for name in ('wet', 'dry', 'next_rain'):
            sample = [row for row in days if row['n'] == n and row['season'] == name]
            if not sample:
                continue
            rows.append(dict(
                n=n, season=name, days=len(sample),
                stock_below_demand=sum(row['grazed_edible_kg'] < row['demand_kg'] for row in sample),
                ungrazed_stock_below_demand=sum(
                    row['ungrazed_edible_kg'] < row['demand_kg'] for row in sample),
                local_miss=sum(row['grazed_global_kg'] + 1e-9 >= row['demand_kg']
                               and row['grazed_local_kg'] + 1e-9 < row['demand_kg'] for row in sample),
                two_stop_gain=sum(row['grazed_two_stop_kg'] > row['grazed_local_kg'] + 1e-9
                                  for row in sample),
                realized_below_two_stop=sum(
                    row['realized_kg'] + 1e-9 < row['grazed_two_stop_kg'] for row in sample),
                realized_below_demand=sum(row['realized_kg'] + 1e-9 < row['demand_kg']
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
    write('milestone_a_census.csv', census_rows)
    with ProcessPoolExecutor(3) as pool:
        results = list(pool.map(diagnose, product((12, 24), range(6), range(2))))
    days = [row for result in results for row in result['days']]
    summaries = [result['summary'] for result in results]
    matrix = cause_matrix(days)
    write('milestone_a_ledger.csv', days)
    write('milestone_a_runs.csv', summaries)
    write('milestone_a_causes.csv', matrix)
    example = next(result for result in results if result['summary']['n'] == 12
                   and result['summary']['weather'] == 0 and result['summary']['seed'] == 0)
    report = dict(
        census_rows=len(census_rows),
        census_mismatches=mismatches,
        runs=len(summaries),
        ledger_days=len(days),
        max_removal_closure=max(row['max_removal_closure'] for row in summaries),
        max_mass_closure=max(row['max_mass_closure'] for row in summaries),
        max_shoot_closure=max(row['max_shoot_closure'] for row in summaries),
        deaths_before_rain=sum(row['deaths_before_rain'] for row in summaries),
        example=example['replay'],
        causes=matrix,
    )
    path = ROOT / 'docs/landscape/seasonal/milestone_a_summary.json'
    path.write_text(json.dumps(report, indent=2, default=float) + '\n')
    print(json.dumps({key: report[key] for key in report if key != 'causes'}, indent=2))
    print('mismatches', len(mismatches))

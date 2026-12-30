"""Same-dawn mobile one-stop versus two-stop comparison on the original controls."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product

from .forage_access import MEAL_KG, allocate_one_stop, allocate_two_stop, edible_stock
from .scenario import build, scenario

CONTROL_END = 425
EXPECTED = {
    24: dict(days=2891, wins=1109, one_stop_kg=40211.79, added_kg=1781.22, gain=0.0443),
    12: dict(days=1626, wins=780, one_stop_kg=19452.25, added_kg=1300.83, gain=0.0669),
}


def compare_run(task):
    n, weather, seed = task
    trial, _, config = build(scenario(n, weather, seed, False))
    days = wins = losses = ties = 0
    one_total = two_total = loss_kg = 0.
    incomplete = 0
    while trial.animals and trial.world.day < CONTROL_END:
        stock = edible_stock(trial.world.plants, trial.residual)
        one, _ = allocate_one_stop(stock, trial.animals, trial.movement, MEAL_KG)
        two, _ = allocate_two_stop(stock, trial.animals, trial.movement, MEAL_KG)
        days += 1
        incomplete += len(trial.animals) < 4
        one_total += one
        two_total += two
        if two > one + 1e-9:
            wins += 1
        elif two + 1e-9 < one:
            losses += 1
            loss_kg += one - two
        else:
            ties += 1
        trial.run(1)
    return dict(n=n, weather=weather, seed=seed, days=days, wins=wins, losses=losses,
                ties=ties, one_stop_kg=one_total, two_stop_kg=two_total,
                added_kg=two_total - one_total, loss_kg=loss_kg,
                incomplete_herd_days=incomplete, version=config['version'])


def summarize(rows):
    report = {}
    for n in (12, 24):
        sample = [row for row in rows if row['n'] == n]
        days = sum(row['days'] for row in sample)
        one = sum(row['one_stop_kg'] for row in sample)
        added = sum(row['added_kg'] for row in sample)
        report[n] = dict(
            days=days,
            wins=sum(row['wins'] for row in sample),
            losses=sum(row['losses'] for row in sample),
            one_stop_kg=one,
            two_stop_kg=sum(row['two_stop_kg'] for row in sample),
            added_kg=added,
            loss_kg=sum(row['loss_kg'] for row in sample),
            gain=(added / one) if one else 0.,
            incomplete_herd_days=sum(row['incomplete_herd_days'] for row in sample),
        )
    return report


def verify(report, kg_tol=0.02, gain_tol=0.0002):
    failures = []
    for n, expected in EXPECTED.items():
        got = report[n]
        if got['days'] != expected['days']:
            failures.append(f'{n} days {got["days"]} != {expected["days"]}')
        if got['wins'] != expected['wins']:
            failures.append(f'{n} wins {got["wins"]} != {expected["wins"]}')
        if abs(got['one_stop_kg'] - expected['one_stop_kg']) > kg_tol:
            failures.append(
                f'{n} one-stop {got["one_stop_kg"]:.4f} != {expected["one_stop_kg"]}')
        if abs(got['added_kg'] - expected['added_kg']) > kg_tol:
            failures.append(
                f'{n} added {got["added_kg"]:.4f} != {expected["added_kg"]}')
        if abs(got['gain'] - expected['gain']) > gain_tol:
            failures.append(f'{n} gain {got["gain"]:.4%} != {expected["gain"]:.2%}')
    if report[12]['losses'] != 1:
        failures.append(f'96 m losses {report[12]["losses"]} != 1')
    return failures


if __name__ == '__main__':
    with ProcessPoolExecutor(3) as pool:
        rows = list(pool.map(compare_run, product((12, 24), range(6), range(2))))
    report = summarize(rows)
    failures = verify(report)
    for n in (24, 12):
        row = report[n]
        print(f'{n}: days {row["days"]} wins {row["wins"]} losses {row["losses"]} '
              f'one {row["one_stop_kg"]:.2f} added {row["added_kg"]:.2f} '
              f'gain {row["gain"]:.2%} incomplete {row["incomplete_herd_days"]}')
    print('failures', failures or 'none')

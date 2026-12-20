"""H04b.3 controlled extraction trials. Run python3 -m landscape.uptake."""
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
import csv
import numpy as np
from .plants import Rules, establish
from .robustness import Scenario, OUT

MODES = dict(fixed=Rules(), full=Rules(compensation=1),
             capped=Rules(extraction=12), low=Rules(compensation=1, extraction=6),
             middle=Rules(compensation=1, extraction=12),
             high=Rules(compensation=1, extraction=24))


def advance(w, case, years, mask, newcomer='none', removed=False):
    for _ in range(years):
        for day in range(365):
            w.step(rules=case.rules, plant_steps=case.plant_steps)
            if not abs(w.residual()) < 1e-7:
                raise ArithmeticError('Cumulative water budget failed')
        a, b = w.plants[:3].sum(axis=0)[:, mask]
        yield dict(mode=case.name, seed=case.seed, terrain=case.terrain, size=case.size,
                   steps=case.plant_steps, newcomer=newcomer, removed=int(removed),
                   year=w.day//365, cells=a.size, shallow=a.mean(), deep=b.mean(),
                   shared=((a>.01)&(b>.01)).mean(), shallow_present=(a>.01).mean(),
                   deep_present=(b>.01).mean(),
                   upper_mm=sum(r['shallow_uptake'] for r in w.history),
                   lower_mm=sum(r['deep_uptake'] for r in w.history))
        w.history.clear()


def trial(job):
    case, group, relative = job
    w = case.world()
    if group is None:
        return list(advance(w, case, case.years, np.ones_like(w.soil, dtype=bool)))
    w.plants[:, group] = 0
    list(advance(w, case, 5, np.ones_like(w.soil, dtype=bool)))
    # Restrict introductions to patches with at least the introduced mass.
    resident = w.plants[:3, 1-group].sum(axis=0)
    occupied = resident >= .65
    if not occupied.any():
        return []
    dose = resident / 65 if relative else 1.
    w.plants[:, group] = establish(w.soil.shape)[:, group] * .01 * occupied * dose
    cleared = deepcopy(w)
    cleared.plants[:, 1-group] = 0
    label = ('shallow', 'deep')[group]
    rows = [row for world in (w, cleared) for row in
            advance(world, case, case.years-5, occupied, label, world is cleared)]
    if relative:
        for row in rows:
            row['initial_mass'] = .01*resident[occupied].mean()
    return rows


def jobs():
    for seed in range(3):
        for name, rules in MODES.items():
            case = Scenario(name, seed, years=15, rules=rules)
            yield case, None, False
            if name in ('fixed', 'middle', 'full'):
                yield case, 0, False
                yield case, 1, False
        for terrain in (1, 2):
            yield Scenario('middle', seed, terrain=terrain, rules=MODES['middle']), None, False
        yield Scenario('middle', seed, plant_steps=2, rules=MODES['middle']), None, False
    for name in ('fixed', 'middle', 'full'):
        yield Scenario(name, 0, size=32, rules=MODES[name]), None, False


def relative_jobs():
    for case, group, _ in jobs():
        if group is not None and case.name in ('middle', 'full'):
            yield case, group, True


def run(cases, filename):
    cases = list(cases)
    with ProcessPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(trial, cases))
    for job, rows in zip(cases, results):
        if not rows:
            print('No eligible resident cells', job)
    rows = [r for result in results for r in result]
    with OUT.with_name(filename).open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print(len(rows), 'annual records')


if __name__ == '__main__':
    run(jobs(), 'uptake.csv')
    run(relative_jobs(), 'uptake_relative.csv')

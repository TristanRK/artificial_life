"""H04 persistence and introduction trials. Run python3 -m landscape.coexistence."""
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
import csv
from pathlib import Path
from unittest.mock import patch

import numpy as np
from .hydrology import Catchment
from . import plants

OUT = Path(__file__).resolve().parents[1]/'docs/landscape/seasonal/coexistence.csv'


def census(w, trial, peak):
    living = w.plants[:3].sum(axis=0)
    occupied = living > 0
    return dict(seed=w.settings['climate_seed'], trial=trial, year=w.day//365,
                shallow_cells=occupied[0].sum(), deep_cells=occupied[1].sum(),
                shared_cells=occupied.all(axis=0).sum(),
                shallow_mass=living[0].mean(), deep_mass=living[1].mean(),
                shallow_peak=peak[0], deep_peak=peak[1])


def run(w, trial, years):
    rows = []
    for _ in range(years):
        peak = np.zeros(2)
        for _ in range(365):
            w.step()
            peak = np.maximum(peak, w.plants[0].mean(axis=(1, 2)))
            if not abs(w.residual()) < 1e-7:
                raise ArithmeticError('Cumulative water budget failed')
        rows.append(census(w, trial, peak))
    return rows


def experiment(job):
    seed, trial = job
    w = Catchment(n=12)
    w.configure(dict(weather='seasonal', climate_seed=seed))
    w.plants = plants.establish(w.soil.shape)
    if trial in ('shallow', 'deep'):
        newcomer = 1 if trial == 'shallow' else 0
        w.plants[:, newcomer] = 0
        rows = run(w, trial, 5)
        for remove in (False, True):
            branch = deepcopy(w)
            if remove:
                branch.plants[:, 1-newcomer] = 0
            branch.plants[:, newcomer] = plants.establish(w.soil.shape)[:, newcomer] * .01
            label = ('removed_' if remove else 'resident_') + trial
            rows.extend(run(branch, label, 10))
        return rows + run(w, trial, 10)
    if trial == 'long_season':
        w.configure(dict(wet_days=300))
    if trial == 'frequent':
        w.configure(dict(events=70))
    if trial == 'wetter':
        w.configure(dict(annual=750))
    roots = {'equal': [.60, .60], 'swap': [.35, .85]}.get(trial)
    if roots:
        with patch.object(plants, 'ROOTS', np.array(roots)[:, None, None]):
            return run(w, trial, 15)
    return run(w, trial, 15)


def main():
    jobs = [(s, t) for s in range(5) for t in ('shallow', 'deep', 'mixed', 'equal', 'swap',
                                                'long_season', 'frequent', 'wetter')]
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows = [r for result in pool.map(experiment, jobs) for r in result]
    with OUT.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print(len(rows), 'annual records', OUT)


if __name__ == '__main__':
    main()

"""H04b paired root experiments. Run python3 -m landscape.mechanisms."""
from concurrent.futures import ProcessPoolExecutor
import csv
from functools import partial
from pathlib import Path
from unittest.mock import patch

import numpy as np
from . import plants
from .hydrology import Catchment

OUT = Path(__file__).resolve().parents[1]/'docs/landscape/seasonal/mechanisms.csv'
TRIALS = ('baseline', 'uptake_only', 'regrowth_only', 'equal')
SOILS = ('sand', 'silt', 'clay')
FLUXES = ('upper_mm', 'lower_mm', 'regrowth', 'banked', 'maintenance', 'bud_loss')


class Annual:
    def __init__(self, w):
        self.total = np.zeros((len(FLUXES), *w.plants.shape[1:]))
        self.first = np.zeros_like(w.plants[0], dtype=int)
        self.day = 0

    def observe(self, *fluxes):
        self.day += 1
        for acc, flux in zip(self.total, fluxes, strict=True):
            acc += flux
        # The model kills existing buds when their reserves run out.
        self.first[(self.first == 0) & (fluxes[-1] > 0)] = self.day

    def rows(self, w, trial):
        for soil, profile in enumerate(SOILS):
            mask = w.soil == soil
            for i, group in enumerate(('shallow', 'deep')):
                first = self.first[i][mask]
                lost = first[first > 0]
                pools = w.plants[:3, i][:, mask].mean(axis=1)
                totals = self.total[:, i][:, mask].mean(axis=1)
                yield dict(seed=w.settings['climate_seed'], trial=trial,
                           year=w.day//365, soil=profile, group=group, cells=mask.sum(),
                           shoots=pools[0], reserves=pools[1], buds=pools[2],
                           living=pools.sum(), exhausted=len(lost),
                           median_day=np.median(lost) if len(lost) else '',
                           **dict(zip(FLUXES, totals)))


def experiment(job, years=15):
    seed, trial = job
    w = Catchment(n=12)
    w.configure(dict(weather='seasonal', climate_seed=seed))
    w.plants = plants.establish(w.soil.shape)
    equal = np.full_like(plants.ROOTS, .60)
    uptake = None if trial in ('baseline', 'uptake_only') else equal
    gate = None if trial in ('baseline', 'regrowth_only') else equal
    rows = []
    for _ in range(years):
        year = Annual(w)
        step = partial(plants.advance, uptake_roots=uptake, regrowth_roots=gate,
                       observe=year.observe)
        with patch.object(plants, 'advance', step):
            for _ in range(365):
                w.step()
                if not abs(w.residual()) < 1e-7:
                    raise ArithmeticError('Water budget failed')
        rows.extend(year.rows(w, trial))
    return rows


def main():
    jobs = [(s, t) for s in range(5) for t in TRIALS]
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows = [r for result in pool.map(experiment, jobs) for r in result]
    with OUT.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print(len(rows), 'annual group and soil records', OUT)


if __name__ == '__main__':
    main()

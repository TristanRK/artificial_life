"""H04b.2 reproducible scenario sweeps. Run python3 -m landscape.robustness."""
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, replace
from pathlib import Path
import csv
import numpy as np

from .hydrology import Catchment
from .plants import Rules, establish

OUT = Path(__file__).resolve().parents[1]/'docs/landscape/seasonal/robustness.csv'


@dataclass(frozen=True)
class Scenario:
    name: str
    seed: int
    years: int = 10
    size: int = 12
    terrain: int = 0
    rules: Rules = Rules()
    annual: float = 500.
    events: int = 35
    temperature: float = 22.
    steps: int = 96
    flat: bool = False
    profile: int = 1
    noise: float = 0.
    column: bool = False
    drought: int = 0
    plant_steps: int = 1
    refinement: int = 1
    scale_route: bool = False

    def world(self):
        w = Catchment('flat' if self.flat else 'valley', self.terrain, self.size,
                      soil=self.profile if self.flat else 'mixed')
        if self.refinement > 1:
            # Piecewise constant subdivision preserves every original cell.
            coarse = w
            w = Catchment(coarse.kind, self.terrain, self.size*self.refinement)
            for key in ('soil', 'z', 'upper', 'lower'):
                array = getattr(coarse, key)
                setattr(w, key, array.repeat(self.refinement, 0).repeat(self.refinement, 1))
            w.ledger['initial'] = w.storage()
        w.configure(dict(weather='seasonal', climate_seed=self.seed, annual=self.annual,
                         events=self.events, temperature=self.temperature,
                         boundary='column' if self.column else 'closed' if self.flat else 'south'))
        w.plants = establish(w.soil.shape)
        if self.noise:
            noise = np.random.default_rng(42).uniform(-1, 1, w.soil.shape)
            w.plants[0] *= 1 + self.noise * (noise - noise.mean())
        return w


def clustering(a):
    """Four-neighbour Moran's I with binary weights, zero for uniform grids."""
    x = a - a.mean()
    if np.ptp(a) < 1e-10:
        return 0.
    pairs = (x[:-1]*x[1:]).sum() + (x[:, :-1]*x[:, 1:]).sum()
    return a.size * pairs / ((x[:-1].size + x[:, :-1].size) * (x*x).sum())


def simulate(case):
    w = case.world()
    rows = []
    for year in range(1, case.years+1):
        if year == 3:
            w.dry_until = w.day + case.drought
        peak = np.zeros(2)
        minimum = np.full(2, np.inf)
        for day in range(365):
            w.step(steps=case.steps, rules=case.rules, plant_steps=case.plant_steps,
                   routes=case.refinement if case.scale_route else 1)
            shoots = w.plants[0].mean(axis=(1, 2))
            peak = np.maximum(peak, shoots)
            minimum = np.minimum(minimum, shoots)
            if day == 179:
                field = w.plants[0].sum(axis=0)
            if not abs(w.residual()) < 1e-7:
                raise ArithmeticError('Cumulative budget failed')
        a, b = w.plants[:3].sum(axis=0)
        rows.append(dict(name=case.name, seed=case.seed, year=year,
                         shallow=a.mean(), deep=b.mean(), shared=((a>.01)&(b>.01)).mean(),
                         shallow_peak=peak[0], deep_peak=peak[1],
                         shallow_min=minimum[0], deep_min=minimum[1],
                         wet_mean=field.mean(), wet_sd=field.std(), moran=clustering(field),
                         uptake=sum(r['uptake'] for r in w.history[-365:]),
                         export=sum(r['export'] for r in w.history[-365:]),
                         residual=w.residual()))
        w.history.clear()
    return rows


def suite():
    for seed in range(3):
        base = Scenario('baseline', seed)
        yield replace(base, years=100 if seed==0 else 30)
        for name, changes in [('half', dict(compensation=.5)), ('full', dict(compensation=1)),
                              ('priority', dict(plants_first=True)),
                              ('both', dict(plants_first=True, compensation=1))]:
            yield replace(base, name=name, rules=Rules(**changes))
        for key in ('maintenance', 'mortality', 'capacity', 'efficiency'):
            for factor in (.8, 1.2):
                value = getattr(base.rules, key)*factor
                yield replace(base, name=f'{key}_{factor}', rules=Rules(**{key:value}))
        for name, changes in [('warm', dict(temperature=27)), ('cool', dict(temperature=17)),
                              ('dry', dict(annual=300)), ('wet', dict(annual=750)),
                              ('frequent', dict(events=70)), ('drought', dict(drought=60)),
                              ('terrain1', dict(terrain=1)), ('terrain2', dict(terrain=2)),
                              ('coarse', dict(steps=48)), ('fine', dict(steps=192)),
                              ('uniform', dict(flat=True)), ('noise', dict(flat=True, noise=.01)),
                              ('isolated', dict(flat=True, noise=.01, column=True)),
                              ('no_entry', dict(flat=True, noise=.01, rules=Rules(entry_feedback=0)))]:
            yield replace(base, name=name, **changes)
        if seed == 0:
            for n in (32, 64, 128):
                yield replace(base, name=f'grid{n}', size=n, years=5)


def run(cases, out=OUT, workers=4):
    with ProcessPoolExecutor(max_workers=workers) as pool:
        rows = [r for result in pool.map(simulate, cases) for r in result]
    with out.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print(len(rows), 'annual records', out)


def numerics():
    for seed in range(3):
        base = Scenario('baseline', seed, years=5)
        for steps in (2, 4):
            yield replace(base, name=f'plant{steps}', plant_steps=steps)
        if seed == 0:
            for n in (2, 4):
                for scale in (False, True):
                    yield replace(base, name=f'refine{n}_scale{int(scale)}',
                                  refinement=n, scale_route=scale)


def followup():
    for seed in range(3):
        for fraction in (.5, 1.):
            yield Scenario(f'extended_{fraction}', seed, years=30,
                           rules=Rules(compensation=fraction))
        for feedback in (0., .5):
            yield Scenario(f'flat_sand_{feedback}', seed, flat=True, noise=.01,
                           profile=0, rules=Rules(entry_feedback=feedback))


if __name__ == '__main__':
    run(suite())
    run(numerics(), OUT.with_name('numerics.csv'))
    run(followup(), OUT.with_name('followup.csv'))

"""Two co-located hybrid populations. Run python3 -m landscape.competition."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product
import numpy as np
from .hybrid_cycle import Config, Patches
from .plants import Rules
from .patch_network import AREA, Roots, neighbours, spread
from .spatial_check import write

SHAPE = (6, 6)
N = int(np.prod(SHAPE))
EDGES = neighbours(SHAPE)
LEFT = np.indices(SHAPE)[1].ravel() < 3
FAST = Config(speed=0, storage=.12, rules=Rules(efficiency=3., stress_loss=.06))
SAVER = Config(speed=0, storage=.32, rules=Rules(efficiency=2.5, stress_loss=.009))
STARTS = ('fast_only', 'saver_only', 'equal', 'rare_fast', 'rare_saver', 'mixed_fast', 'mixed_saver')


def allocate(shoot, demand, supply, roots):
    """Partition one canopy request and ration both layers before either update."""
    canopy = shoot.sum(axis=0)
    fraction = shoot / np.maximum(canopy, 1e-30)
    requests = demand[:, None]*fraction*(1-np.exp(-canopy/100))
    total = requests.sum(axis=0)
    evap = np.minimum(supply, 4-total)
    top, bottom = roots(supply-evap, supply, total)
    uptake = requests*((top+bottom)/np.maximum(total, 1e-30))
    wet = .85*roots.upper+.15*roots.lower > 2
    residual = (2*supply-evap-roots.upper-roots.lower-uptake.sum(axis=0)).sum()*AREA
    # Bare ground evaporation is accounted for here, outside both populations.
    return [(requests[i], uptake[i], evap*fraction[i], wet, canopy)
            for i in range(2)], abs(residual)


def initial(start, rng):
    share = np.full(N, .5)
    if start.startswith('mixed'):
        share.fill(.05 if start == 'mixed_fast' else .95)
    elif start != 'equal':
        share.fill(float(start in ('fast_only', 'rare_saver')))
        if start.startswith('rare'):
            for mask in (LEFT, ~LEFT):
                site = rng.choice(np.flatnonzero(mask))
                share[site] = 1-share[site]
    return np.stack((share, 1-share))


def run(job, cycles=10):
    habitat, start, seed = job
    neutral = habitat == 'neutral'
    rng = np.random.default_rng(seed+500)
    roots = Roots(SHAPE, .4)
    demand = np.array([3.2, 3.2 if neutral else 2.4])
    plants = []
    for i, share in enumerate(initial(start, rng)):
        cfg = FAST if neutral or i == 0 else SAVER
        p = Patches(N, seed*2+i, cfg, area=AREA)
        p.shoot = 150*AREA*share
        p.reserve = 50*AREA*share
        p.buds, p.developing = p.units(5*AREA*share)
        p.cleanup()
        plants.append(p)
    expected = np.array([p.mass().sum() for p in plants])
    rows = []
    mass_error = water_error = 0.
    for day in range(cycles*360+1):
        shoot = np.stack([p.shoot for p in plants])/AREA
        if day % 180 == 0:
            row = dict(habitat=habitat, start=start, seed=seed, day=day,
                       mass_error=mass_error, water_error=water_error)
            for tag, p, density in zip(('fast', 'saver'), plants, shoot):
                row[tag] = density.mean()
                row[tag+'_left'] = density[LEFT].mean()
                row[tag+'_right'] = density[~LEFT].mean()
                row[tag+'_living'] = np.count_nonzero(p.area)
            rows.append(row)
        if day == cycles*360:
            break
        dry = day % 360 < 180
        if habitat == 'mosaic':
            supply = np.where(LEFT, 8., 2. if dry else 8.)
        else:
            supply = np.full(N, 2. if habitat == 'seasonal' and dry else 8.)
        fluxes, error = allocate(shoot, demand, supply, roots)
        water_error = max(water_error, error)
        for i, p in enumerate(plants):
            f = p.step(supply, supply, community=fluxes[i])
            expected[i] += (f['growth']-f['respiration']).sum()
            if day % 10 == 0 and (neutral or i == 0 or day % 20 == 0):
                spread(p, EDGES, supply/8, p.rng)
            mass_error = max(mass_error, abs(p.mass().sum()-expected[i]))
        if mass_error > 1e-7 or water_error > 1e-9:
            raise ArithmeticError('Community accounting failed')
    return rows


if __name__ == '__main__':
    jobs = product(('wet', 'seasonal', 'mosaic', 'neutral'), STARTS, range(6))
    with ProcessPoolExecutor(max_workers=4) as pool:
        write('competition.csv', [row for trial in pool.map(run, jobs) for row in trial])

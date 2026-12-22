"""Reciprocal introductions into established hybrid populations."""
from dataclasses import replace
from concurrent.futures import ProcessPoolExecutor
from itertools import product
import numpy as np
from .competition import AREA, FAST, SAVER, N, SHAPE, LEFT, EDGES, allocate
from .patch_network import Roots, spread
from .hybrid_cycle import Patches
from .spatial_check import write

HABITATS = ('wet', 'seasonal', 'mosaic', 'uniform')


def network(count):
    """Tile disconnected landscapes, retaining all local edges."""
    roots = Roots(SHAPE, .4)
    offsets = N*np.arange(count)[:, None]
    def tile(indices):
        return (indices+offsets).ravel()
    # Roots expects the local requests first for its lateral diagnostic.
    for key in ('plant', 'site', 'weight'):
        x = getattr(roots, key)
        repeat = (lambda a: np.tile(a, count)) if key == 'weight' else tile
        setattr(roots, key, np.r_[repeat(x[:N]), repeat(x[N:])])
    roots.n *= count
    return roots, tuple(tile(a) for a in EDGES)


def water(habitat, dry):
    if dry and habitat == 'mosaic':
        return np.where(LEFT, 8., 2.)
    return np.full(N, {'seasonal': 2., 'uniform': 5.}.get(habitat, 8.) if dry else 8.)


def introduce(p):
    p.area.fill(AREA)
    p.shoot.fill(7.5*AREA)
    p.reserve.fill(2.5*AREA)
    p.buds, p.developing = p.units(np.full(p.area.size, .25*AREA))


def run(job, cycles=30, count=6, burn=5, support_density=None, **traits):
    habitat, invader = job
    roots, edges = network(count)
    plants = [Patches(count*N, 710+i, replace(cfg, support_density=support_density, **traits), area=AREA, shoot=150*AREA,
                      reserve=50*AREA, bud_mass=5*AREA) for i, cfg in enumerate((FAST, SAVER))]
    plants[invader] = Patches(count*N, 810+invader, plants[invader].cfg,
                             area=AREA, shoot=0, reserve=0, bud_mass=0)
    supplies = [np.tile(water(habitat, dry), count) for dry in (False, True)]
    def total(x):
        return x.reshape(count, N).sum(axis=1)
    expected = [total(p.mass()) for p in plants]
    rows = []
    error = residual = 0.
    for day in range(-burn*360, cycles*360+1):
        if day == 0:
            introduce(plants[invader])
            expected[invader] += total(plants[invader].mass())
        shoot = np.stack([p.shoot for p in plants])/AREA
        if day >= 0 and day % 360 == 0:
            for k in range(count):
                row = dict(habitat=habitat, arrival=('fast','saver')[invader],
                           replicate=k, cycle=day//360, mass_error=error, water_error=residual)
                for tag, p, density in zip(('fast','saver'), plants, shoot):
                    x = density.reshape(count,N)[k]
                    row[tag] = x.mean()
                    row[tag+'_left'] = x[LEFT].mean()
                    row[tag+'_right'] = x[~LEFT].mean()
                    row[tag+'_sites'] = np.count_nonzero(p.area.reshape(count,N)[k])
                rows.append(row)
        if day == cycles*360:
            break
        supply = supplies[day % 360 < 180]
        flux, err = allocate(shoot, np.array([3.2,2.4]), supply, roots)
        residual = max(residual, err)
        for i,p in enumerate(plants):
            f = p.step(supply, supply, community=flux[i])
            expected[i] += total(f['growth']-f['respiration'])
            if day % (10+10*i) == 0:
                spread(p, edges, supply/8, p.rng)
            error = max(error, abs(total(p.mass())-expected[i]).max())
        if error > 1e-7 or residual > 1e-9:
            raise ArithmeticError('Budget failed')
    return rows


if __name__ == '__main__':
    with ProcessPoolExecutor(4) as pool:
        write('introductions.csv', [r for trial in pool.map(run, product(HABITATS, range(2)))
                                    for r in trial])

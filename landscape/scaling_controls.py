"""Compare identical labels in wet and interrupted supply."""
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from copy import deepcopy
import numpy as np
from .hybrid_cycle import Patches
from .competition import AREA, FAST, N, allocate
from .rarity import network
from .subdivision import FRACTIONS, run
from .spatial_check import write

THRESHOLDS = (None, 75., 150., 300.)


def recovery(threshold, repeats=6, **traits):
    count = len(FRACTIONS)*repeats
    roots, _ = network(count)
    cfg = replace(FAST, support_density=threshold, **traits)
    share = np.repeat(FRACTIONS, repeats*N)
    plants = []
    for i, fraction in enumerate((share, 1-share)):
        p = Patches(count*N, 910+i, cfg, area=AREA)
        p.shoot = 150*AREA*fraction
        p.reserve = 50*AREA*fraction
        p.buds, p.developing = p.units(5*AREA*fraction)
        p.cleanup()
        plants.append(p)

    def advance(pair, days, water):
        supply = np.full(count*N, water)
        for _ in range(days):
            shoot = np.stack([p.shoot for p in pair])/AREA
            flux, err = allocate(shoot, np.full(2, 3.2), supply, roots)
            if err > 1e-9:
                raise ArithmeticError('Water accounting failed')
            for p, f in zip(pair, flux):
                p.step(supply, supply, community=f)

    advance(plants, 720, 8.)
    rows = []
    previous = 0
    for duration in (180, 720, 1800):
        advance(plants, duration-previous, 0.)
        previous = duration
        restored = deepcopy(plants)
        before = (plants[0].buds+plants[1].buds).reshape(count,N)
        advance(restored, 180, 8.)
        a,b = (p.shoot.reshape(count,N)/AREA for p in restored)
        for k in range(count):
            rows.append(dict(threshold=threshold or 'fixed', start=FRACTIONS[k//repeats],
                             replicate=k%repeats, dry_days=duration,
                             buds_sites=np.count_nonzero(before[k]),
                             active_sites=np.count_nonzero(a[k]+b[k]),
                             first=a[k].mean(), second=b[k].mean()))
    return rows


def controls(threshold):
    rows = run('reference', support_density=threshold)
    if threshold == 150.:
        rows.extend(run('no_activation', support_density=threshold))
        rows.extend(run('no_upkeep', support_density=threshold))
    for r in rows:
        r['threshold'] = threshold or 'fixed'
    return rows, recovery(threshold)


if __name__ == '__main__':
    with ProcessPoolExecutor(4) as pool:
        results = list(pool.map(controls, THRESHOLDS))
    for i, name in enumerate(('scaled_subdivision.csv','scaled_recovery.csv')):
        write(name, [r for result in results for r in result[i]])

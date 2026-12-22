"""Wet identical-trait controls with independent storage mechanisms switched off."""
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
import numpy as np
from .competition import FAST, N, AREA, allocate
from .rarity import network
from .hybrid_cycle import Patches
from .spatial_check import write

MODES = dict(reference=FAST, no_activation=replace(FAST, recruit=0),
             no_upkeep=replace(FAST, rules=replace(FAST.rules, maintenance=0)),
             no_storage=replace(FAST, storage=0),
             no_bud_growth=replace(FAST, bud_fraction=0),
             neither=replace(FAST, storage=0, bud_fraction=0),
             shoot_only=replace(FAST, storage=0, bud_fraction=0, recruit=0))
FRACTIONS = (0., .05, .5, .95)


def run(mode, cycles=10, repeats=6, support_density=None, **traits):
    cfg = replace(MODES[mode], support_density=support_density, **traits)
    count = repeats*len(FRACTIONS)
    roots, _ = network(count)
    fraction = np.repeat(FRACTIONS, repeats*N)
    plants = []
    for i, share in enumerate((fraction, 1-fraction)):
        p = Patches(count*N, 900+i, cfg, area=AREA)
        p.shoot = 150*AREA*share
        p.reserve = 50*AREA*share
        p.buds, p.developing = p.units(5*AREA*share)
        p.cleanup()
        plants.append(p)
    supply = np.full(count*N, 8.)
    rows = []
    for day in range(360*cycles+1):
        shoot = np.stack([p.shoot for p in plants])/AREA
        if day % 360 == 0:
            def mean(x):
                return x.reshape(count,N).mean(axis=1)
            a,b = map(mean, shoot)
            reserve = mean(sum(p.reserve for p in plants))/AREA
            buds = mean(sum(p.buds*cfg.unit+p.developing for p in plants))/AREA
            for k in range(count):
                rows.append(dict(mode=mode, start=FRACTIONS[k//repeats], replicate=k%repeats,
                                 cycle=day//360, share=a[k]/(a[k]+b[k]), shoots=a[k]+b[k],
                                 reserves=reserve[k], buds=buds[k]))
        if day == 360*cycles:
            break
        flux, err = allocate(shoot, np.full(2,3.2), supply, roots)
        if err > 1e-9:
            raise ArithmeticError('Water accounting failed')
        for p, f in zip(plants, flux):
            p.step(supply, supply, community=f)
    return rows


if __name__ == '__main__':
    with ProcessPoolExecutor(4) as pool:
        write('subdivision.csv', [r for trial in pool.map(run, MODES) for r in trial])

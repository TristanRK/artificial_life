"""Synthetic seasonal comparison. Run python3 -m landscape.biology_check."""
from copy import deepcopy
import numpy as np
from .hydrology import Catchment
from .plants import establish


def main():
    for layout in ('uniform', 'mixed', 'shuffled'):
        w = Catchment(n=32)
        if layout == 'uniform':
            w.soil.fill(1)
        elif layout == 'shuffled':
            np.random.default_rng(42).shuffle(w.soil.reshape(-1))
        w.configure({'weather': 'seasonal'})
        w.plants = establish(w.soil.shape)
        for _ in range(365):
            w.step()
        drought = deepcopy(w)
        drought.dry_until = 425
        for day in range(1, 366):
            for world in (w, drought):
                world.step()
                assert abs(world.residual()) < 1e-7
            if day in (60, 180, 365):
                print(layout, day, *[round(x.history[-1]['shoots'], 3) for x in (w, drought)])


if __name__ == '__main__':
    main()

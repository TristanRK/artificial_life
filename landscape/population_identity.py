"""Matched labels, pooled demography and separate populations."""
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
from dataclasses import replace
import numpy as np
from .bud_resolution import SIZES
from .competition import AREA, FAST, N, allocate
from .hybrid_cycle import Patches
from .rarity import network
from .spatial_check import write

FRACTIONS = (.05, .5)
POOLS = ('shoot', 'reserve', 'developing', 'buds', 'litter', 'area')


class Labels:
    """Track one label and infer the complement. Never draw from the plant RNG."""
    def __init__(self, plant, fraction):
        self.rng = np.random.default_rng(981)
        self.share = fraction.copy()
        self.buds = self.rng.binomial(plant.buds, fraction)

    def update(self, plant, old_buds, flux):
        # Sample who died, then who recruited, without replacement.
        dead = self.rng.hypergeometric(self.buds, old_buds-self.buds, flux['dead'])
        self.buds -= dead
        survivors = old_buds-flux['dead']
        recruits = self.rng.hypergeometric(self.buds, survivors-self.buds, flux['recruits'])
        self.buds -= recruits
        self.buds += self.rng.binomial(flux['formed'], self.share)
        # Net vegetative change follows existing shoots. Recruits carry bud labels.
        mass = plant.cfg.unit + plant.cfg.activation
        base = np.maximum(0., plant.shoot-mass*flux['recruits'])
        tagged = base*self.share + mass*recruits
        self.share = np.divide(tagged, plant.shoot, out=np.zeros_like(tagged),
                               where=plant.shoot>0)
        if np.any(self.buds>plant.buds) or np.any(self.share>1+1e-12):
            raise ArithmeticError('Invalid label partition')
        self.share = np.clip(self.share, 0., 1.)


class Trial:
    def __init__(self, size, repeats):
        self.repeats = repeats
        self.count = repeats*len(FRACTIONS)
        self.roots, _ = network(self.count)
        cfg = replace(FAST, unit=size, activation=size, support_density=150.,
                      maintain_developing=True)
        fraction = np.repeat(FRACTIONS, repeats*N)
        self.single = Patches(fraction.size, 980, cfg, area=AREA, shoot=150*AREA,
                              reserve=50*AREA, bud_mass=5*AREA)
        self.pooled = deepcopy(self.single)
        self.labels = Labels(self.pooled, fraction)
        self.separate = []
        for i, share in enumerate((fraction, 1-fraction)):
            p = deepcopy(self.single)
            p.rng = np.random.default_rng(982+i)
            p.shoot *= share
            p.reserve *= share
            p.developing *= share
            p.buds = self.labels.buds.copy() if i == 0 else p.buds-self.labels.buds
            self.separate.append(p)
        self.residual = 0.

    def advance(self, days, water):
        supply = np.full(self.single.area.size, water)
        for _ in range(days):
            self.single.step(supply, supply, root_allocator=self.roots)
            before = self.pooled.buds.copy()
            flux = self.pooled.step(supply, supply, root_allocator=self.roots)
            self.labels.update(self.pooled, before, flux)
            for name in POOLS:
                if not np.array_equal(getattr(self.single,name), getattr(self.pooled,name)):
                    raise ArithmeticError('Label feedback on '+name)
            shoot = np.stack([p.shoot for p in self.separate])/AREA
            parts, error = allocate(shoot, np.full(2,3.2), supply, self.roots)
            self.residual = max(self.residual, error)
            if error > 1e-9:
                raise ArithmeticError('Water budget failed')
            for p, part in zip(self.separate, parts):
                p.step(supply, supply, community=part)

    def census(self, phase):
        a,b = self.separate
        for mode, plants, shoot_a, buds_a in (
                ('single', [self.single], None, None),
                ('pooled', [self.pooled], self.labels.share*self.pooled.shoot, self.labels.buds),
                ('separate', [a,b], a.shoot, a.buds)):
            def total(key):
                return sum(getattr(p,key) for p in plants).reshape(self.count,N)
            shoots, buds = total('shoot'), total('buds')
            reserves, developing = total('reserve'), total('developing')
            for k in range(self.count):
                sl = slice(k*N,(k+1)*N)
                yield dict(unit=a.cfg.unit, start=FRACTIONS[k//self.repeats],
                           replicate=k%self.repeats, phase=phase, mode=mode,
                           active=np.count_nonzero(shoots[k]), bud_sites=np.count_nonzero(buds[k]),
                           shoots=shoots[k].mean()/AREA, reserves=reserves[k].mean()/AREA,
                           buds=buds[k].sum(), developing=developing[k].mean()/AREA,
                           tagged_buds=None if buds_a is None else buds_a[sl].sum(),
                           share=None if shoot_a is None or not shoots[k].sum()
                           else shoot_a[sl].sum()/shoots[k].sum())


def run(size):
    t = Trial(size, 12)
    rows = list(t.census('initial'))
    t.advance(720, 8.)
    rows.extend(t.census('established'))
    drought = deepcopy(t)
    t.advance(2880, 8.)
    rows.extend(t.census('wet_3600'))
    previous = 0
    for duration in (720,1800):
        drought.advance(duration-previous, 0.)
        previous = duration
        rows.extend(drought.census(f'dry_{duration}'))
        restored = deepcopy(drought)
        restored.advance(180, 8.)
        rows.extend(restored.census(f'restored_{duration}'))
    return rows


if __name__ == '__main__':
    with ProcessPoolExecutor(3) as pool:
        write('population_identity.csv', [r for rows in pool.map(run,SIZES) for r in rows])

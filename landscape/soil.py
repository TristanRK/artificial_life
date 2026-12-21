"""Experimental H04b.6 soil columns. All stored depths exclude wilting water."""
from dataclasses import dataclass
import numpy as np

# FAO 56 example 36 and Rosetta class averages. See H04b6.md.
# theta_wp, theta_fc, theta_sat, log10(Ks cm/day), log10(alpha cm^-1), SD(log Ks)
TEXTURES = np.array([
    [.06, .15, .390, 2.022, -1.459, .64],
    [.15, .32, .489, 1.641, -2.182, .27],
    [.23, .35, .481, .983, -1.790, .57],
])


@dataclass(frozen=True, eq=False)
class SoilMap:
    """Fixed cell properties. Supply at initialisation and on every step."""
    conductivity_ratio: np.ndarray
    porosity_loss: np.ndarray

    def __post_init__(self):
        for name in ('conductivity_ratio', 'porosity_loss'):
            a = np.array(getattr(self, name), dtype=float, copy=True)
            if a.ndim != 2 or not np.isfinite(a).all():
                raise ValueError('Expected a finite soil grid')
            a.flags.writeable = False
            object.__setattr__(self, name, a)
        if (self.conductivity_ratio.shape != self.porosity_loss.shape
                or np.any(self.conductivity_ratio <= 0) or np.any(self.porosity_loss < 0)):
            raise ValueError('Invalid soil map')


@dataclass(frozen=True)
class SoilPhysics:
    def columns(self, world):
        return Columns(world, self)

    conductivity_sd: float = 0.
    canopy_gain: float = 0.
    litter_gain: float = 0.
    capillary: bool = True
    grid: SoilMap | None = None

    def __post_init__(self):
        if not (-2 <= self.conductivity_sd <= 2 and 0 <= self.canopy_gain <= 2
                and 0 <= self.litter_gain <= 2):
            raise ValueError('Invalid experimental soil parameters')


class Columns:
    """Temporary copies keep failed surface solves from changing the catchment."""
    def __init__(self, world, physics):
        wp, fc, sat, log_k, log_alpha, sd = np.moveaxis(TEXTURES[world.soil], -1, 0)
        self.upper = world.upper.copy()
        self.lower = world.lower.copy()
        self.fc = (fc-wp)*200
        if physics.grid is not None:
            if physics.grid.porosity_loss.shape != world.soil.shape:
                raise ValueError('Soil map does not match the catchment')
            sat = sat - physics.grid.porosity_loss
            if np.any(sat <= fc):
                raise ValueError('Saturation must exceed field capacity')
        self.max_u = (sat-wp)*200
        self.max_v = (sat-wp)*800
        self.ks = 10 * 10**(log_k + sd*physics.conductivity_sd)
        if physics.grid is not None:
            if (np.any(self.upper > self.max_u + 1e-9)
                    or np.any(self.lower > self.max_v + 1e-9)):
                raise ValueError('Initial water exceeds mapped pore space')
            self.ks *= physics.grid.conductivity_ratio
        self.length = 10 / 10**log_alpha if physics.capillary else 0.
        self.recharge = np.zeros_like(self.upper)
        self.drain = np.zeros_like(self.lower)
        self.multiplier = 1.
        if world.plants is not None:
            from .plants import cover
            litter = world.plants[3].sum(axis=0)
            self.multiplier += (physics.canopy_gain*cover(world.plants)
                                + physics.litter_gain*(1-np.exp(-litter/100)))

    def redistribute(self, days):
        # Drain mobile water above field capacity, bottom first. Solve each
        # linear reservoir exactly for this interval, limiting receiving space.
        out = np.maximum(0, self.lower-4*self.fc) * (
            -np.expm1(-self.ks*days/(self.max_v-4*self.fc)))
        self.lower -= out
        self.drain += out
        transfer = np.minimum(np.maximum(0, self.max_v-self.lower),
                              np.maximum(0, self.upper-self.fc) *
                              -np.expm1(-self.ks*days/(self.max_u-self.fc)))
        self.upper -= transfer
        self.lower += transfer
        self.recharge += transfer

    def budget(self, days):
        space = np.maximum(0, self.max_u-self.upper)
        # Finite-layer gradient proxy, declining from wilting to saturation.
        deficit = space/self.max_u
        rate = self.ks*self.multiplier*(1 + self.length*deficit/200)
        return np.minimum(space, days*rate)

    def mobile(self):
        return (self.upper > self.fc).any() or (self.lower > 4*self.fc).any()

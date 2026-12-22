"""H04 two functional groups. Axes are pool, group, row, column."""
from dataclasses import dataclass
from typing import Callable
import numpy as np


@dataclass(frozen=True)
class Rules:
    compensation: float = 0.
    plants_first: bool = False
    efficiency: float = 2.5
    maintenance: float = .012
    mortality: float = 1.
    capacity: float = 400.
    entry_feedback: float = .5

    # Maximum extraction in mm/day at full cover. None retains H04.
    extraction: float | None = None
    # Experimental fractions of allocated shallow and deep water actually taken.
    uptake_scale: tuple[float, float] = (1., 1.)

    stress_loss: float = .045
    # Optional single-history response, owned by the experiment.
    drought: object | None = None

    def water_demand(self, upper, demand, shade, canopy):
        return demand * (1 - .8 * shade), .8 * demand * canopy

    def __post_init__(self):
        if len(self.uptake_scale)!=2 or not all(0 <= x <= 1 for x in self.uptake_scale):
            raise ValueError('Invalid uptake fractions')
        if self.extraction is not None and not (0 <= self.extraction < np.inf):
            raise ValueError('Invalid extraction capacity')
        if not (0 <= self.stress_loss <= 1 and 0 <= self.compensation <= 1 and 0 <= self.mortality <= 10
                and self.capacity > 0 and min(self.efficiency, self.maintenance,
                                              self.entry_feedback) >= 0):
            raise ValueError('Invalid experimental rates')


@dataclass(frozen=True)
class Strategy:
    """Opt-in rates at selected group/cell locations."""
    mask: np.ndarray
    storage: float | np.ndarray = .2
    restart: float = .12
    upkeep: float = .012
    moisture: float = 2.
    extinction: float = .01
    wet_override: np.ndarray | None = None
    wet_rule: Callable[[np.ndarray, np.ndarray, np.ndarray], np.ndarray] | None = None

    def __post_init__(self):
        storage = np.asarray(self.storage)
        if storage.ndim and storage.shape != self.mask.shape:
            raise ValueError('Storage allocation must match the strategy mask')
        if not (np.all((storage>=0)&(storage<=.95)) and 0 <= self.restart <= 1
                and 0 <= self.upkeep <= 1 and 0 <= self.moisture < np.inf
                and 0 <= self.extinction < np.inf):
            raise ValueError("Invalid plant strategy")
        if self.wet_rule is not None and (not callable(self.wet_rule) or self.wet_override is not None):
            raise ValueError("Choose one regrowth permission source")
        if self.wet_override is not None and (self.wet_override.shape != self.mask.shape
                                               or self.wet_override.dtype != bool):
            raise ValueError("Expected boolean regrowth permission per group and cell")


DEFAULT = Rules()

ROOTS = np.array([.85, .35])[:, None, None]


def establish(shape):
    return np.broadcast_to(np.array([25., 35., 5., 0.])[:, None, None, None],
                           (4, 2, *shape)).copy()


def cover(plants):
    return 1 - np.exp(-plants[0].sum(axis=0) / 100)


def allocate(store, requests):
    """Simultaneous proportional rationing, without priority by group."""
    total = requests.sum(axis=0)
    used = np.minimum(store, total)
    return used, requests * (used / np.maximum(total, 1e-30))


def advance(plants, upper, lower, demand, canopy, *, uptake_roots=None,
            regrowth_roots=None, observe=None, rules=DEFAULT, dt=1., stores=None,
            strategy=None, budget=None, deep_shade=True, deep_uptake=True,
            water_observer=None):
    """Optional H04b experiment overrides. Defaults retain the H04 root weights."""
    uptake_roots = ROOTS if uptake_roots is None else uptake_roots
    regrowth_roots = ROOTS if regrowth_roots is None else regrowth_roots
    shoot, reserve, dormant, litter = plants
    before = plants.sum(axis=(0, 1))
    shade = canopy if deep_shade else 1 - np.exp(-shoot[0] / 100)
    potential, transpiration = rules.water_demand(upper, demand, shade, canopy)
    evap = np.zeros_like(upper) if rules.plants_first else np.minimum(upper, potential)
    requests = transpiration * shoot / np.maximum(shoot.sum(axis=0), 1e-30)
    if not deep_uptake:
        requests[1] = 0
    if rules.drought is not None:
        requests = rules.drought.regulate(requests, dt)
    primary_u = requests * uptake_roots
    primary_v = requests * (1 - uptake_roots)
    if rules.extraction is not None:
        if stores is None:
            raise ValueError('Bounded uptake requires both soil storage capacities')
        cap_u, cap_v = stores
        # Canopy share proxies active root abundance. Relative available water
        # limits conductance linearly below half of each layer's storage.
        rate = rules.extraction * dt * canopy * shoot / np.maximum(shoot.sum(axis=0), 1e-30)
        limit_u = rate * uptake_roots * np.minimum(1, 2 * (upper - evap) / cap_u)
        limit_v = rate * (1 - uptake_roots) * np.minimum(1, 2 * lower / cap_v)
        primary_u = np.minimum(primary_u, limit_u)
        primary_v = np.minimum(primary_v, limit_v)
    top, shallow = allocate(upper - evap, primary_u)
    bottom, deep = allocate(lower, primary_v)
    if rules.compensation:
        ask_u = rules.compensation * np.maximum(0, requests * (1 - uptake_roots) - deep)
        ask_v = rules.compensation * np.maximum(0, requests * uptake_roots - shallow)
        if rules.extraction is not None:
            ask_u = np.minimum(ask_u, np.maximum(0, limit_u - shallow))
            ask_v = np.minimum(ask_v, np.maximum(0, limit_v - deep))
        extra_u, to_upper = allocate(upper - evap - top, ask_u)
        extra_v, to_lower = allocate(lower - bottom, ask_v)
        top = np.minimum(upper - evap, top + extra_u)
        bottom = np.minimum(lower, bottom + extra_v)
        shallow += to_upper
        deep += to_lower
    if rules.uptake_scale != (1., 1.):
        a,b = rules.uptake_scale
        top,shallow = top*a,shallow*a
        bottom,deep = bottom*b,deep*b
    if rules.plants_first:
        evap = np.minimum(upper - top, potential)
    if water_observer is not None:
        water_observer(evap, shallow, deep)
    uptake = shallow + deep
    stress = np.clip(1 - uptake / np.maximum(requests, 1e-30), 0, 1)
    storage, restart, upkeep, moisture = .2, .12, rules.maintenance, 2.
    if strategy is not None:
        if strategy.mask.shape != shoot.shape or strategy.mask.dtype != bool:
            raise ValueError("Expected boolean group and cell mask")
        storage = np.where(strategy.mask, strategy.storage, storage)
        restart = np.where(strategy.mask, strategy.restart, restart)
        upkeep = np.where(strategy.mask, strategy.upkeep, upkeep)
        moisture = np.where(strategy.mask, strategy.moisture, moisture)
    # Buds can restart from stored mass even when all shoots have senesced.
    wet = ((upper - evap - top) * regrowth_roots + (lower - bottom) * (1 - regrowth_roots)) > moisture
    if strategy is not None and strategy.wet_override is not None:
        wet = np.where(strategy.mask, strategy.wet_override, wet)
    if strategy is not None and strategy.wet_rule is not None:
        if dt != 1.:
            raise ValueError("Daily regrowth rules require one plant step per day")
        permission = strategy.wet_rule(upper - evap - top, lower - bottom, wet)
        if permission.shape != wet.shape or permission.dtype != bool:
            raise ValueError("Invalid daily regrowth permission")
        wet = np.where(strategy.mask, permission, wet)
    regrowth = np.minimum(reserve, restart * dt * dormant) * wet * (shoot < 15)
    growth = rules.efficiency * uptake * np.maximum(0, 1 - shoot.sum(axis=0) / rules.capacity)
    bank = np.minimum(storage * growth, np.maximum(0, 50 - reserve))
    buds = np.minimum(.05 * growth, np.maximum(0, 5 - dormant))
    respiration = np.minimum(reserve - regrowth, upkeep * dt * dormant)
    if rules.drought is not None:
        stress, cost = rules.drought.respond(requests, stress, shoot,
                                             reserve - regrowth - respiration, rules)
        respiration = respiration + cost
    loss = shoot * (.008 + rules.stress_loss * stress) * rules.mortality * dt
    death = np.where(reserve <= regrowth + respiration, dormant, 0)
    shoot = shoot - loss + regrowth + growth - bank - buds
    reserve = reserve - regrowth - respiration + bank
    dormant = dormant - death + buds
    cutoff = .01 if strategy is None else np.where(strategy.mask, strategy.extinction, .01)
    extinct = (shoot < cutoff) & (dormant == 0)
    loss = loss + death + np.where(extinct, shoot + reserve, 0)
    result = np.stack([np.where(extinct, 0, shoot), np.where(extinct, 0, reserve),
                       dormant, litter + loss])
    residual = result.sum(axis=(0, 1)) - before - (growth - respiration).sum(axis=0)
    if not (result.min() >= 0 and np.abs(residual).max() < 1e-8):
        raise ArithmeticError('Plant mass budget failed')
    if budget is not None:
        budget(growth, bank, regrowth, respiration, np.where(extinct, reserve, 0), loss)
    if observe is not None:
        observe(shallow, deep, regrowth, bank, respiration, death)
    metrics = dict(shoots=result[0].sum(axis=0).mean(), growth=growth.sum()/upper.size,
                   mortality=loss.sum()/upper.size, respiration=respiration.sum()/upper.size,
                   regrowth=regrowth.sum()/upper.size, mass_error=np.abs(residual).max(),
                   shallow_uptake=top.mean(), deep_uptake=bottom.mean())
    return result, evap, top, bottom, metrics

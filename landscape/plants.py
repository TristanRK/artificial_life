"""H04 two functional groups. Axes are pool, group, row, column."""
import numpy as np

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


def advance(plants, upper, lower, demand, canopy):
    shoot, reserve, dormant, litter = plants
    before = plants.sum(axis=(0, 1))
    evap = np.minimum(upper, demand * (1 - .8 * canopy))
    requests = .8 * demand * canopy * shoot / np.maximum(shoot.sum(axis=0), 1e-30)
    top, shallow = allocate(upper - evap, requests * ROOTS)
    bottom, deep = allocate(lower, requests * (1 - ROOTS))
    uptake = shallow + deep
    stress = np.clip(1 - uptake / np.maximum(requests, 1e-30), 0, 1)
    # Buds can restart from stored mass even when all shoots have senesced.
    wet = ((upper - evap - top) * ROOTS + (lower - bottom) * (1 - ROOTS)) > 2
    regrowth = np.minimum(reserve, .12 * dormant) * wet * (shoot < 15)
    growth = 2.5 * uptake * np.maximum(0, 1 - shoot.sum(axis=0) / 400)
    bank = np.minimum(.2 * growth, np.maximum(0, 50 - reserve))
    buds = np.minimum(.05 * growth, np.maximum(0, 5 - dormant))
    loss = shoot * (.008 + .045 * stress)
    respiration = np.minimum(reserve - regrowth, .012 * dormant)
    death = np.where(reserve <= regrowth + respiration, dormant, 0)
    shoot = shoot - loss + regrowth + growth - bank - buds
    reserve = reserve - regrowth - respiration + bank
    dormant = dormant - death + buds
    extinct = (shoot < .01) & (dormant == 0)
    loss = loss + death + np.where(extinct, shoot + reserve, 0)
    result = np.stack([np.where(extinct, 0, shoot), np.where(extinct, 0, reserve),
                       dormant, litter + loss])
    residual = result.sum(axis=(0, 1)) - before - (growth - respiration).sum(axis=0)
    if not (result.min() >= 0 and np.abs(residual).max() < 1e-8):
        raise ArithmeticError('Plant mass budget failed')
    metrics = dict(shoots=result[0].sum(axis=0).mean(), growth=growth.sum()/upper.size,
                   mortality=loss.sum()/upper.size, respiration=respiration.sum()/upper.size,
                   regrowth=regrowth.sum()/upper.size, mass_error=np.abs(residual).max(),
                   shallow_uptake=top.mean(), deep_uptake=bottom.mean())
    return result, evap, top, bottom, metrics

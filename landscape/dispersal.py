"""Experimental annual seed pulse on the 8 m valley grid."""
import numpy as np
from .plants import DEFAULT

GAP = np.s_[4:8,4:8]


def clear(plants, gap=GAP):
    """Transfer all living mass in the central 4 × 4 cells to litter."""
    plants[3][..., *gap] += plants[:3][..., *gap].sum(axis=0)
    plants[:3][..., *gap] = 0


def spread(seed):
    """Equal shares to four neighbours. Outward shares stay at the source."""
    arrivals = np.zeros_like(seed)
    for axis in (-1,-2):
        for direction in (-1,1):
            moved = np.roll(seed,direction,axis=axis)
            edge = [slice(None)]*seed.ndim
            edge[axis] = 0 if direction==1 else -1
            moved[tuple(edge)] = seed[tuple(edge)]
            arrivals += moved/4
    return arrivals


def pulse(plants, upper, mobile, *, isolated=None, reject=None):
    """Debit shoots, then establish both groups simultaneously or lose to litter."""
    shoot, reserve, buds, litter = plants
    before = plants.sum(axis=(0,2,3))
    seed = .05*np.maximum(shoot-15,0)
    shoot -= seed
    incoming = spread(seed) if mobile else seed
    if mobile and isolated is not None:
        # Outside seeds crossing into the gap die there. Internal dispersal
        # and outward movement continue, including the usual donor costs.
        blocked = spread(np.where(isolated, 0, seed))
        litter[:, isolated] += blocked[:, isolated]
        incoming[:, isolated] = spread(np.where(isolated, seed, 0))[:, isolated]
    # One shared limit on new living mass per cell, in g/m².
    space = np.maximum(0,1-shoot.sum(axis=0)/DEFAULT.capacity)
    limit = 2*space*np.clip(upper/10,0,1)
    accepted = incoming*np.minimum(1,limit/np.maximum(incoming.sum(axis=0),1e-30))
    accepted = np.where(accepted >= .02,accepted,0)
    if reject is not None:
        accepted[reject] = 0  # failed recruits become litter, no redistribution
    shoot += .6*accepted
    reserve += .3*accepted
    buds += .1*accepted
    litter += incoming-accepted
    error = plants.sum(axis=(0,2,3))-before
    if plants.min()<0 or not np.max(abs(error))<1e-8:
        raise ArithmeticError('Seed mass budget failed')
    return incoming, accepted


def step(w, settings, treatment):
    """Apply interventions at dawn, before the normal daily budgets."""
    if w.day == 365:
        clear(w.plants)
    if w.day >= 365 and w.day%365 == 119 and treatment != 'none':
        pulse(w.plants,w.upper,treatment=='mobile')
    w.step(**settings)


def occupied(plants):
    return int((plants[:3].sum(axis=(0,1))[GAP]>.01).sum())

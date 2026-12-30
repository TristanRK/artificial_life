"""One synchronous choice of feeding cell per day, without social information."""
from dataclasses import dataclass, replace
from functools import lru_cache
import math

import numpy as np

CELL_M = 8.


@dataclass(frozen=True)
class Movement:
    policy: str = 'stationary'
    vision_m: float = 16.
    travel_m: float = 16.
    exploration: float = .1
    cost_per_kg_m: float = 2e-6  # illustrative MJ per kg per metre

    quality: float = 0.  # fractional energy contrast, fast versus saver
    travel_buffer_mj: float = 0.
    rest_at: float = .9

    def __post_init__(self):
        if (self.policy not in ('stationary','random','directed','adaptive')
                or not 0 <= self.quality < 1 or not 0 < self.rest_at <= 1
                or not 0 <= self.travel_buffer_mj < math.inf
                or not 0 <= self.exploration <= 1 or
                not all(0 <= v < math.inf for v in
                        (self.vision_m,self.travel_m,self.cost_per_kg_m))):
            raise ValueError('Invalid movement configuration')


@lru_cache(maxsize=1024)
def destinations(row, col, reach, shape=(12,12)):
    """Find reachable cell centres within a closed grid, including the origin."""
    radius = min(max(shape),math.ceil(reach/CELL_M))
    return tuple((r,c,d) for r in range(max(0,row-radius),min(shape[0],row+radius+1))
                 for c in range(max(0,col-radius),min(shape[1],col+radius+1))
                 if (d := CELL_M*math.hypot(r-row,c-col)) <= reach)


def food_values(world, movement):
    """A synthetic contrast in metabolisable energy per kg of digested tissue."""
    return np.array([1+movement.quality if name.startswith('fast')
                     else 1-movement.quality for name in world.strategies])


def diet(supply, amount, values, selective):
    """Take a proportional bite or exhaust the higher-value class first."""
    total = supply.sum()
    fractions = supply/total if total else np.zeros_like(supply)
    if selective and values.max()>values.min() and amount>0:
        preferred = values==values.max()
        best = supply[preferred].sum()
        low = supply[~preferred].sum()
        first = min(amount,best)
        if best:
            fractions[preferred] = supply[preferred]/best*(first/amount)
        if low:
            fractions[~preferred] = supply[~preferred]/low*((amount-first)/amount)
    return fractions


def move(world, animals, residual, movement, rng, reach_m=None, requests=None):
    """All choices see the same dawn forage. Pay travel before feeding."""
    shoots = world.plants[0]
    total = shoots.sum(axis=0)
    available = np.maximum(0.,total-residual)*CELL_M**2/1000
    adaptive = movement.policy=='adaptive'
    values = food_values(world,movement) if adaptive else None
    best_quality = values.max() if adaptive else 1.
    arrivals, trips = [], {}
    for a in sorted(animals,key=lambda animal:animal.name):
        unit_cost = a.mass_kg*movement.cost_per_kg_m
        hunger = 1-a.reserve_mj/a.traits.capacity_mj
        rest = (adaptive and not a.tissue_loss_mj and a.reserve_mj>=movement.rest_at*a.traits.capacity_mj
                and a.reserve_mj>=a.traits.maintenance_mj)
        # Unsuccessful feeding increases exploration even when no forage is visible.
        probability = movement.exploration
        if adaptive:
            probability = min(1., probability*(1+hunger)+.15*min(3,a.failures))
        search = not rest and (movement.policy=='random' or (
            movement.policy in ('directed','adaptive') and rng.random()<probability))
        reach = movement.travel_m if search else min(movement.travel_m,movement.vision_m)
        if reach_m is not None:
            reach = reach_m if search else min(reach_m, movement.vision_m)
        if movement.policy=='stationary' or rest:
            reach = 0.
        travel_energy = a.reserve_mj+a.tissue_mj
        candidates = [(r,c,d) for r,c,d in destinations(a.row,a.col,reach,world.z.shape)
                      if d*unit_cost <= travel_energy]
        if not search and not rest and len(candidates)>1:
            request = requests[a.name] if requests is not None else a.request(best_quality)
            yield_mj = a.traits.yield_mj
            if adaptive:
                scores = []
                for r,c,d in candidates:
                    supply = shoots[:,r,c]*(available[r,c]/max(total[r,c],1e-30))
                    amount = min(request,available[r,c])
                    mix = diet(supply,amount,values,True)
                    benefit = amount*yield_mj*float(mix@values)
                    scores.append(benefit-(1+4*(1-hunger))*d*unit_cost)
            else:
                scores = [min(request,available[r,c])*yield_mj-d*unit_cost
                          for r,c,d in candidates]
            best = max(scores)
            candidates = [dest for dest,s in zip(candidates,scores) if s==best]
        r,c,d = candidates[int(rng.integers(len(candidates)))]
        cost = d*unit_cost
        draw = max(0.,cost-a.reserve_mj)
        loss = min(a.traits.tissue_capacity_mj,a.tissue_loss_mj+draw)
        arrivals.append(replace(a,row=r,col=c,reserve_mj=max(0.,a.reserve_mj-cost),
                                tissue_loss_mj=loss))
        trips[a.name] = dict(from_row=a.row,from_col=a.col,distance_m=d,
                             travel_tissue_mj=draw,dawn_tissue_mj=a.tissue_mj,
                             travel_mj=cost,dawn_mj=a.reserve_mj,explored=bool(search),
                             resting=bool(rest),hunger=hunger,failures_before=a.failures)
    return arrivals,trips

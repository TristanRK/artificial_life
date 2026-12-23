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

    def __post_init__(self):
        if (self.policy not in ('stationary','random','directed')
                or not 0 <= self.exploration <= 1 or
                not all(0 <= v < math.inf for v in
                        (self.vision_m,self.travel_m,self.cost_per_kg_m))):
            raise ValueError('Invalid movement configuration')


@lru_cache(maxsize=1024)
def destinations(row, col, reach):
    """Cell centres in a closed 96 m square. Staying put is always possible."""
    return tuple((r,c,d) for r in range(12) for c in range(12)
                 if (d := CELL_M*math.hypot(r-row,c-col)) <= reach)


def move(world, animals, residual, movement, rng):
    """All choices see the same dawn forage. Pay travel before feeding."""
    available = np.maximum(0.,world.plants[0].sum(axis=0)-residual)*CELL_M**2/1000
    arrivals, trips = [], {}
    for a in sorted(animals,key=lambda animal:animal.name):
        unit_cost = a.traits.body_kg*movement.cost_per_kg_m
        search = movement.policy=='random' or (
            movement.policy=='directed' and rng.random()<movement.exploration)
        reach = movement.travel_m if search else min(movement.travel_m,movement.vision_m)
        if movement.policy=='stationary':
            reach = 0.
        candidates = [(r,c,d) for r,c,d in destinations(a.row,a.col,reach)
                      if d*unit_cost <= a.reserve_mj]
        if not search:
            # Expected usable energy, ignoring other animals' future choices.
            scores = [min(a.request(),available[r,c])*a.traits.yield_mj-d*unit_cost
                      for r,c,d in candidates]
            best = max(scores)
            candidates = [dest for dest,s in zip(candidates,scores) if s==best]
        r,c,d = candidates[int(rng.integers(len(candidates)))]
        cost = d*unit_cost
        arrivals.append(replace(a,row=r,col=c,reserve_mj=a.reserve_mj-cost))
        trips[a.name] = dict(from_row=a.row,from_col=a.col,distance_m=d,
                             travel_mj=cost,dawn_mj=a.reserve_mj,explored=bool(search))
    return arrivals,trips

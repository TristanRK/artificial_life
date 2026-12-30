"""Fixed-demand forage allocation on a shared edible-stock ledger."""
from dataclasses import dataclass
import math

import numpy as np

from .foraging import CELL_M, Movement, destinations
from .grazing import Physiology

CELL_M2 = CELL_M ** 2
ADULT = Physiology(tissue_fraction=.1)
MEAL_KG = ADULT.maintenance_mj / ADULT.yield_mj
FOUNDERS = 4
DEMAND_KG = FOUNDERS * MEAL_KG


@dataclass(frozen=True)
class Claim:
    name: str
    row: int
    col: int
    mass_kg: float
    energy_mj: float


def edible_stock(plants, residual=10.):
    return np.maximum(0., plants[0].sum(axis=0) - residual) * CELL_M2 / 1000


def global_optimistic(stock, demand=DEMAND_KG):
    return min(float(np.sum(stock)), demand)


def claims_from(animals):
    return [Claim(animal.name, animal.row, animal.col, animal.mass_kg,
                  animal.reserve_mj + animal.tissue_mj)
            for animal in animals]


def allocate_local(stock, animals, demand_each=MEAL_KG):
    remaining = np.array(stock, dtype=float, copy=True)
    taken = 0.
    for animal in sorted(claims_from(animals), key=lambda item: item.name):
        bite = min(demand_each, remaining[animal.row, animal.col])
        remaining[animal.row, animal.col] -= bite
        taken += bite
    return taken, remaining


def _better(candidate, best):
    intake, distance, first, second = candidate
    best_intake, best_distance, best_first, best_second = best
    return (intake > best_intake + 1e-12
            or (abs(intake - best_intake) <= 1e-12 and (
                distance < best_distance - 1e-12
                or (abs(distance - best_distance) <= 1e-12 and (
                    first < best_first or (first == best_first and second < best_second))))))


def allocate_stops(stock, animals, movement=Movement('directed'), demand_each=MEAL_KG, stops=2):
    """Shared mobile search. stops=1 disables the second search."""
    if stops not in (1, 2):
        raise ValueError('Mobile allocation uses one or two stops')
    remaining = np.array(stock, dtype=float, copy=True)
    taken = 0.
    shape = remaining.shape
    for animal in sorted(claims_from(animals), key=lambda item: item.name):
        unit = animal.mass_kg * movement.cost_per_kg_m
        origin = (animal.row, animal.col)
        best = (0., 0., origin, origin)
        for row, col, distance in destinations(animal.row, animal.col, movement.travel_m, shape):
            if distance * unit > animal.energy_mj:
                continue
            first = min(demand_each, remaining[row, col])
            candidate = (first, distance, (row, col), (row, col))
            if _better(candidate, best):
                best = candidate
            leftover = demand_each - first
            if stops == 1 or leftover <= 1e-12:
                continue
            for next_row, next_col, step in destinations(row, col, movement.travel_m - distance, shape):
                route = distance + step
                if step <= 0 or route * unit > animal.energy_mj:
                    continue
                extra = 0. if (next_row, next_col) == (row, col) else remaining[next_row, next_col]
                candidate = (first + min(leftover, extra), route, (row, col), (next_row, next_col))
                if _better(candidate, best):
                    best = candidate
        intake, _, first, second = best
        bite = min(demand_each, remaining[first])
        remaining[first] -= bite
        if second != first:
            rest = min(demand_each - bite, remaining[second])
            remaining[second] -= rest
            bite += rest
        taken += bite
        if not math.isfinite(taken):
            raise ArithmeticError('Mobile allocation failed')
    return taken, remaining


def allocate_one_stop(stock, animals, movement=Movement('directed'), demand_each=MEAL_KG):
    return allocate_stops(stock, animals, movement, demand_each, stops=1)


def allocate_two_stop(stock, animals, movement=Movement('directed'), demand_each=MEAL_KG):
    return allocate_stops(stock, animals, movement, demand_each, stops=2)


def living_demand(animals, demand_each=MEAL_KG):
    return demand_each * len(animals)


def compare_day(plants, animals, residual=10., movement=Movement('directed')):
    stock = edible_stock(plants, residual)
    local, _ = allocate_local(stock, animals)
    one_stop, _ = allocate_one_stop(stock, animals, movement)
    two_stop, _ = allocate_two_stop(stock, animals, movement)
    return dict(
        edible_kg=float(stock.sum()),
        global_kg=global_optimistic(stock),
        local_kg=local,
        one_stop_kg=one_stop,
        two_stop_kg=two_stop,
        demand_kg=DEMAND_KG,
        living_demand_kg=living_demand(animals),
    )


def withdraw_global(plants, demand, residual=10.):
    """Remove edible stock in proportion to each cell's edible mass.

    This global reference ignores location, travel and shared-cell conflict.
    It records whether a daily withdrawal is stock-feasible. It does not
    establish that a herd could reach that food.
    """
    taken, _ = withdraw_shoots(plants, demand, residual)
    return taken


def withdraw_shoots(plants, demand, residual=10.):
    """Withdraw edible stock and return the shoot debit used by that removal."""
    stock = edible_stock(plants, residual)
    available = float(stock.sum())
    taken = min(available, demand)
    debit = np.zeros_like(plants[0])
    if taken <= 0 or available <= 0:
        return 0., debit
    scale = taken / available
    edible_density = np.maximum(0., plants[0].sum(axis=0) - residual)
    cell_debit = edible_density * scale
    total = plants[0].sum(axis=0)
    for index in range(plants.shape[1]):
        share = np.divide(plants[0, index], total, out=np.zeros_like(total), where=total > 0)
        debit[index] = cell_debit * share
        plants[0, index] = np.maximum(0., plants[0, index] - debit[index])
    return taken, debit


def restore_shoots(plants, debit):
    """Return a recorded shoot debit after the plant update.

    The replenished positive control uses this external return. It is not a
    plant process. Adding the dawn debit does not recreate the ungrazed path,
    because growth saw the depleted shoots.
    """
    plants[0] += debit
    return float(debit.sum() * CELL_M2 / 1000)

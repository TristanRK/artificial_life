"""Read-only two-stop opportunity audit along the original one-stop trajectories."""
from .foraging import destinations
from .harvest_recovery import start_trial, meal_supply


def meal_options(animal, supply, movement):
    energy = animal.reserve_mj + animal.tissue_mj
    cost = animal.mass_kg * movement.cost_per_kg_m
    limit = movement.travel_m
    request = animal.request()

    def sufficient(food, distance):
        intake = min(food, request) * animal.traits.yield_mj
        return intake >= animal.traits.maintenance_mj + distance * cost

    first = [(r, c, d) for r, c, d in destinations(animal.row, animal.col, limit, supply.shape)
             if d * cost <= energy]
    if any(sufficient(supply[r, c], d) for r, c, d in first):
        return 1
    for r, c, d in first:
        for y, x, step in destinations(r, c, limit - d, supply.shape):
            distance = d + step
            if step > 0 and distance * cost <= energy and sufficient(
                    supply[r, c] + supply[y, x], distance):
                return 2
    return 0


def audit(n):
    missing = rescued = 0
    for weather in range(6):
        for seed in range(2):
            trial, _, _ = start_trial(n, weather, seed, 1., False)
            while trial.animals and trial.world.day < 425:
                supply = meal_supply(trial.world)
                for animal in trial.animals:
                    if animal.reserve_mj + animal.tissue_mj <= 1e-8:
                        continue
                    stops = meal_options(animal, supply, trial.movement)
                    missing += stops != 1
                    rescued += stops == 2
                trial.run(1)
    return missing, rescued


if __name__ == '__main__':
    for size in (12, 24):
        missing, rescued = audit(size)
        print(f'{size} cells per side | {rescued}/{missing} ({rescued/missing:.1%})')

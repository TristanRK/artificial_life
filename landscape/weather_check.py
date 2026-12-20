"""Paired H03 experiment. Run with python3 -m landscape.weather_check."""
from copy import deepcopy
from .hydrology import Catchment


def main():
    control = Catchment()
    control.configure({'weather': 'seasonal'})
    for _ in range(365):
        control.step()
    active = deepcopy(control)
    active.dry_until = 425
    for day in range(1, 366):
        for world in (control, active):
            world.step()
            assert abs(world.residual()) < 1e-7
        if day in (60, 180, 365):
            for name, world in [('control', control), ('drought', active)]:
                rows = world.history[365:]
                print(day, name, 'rain', round(sum(r['rain'] for r in rows), 3),
                      'storage', round(world.storage(), 3),
                      'uptake', round(sum(r['uptake'] for r in rows), 3))


if __name__ == '__main__':
    main()

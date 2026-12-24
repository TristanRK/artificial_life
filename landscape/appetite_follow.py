"""Follow the three appetite-1.0 juvenile survivors past day 790."""
import numpy as np

from .appetite_survivors import ADULT_MEAL, CASES, edible, nearest_meal_m, start
from .spatial_check import write

MAX_DAY = 2000


def follow(weather, seed, name):
    trial, ungrazed = start(weather, seed, 1.0)
    rows = []
    born = False
    first_floor = None
    matured_day = ''
    while trial.world.day < MAX_DAY:
        animal = next((item for item in trial.animals if item.name == name), None)
        if animal is None:
            if born or not trial.animals:
                break
            trial.run(1)
            ungrazed.run(1)
            continue
        born = True
        supply = edible(trial.world)
        dawn = dict(
            dawn=trial.world.day,
            ref=animal.traits.body_kg,
            row=animal.row,
            col=animal.col,
            local=float(supply[animal.row, animal.col]),
            adult_meals=int(np.count_nonzero(supply >= ADULT_MEAL)),
            adult_nearest=nearest_meal_m(animal, supply),
            tissue=animal.tissue_mj,
            reserve=animal.reserve_mj,
            juvenile=animal.juvenile,
        )
        trial.run(1)
        ungrazed.run(1)
        record = next(item for item in trial.history
                      if item['day'] == trial.world.day and item['name'] == name)
        still = next((item for item in trial.animals if item.name == name), None)
        dawn.update(
            day=record['day'],
            growth=record.get('growth_kg', 0.),
            intake=record['intake_kg'],
            unmet=record['unmet_mj'],
            condition=record['condition'],
            ref_after=still.traits.body_kg if still is not None else dawn['ref'],
            juvenile_after=still.juvenile if still is not None else dawn['juvenile'],
        )
        rows.append(dawn)
        if record.get('matured'):
            matured_day = record['day']
            break
        if (first_floor is None and record['condition'] is not None
                and record['condition'] <= 1e-10 and record['unmet_mj'] > 1e-8):
            first_floor = dawn
        if still is None:
            break
    birth = next(item for item in trial.births if item['name'] == name)
    death = next((item for item in trial.deaths if item['name'] == name), None)
    end = next((item for item in trial.animals if item.name == name), None)
    day_790 = next(item for item in rows if item['day'] == 790)
    window = []
    if first_floor is not None:
        window = [item for item in rows
                  if first_floor['day'] <= item['day'] <= first_floor['day'] + 13]
    return dict(
        weather=weather, seed=seed, name=name,
        birth_day=birth['day'],
        day_790_ref_kg=day_790['ref_after'],
        day_790_juvenile=int(day_790['juvenile_after']),
        death_day='' if death is None else death['day'],
        death_cause='' if death is None else death['cause'],
        matured_day=matured_day,
        alive_end=int(end is not None),
        juvenile_end=int(bool(end and end.juvenile)),
        peak_ref_kg=max(item['ref'] for item in rows),
        growth_kg=sum(item['growth'] for item in rows),
        growth_after_790_kg=sum(item['growth'] for item in rows if item['dawn'] >= 790),
        first_floor_day='' if first_floor is None else first_floor['day'],
        floor_local_kg='' if first_floor is None else first_floor['local'],
        floor_adult_nearest_m='' if first_floor is None or first_floor['adult_nearest'] is None
        else first_floor['adult_nearest'],
        floor_adult_meals='' if first_floor is None else first_floor['adult_meals'],
        window_reach16_days=sum(item['adult_nearest'] is not None and item['adult_nearest'] <= 16.
                                for item in window),
        recovered_90=int(any(item['day'] > (first_floor['day'] if first_floor else 0)
                             and item['condition'] is not None and item['condition'] >= .9
                             for item in rows)),
        births_after_790=sum(item['day'] >= 790 for item in trial.births),
        end_day=rows[-1]['day'] if rows else '',
    )


def run():
    return [follow(weather, seed, name) for weather, seed, name in CASES]


if __name__ == '__main__':
    write('appetite_follow.csv', run())

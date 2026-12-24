"""Diagnose why the three appetite-1.0 juveniles persist without maturing."""
from statistics import median

import numpy as np

from .annual_grazing import ENTRY_DAY
from .foraging import CELL_M, Movement
from .grazing import Grazer, GrazingTrial, Physiology
from .integrated import Integrated
from .multiyear_trials import FOLLOW_DAYS
from .spatial_check import write

CELL_M2 = CELL_M**2
ADULT_MEAL = Physiology(tissue_fraction=.1).maintenance_mj / Physiology(tissue_fraction=.1).yield_mj
CASES = ((0, 0, 'birth-2'), (1, 1, 'birth-1'), (2, 1, 'birth-2'))


def edible(world, residual=10.):
    return np.maximum(0., world.plants[0].sum(axis=0) - residual) * CELL_M2 / 1000


def nearest_meal_m(animal, supply, need=ADULT_MEAL):
    rows, cols = np.where(supply >= need)
    if len(rows) == 0:
        return None
    return float((CELL_M * np.hypot(rows - animal.row, cols - animal.col)).min())


def start(weather, seed, multiplier):
    world = Integrated(n=24, strategies=('fast', 'saver'), movement='both')
    world.configure(dict(weather='seasonal', climate_seed=weather))
    world.run(ENTRY_DAY)
    traits = Physiology(tissue_fraction=.1, juvenile_appetite=multiplier)
    cells = np.random.default_rng(200 + seed).choice(24 * 24, 16, replace=False)
    animals = [Grazer(str(i), *divmod(int(cell), 24), traits.capacity_mj, traits)
               for i, cell in enumerate(cells[:4])]
    trial = GrazingTrial(world.branch(), animals, seed=100 + seed,
                         movement=Movement('directed'), starvation_days=14,
                         reproduction=True)
    return trial, world.branch()


def replenished(multiplier, days):
    world = Integrated(n=12)
    traits = Physiology(tissue_fraction=.1, juvenile_appetite=multiplier)
    trial = GrazingTrial(world, [Grazer('adult', 5, 5, traits.capacity_mj, traits)],
                         reproduction=True, starvation_days=14)
    for _ in range(60):
        world.plants[0, 0, 5, 5] = 500.
        trial.run(1)
    child = next(animal for animal in trial.animals if animal.juvenile)
    birth = trial.births[0]['day']
    trial.animals = [child]
    growths = []
    matured_day = None
    for _ in range(days):
        world.plants[0, 0, 5, 5] = 500.
        trial.run(1)
        record = trial.history[-1]
        growths.append(record.get('growth_kg', 0.))
        if record.get('matured'):
            matured_day = record['day']
            break
    return dict(
        birth_day=birth,
        matured_day=matured_day or '',
        days_to_mature=(matured_day - birth) if matured_day else '',
        growth_kg=sum(growths),
        max_daily_growth_kg=max(growths) if growths else 0.,
        end_body_kg=trial.animals[0].traits.body_kg if trial.animals else '',
        juvenile=int(bool(trial.animals and trial.animals[0].juvenile)),
    )


def follow(weather, seed, name, multiplier):
    trial, ungrazed = start(weather, seed, multiplier)
    rows = []
    born = False
    lone_day = None
    first_floor = None
    for _ in range(FOLLOW_DAYS):
        animal = next((item for item in trial.animals if item.name == name), None)
        if animal is None:
            trial.run(1)
            ungrazed.run(1)
            if born:
                break
            continue
        born = True
        supply = edible(trial.world)
        ceiling = animal.traits.body_kg * animal.traits.max_fraction * (
            animal.traits.juvenile_appetite if animal.growth_limit else 1.)
        request = animal.request()
        dawn = dict(
            dawn=trial.world.day,
            herd=len(trial.animals),
            ref=animal.traits.body_kg,
            local=float(supply[animal.row, animal.col]),
            grazed=float(supply.sum()),
            ungrazed=float(edible(ungrazed).sum()),
            adult_meals=int(np.count_nonzero(supply >= ADULT_MEAL)),
            adult_nearest=nearest_meal_m(animal, supply),
            own_need=animal.traits.maintenance_mj / animal.traits.yield_mj,
            ceiling=ceiling,
            request=request,
        )
        trial.run(1)
        ungrazed.run(1)
        record = next(item for item in trial.history
                      if item['day'] == trial.world.day and item['name'] == name)
        still = next((item for item in trial.animals if item.name == name), None)
        dawn.update(
            day=record['day'],
            intake=record['intake_kg'],
            growth=record.get('growth_kg', 0.),
            unmet=record['unmet_mj'],
            condition=record['condition'],
            tissue=record['tissue_mj'],
            reserve=record['reserve_mj'],
            alive=still is not None,
        )
        rows.append(dawn)
        if still is None:
            break
        if lone_day is None and len(trial.animals) == 1 and trial.animals[0].name == name:
            lone_day = record['day']
        if (first_floor is None and record['condition'] is not None
                and record['condition'] <= 1e-10 and record['unmet_mj'] > 1e-8):
            first_floor = dawn
    birth = next(item for item in trial.births if item['name'] == name)
    death = next((item['day'] for item in trial.deaths if item['name'] == name), '')
    end = next((item for item in trial.animals if item.name == name), None)
    growth = sum(item['growth'] for item in rows)
    before = sum(item['growth'] for item in rows if lone_day is None or item['day'] <= lone_day)
    after = growth - before
    return dict(
        weather=weather, seed=seed, name=name, multiplier=multiplier,
        birth_day=birth['day'], parent=birth['parent'],
        death_day=death, alive_end=int(end is not None),
        juvenile_end=int(bool(end and end.juvenile)),
        days=len(rows), growth_kg=growth,
        end_ref_kg='' if end is None else end.traits.body_kg,
        growth_days=sum(item['growth'] > 0 for item in rows),
        max_daily_growth_kg=max((item['growth'] for item in rows), default=0.),
        median_growth_when_growing=median([item['growth'] for item in rows if item['growth'] > 0])
        if any(item['growth'] > 0 for item in rows) else '',
        request_at_ceiling_days=sum(abs(item['request'] - item['ceiling']) < 1e-9 for item in rows),
        lone_day=lone_day or '',
        growth_before_lone_kg=before,
        growth_after_lone_kg=after,
        first_floor_day='' if first_floor is None else first_floor['day'],
        floor_local_kg='' if first_floor is None else first_floor['local'],
        floor_adult_nearest_m='' if first_floor is None or first_floor['adult_nearest'] is None
        else first_floor['adult_nearest'],
        adult_meal_days=sum(item['adult_meals'] > 0 for item in rows),
        adult_reach16_days=sum(item['adult_nearest'] is not None and item['adult_nearest'] <= 16.
                               for item in rows),
        no_adult_meal_days=sum(item['adult_meals'] == 0 for item in rows),
        end_tissue_mj='' if end is None else end.tissue_mj,
        end_reserve_mj='' if end is None else end.reserve_mj,
        end_adult_meals=rows[-1]['adult_meals'] if rows else '',
        end_adult_nearest_m='' if not rows or rows[-1]['adult_nearest'] is None
        else rows[-1]['adult_nearest'],
    )


def run():
    rows = []
    for weather, seed, name in CASES:
        row = follow(weather, seed, name, 1.0)
        matched = follow(weather, seed, name, 1.4)
        row['matched_1_4_death_day'] = matched['death_day']
        row['matched_1_4_growth_kg'] = matched['growth_kg']
        rows.append(row)
    return rows


if __name__ == '__main__':
    write('appetite_survivors.csv', run())
    rich = replenished(1.0, 1200)
    print('replenished 1.0', rich)
    print('replenished 1.4', replenished(1.4, 500))

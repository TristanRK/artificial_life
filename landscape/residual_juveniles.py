"""Diagnose why the three 20 g/m² juveniles remain at day 425 and then die."""
import numpy as np

from .annual_grazing import ENTRY_DAY
from .foraging import CELL_M, Movement
from .grazing import Grazer, GrazingTrial, Physiology
from .integrated import Integrated
from .multiyear_trials import FOLLOW_DAYS
from .spatial_check import write

CELL_M2 = CELL_M**2
FLOOR = 20.
DEFAULT = 10.
CASES = ((1, 0, 'birth-1'), (2, 0, 'birth-1'), (2, 1, 'birth-3'))


def edible(world, residual):
    return np.maximum(0., world.plants[0].sum(axis=0) - residual) * CELL_M2 / 1000


def nearest_meal_m(animal, supply):
    need = animal.traits.maintenance_mj / animal.traits.yield_mj
    rows, cols = np.where(supply >= need)
    if len(rows) == 0:
        return None
    return float((CELL_M * np.hypot(rows - animal.row, cols - animal.col)).min())


def start(weather, seed, residual):
    world = Integrated(n=24, strategies=('fast', 'saver'), movement='both')
    world.configure(dict(weather='seasonal', climate_seed=weather))
    world.run(ENTRY_DAY)
    traits = Physiology(tissue_fraction=.1)
    cells = np.random.default_rng(200 + seed).choice(24 * 24, 16, replace=False)
    animals = [Grazer(str(i), *divmod(int(cell), 24), traits.capacity_mj, traits)
               for i, cell in enumerate(cells[:4])]
    trial = GrazingTrial(world.branch(), animals, residual, seed=100 + seed,
                         movement=Movement('directed'), starvation_days=14,
                         reproduction=True)
    return trial, world.branch()


def follow(weather, seed, name, residual):
    trial, ungrazed = start(weather, seed, residual)
    rows = []
    born = False
    lone_day = None
    first_floor = None
    recovered = False
    for _ in range(FOLLOW_DAYS):
        animal = next((item for item in trial.animals if item.name == name), None)
        if animal is None:
            trial.run(1)
            ungrazed.run(1)
            if born:
                break
            continue
        born = True
        supply = edible(trial.world, residual)
        nearest = nearest_meal_m(animal, supply)
        dawn = dict(
            dawn=trial.world.day,
            herd=len(trial.animals),
            ref=animal.traits.body_kg,
            local=float(supply[animal.row, animal.col]),
            grazed=float(supply.sum()),
            ungrazed=float(edible(ungrazed, residual).sum()),
            meals=int(np.count_nonzero(
                supply >= animal.traits.maintenance_mj / animal.traits.yield_mj)),
            nearest=nearest,
            reserve=animal.reserve_mj,
            tissue=animal.tissue_mj,
            condition=(animal.tissue_mj / animal.traits.tissue_capacity_mj
                       if animal.traits.tissue_capacity_mj else None),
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
            end_condition=record['condition'],
            matured=bool(record.get('matured')),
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
        if (first_floor is not None and record['condition'] is not None
                and record['condition'] >= 0.9):
            recovered = True
    birth = next((item for item in trial.births if item['name'] == name), None)
    death = next((item for item in trial.deaths if item['name'] == name), None)
    window = []
    if first_floor is not None:
        window = [item for item in rows if item['day'] >= first_floor['day']][:14]
    day_425 = next((item for item in rows if item['dawn'] == 425), None)
    dry1 = [item for item in rows if 180 <= item['dawn'] < 365]
    wet2 = [item for item in rows if 425 <= item['dawn'] < 545]
    dry2 = [item for item in rows if 545 <= item['dawn'] < 730]
    return dict(
        weather=weather, seed=seed, name=name, residual=residual,
        born=int(birth is not None),
        birth_day='' if birth is None else birth['day'],
        parent='' if birth is None else birth['parent'],
        death_day='' if death is None else death['day'],
        death_cause='' if death is None else death['cause'],
        lifespan_days='' if birth is None or death is None else death['day'] - birth['day'],
        days=len(rows),
        growth_kg=sum(item['growth'] for item in rows),
        peak_ref_kg=max((item['ref'] for item in rows), default=''),
        max_daily_growth_kg=max((item['growth'] for item in rows), default=0.),
        growth_days=sum(item['growth'] > 0 for item in rows),
        matured=int(any(item['matured'] for item in rows)),
        lone_day=lone_day or '',
        herd_425='' if day_425 is None else day_425['herd'],
        ref_425_kg='' if day_425 is None else day_425['ref'],
        tissue_425_mj='' if day_425 is None else day_425['tissue'],
        nearest_425_m='' if day_425 is None or day_425['nearest'] is None else day_425['nearest'],
        dry1_unmet_days=sum(item['unmet'] > 1e-8 for item in dry1),
        dry1_min_condition='' if not dry1 else min(item['condition'] or 0. for item in dry1),
        wet2_growth_kg=sum(item['growth'] for item in wet2),
        dry2_growth_kg=sum(item['growth'] for item in dry2),
        first_floor_day='' if first_floor is None else first_floor['day'],
        floor_local_kg='' if first_floor is None else first_floor['local'],
        floor_grazed_kg='' if first_floor is None else first_floor['grazed'],
        floor_ungrazed_kg='' if first_floor is None else first_floor['ungrazed'],
        floor_meals='' if first_floor is None else first_floor['meals'],
        floor_nearest_m='' if first_floor is None or first_floor['nearest'] is None
        else first_floor['nearest'],
        floor_herd='' if first_floor is None else first_floor['herd'],
        floor_ref_kg='' if first_floor is None else first_floor['ref'],
        window_min_nearest_m='' if not window or any(item['nearest'] is None for item in window)
        else min(item['nearest'] for item in window),
        window_meals_within_16m=sum(
            item['nearest'] is not None and item['nearest'] <= 16. for item in window),
        recovered_90=int(recovered),
        end_tissue_mj='' if death is None else death['tissue_mj'],
        end_reserve_mj='' if death is None else death['reserve_mj'],
    )


def run():
    rows = []
    for weather, seed, name in CASES:
        row = follow(weather, seed, name, FLOOR)
        matched = follow(weather, seed, name, DEFAULT)
        row['matched_10_born'] = matched['born']
        row['matched_10_death_day'] = matched['death_day']
        row['matched_10_first_floor_day'] = matched['first_floor_day']
        row['matched_10_growth_kg'] = matched['growth_kg']
        rows.append(row)
    return rows


if __name__ == '__main__':
    write('residual_juveniles.csv', run())

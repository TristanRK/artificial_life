"""Diagnose why the two doubled-growth adults starve before a second-generation birth."""
import numpy as np

from .annual_grazing import ENTRY_DAY
from .foraging import CELL_M, Movement
from .grazing import Grazer, GrazingTrial, Physiology
from .integrated import Integrated
from .multiyear_trials import FOLLOW_DAYS, census
from .spatial_check import write

CELL_M2 = CELL_M**2
SCALE = 2.
DEFAULT = 1.
FOUNDERS = ('0', '1', '2', '3')
CASES = ((2, 1, 'birth-3'), (5, 0, 'birth-7'))


def edible(world, residual=10.):
    return np.maximum(0., world.plants[0].sum(axis=0) - residual) * CELL_M2 / 1000


def nearest_meal_m(animal, supply):
    need = animal.traits.maintenance_mj / animal.traits.yield_mj
    rows, cols = np.where(supply >= need)
    if len(rows) == 0:
        return None
    return float((CELL_M * np.hypot(rows - animal.row, cols - animal.col)).min())


def start(weather, seed, scale):
    world = Integrated(n=24, strategies=('fast', 'saver'), movement='both')
    world.configure(dict(weather='seasonal', climate_seed=weather))
    world.shoot_growth = scale
    world.run(ENTRY_DAY)
    traits = Physiology(tissue_fraction=.1)
    cells = np.random.default_rng(200 + seed).choice(24 * 24, 16, replace=False)
    animals = [Grazer(str(i), *divmod(int(cell), 24), traits.capacity_mj, traits)
               for i, cell in enumerate(cells[:4])]
    trial = GrazingTrial(world.branch(), animals, seed=100 + seed,
                         movement=Movement('directed'), starvation_days=14,
                         reproduction=True)
    return trial, world.branch()


def healthy(animal, record):
    traits = animal.traits
    return (traits.tissue_capacity_mj > 0
            and animal.tissue_mj >= .9 * traits.tissue_capacity_mj
            and record['unmet_mj'] <= 1e-8
            and animal.reserve_mj >= .75 * traits.capacity_mj)


def follow(weather, seed, name, scale):
    trial, ungrazed = start(weather, seed, scale)
    rows = []
    born = False
    lone_day = None
    matured = None
    mat_row = None
    streak = 0
    max_streak = 0
    healthy_days = 0
    tissue_low = 0
    reserve_low = 0
    unmet_days = 0
    last_healthy = None
    break_row = None
    first_floor = None
    recovered = False
    breeding_recovered = False
    adult_days = 0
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
        nearest = nearest_meal_m(animal, supply)
        dawn = dict(
            dawn=trial.world.day,
            herd=len(trial.animals),
            ref=animal.traits.body_kg,
            local=float(supply[animal.row, animal.col]),
            grazed=float(supply.sum()),
            ungrazed=float(edible(ungrazed).sum()),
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
            unmet=record['unmet_mj'],
            end_condition=record['condition'],
            matured=bool(record.get('matured')),
            alive=still is not None,
            end_reserve=None if still is None else still.reserve_mj,
            end_tissue=None if still is None else still.tissue_mj,
        )
        rows.append(dawn)
        if record.get('matured'):
            matured = record['day']
            mat_row = dawn
        if still is None:
            break
        if lone_day is None and len(trial.animals) == 1 and trial.animals[0].name == name:
            lone_day = record['day']
        if matured and record['day'] > matured:
            adult_days += 1
            good = healthy(still, record)
            streak = streak + 1 if good else 0
            max_streak = max(max_streak, streak)
            healthy_days += int(good)
            tissue_low += int(still.tissue_mj < .9 * still.traits.tissue_capacity_mj)
            reserve_low += int(still.reserve_mj < .75 * still.traits.capacity_mj)
            unmet_days += int(record['unmet_mj'] > 1e-8)
            if good:
                last_healthy = dawn
            elif break_row is None and last_healthy is not None:
                break_row = dawn
            elif break_row is not None and good:
                breeding_recovered = True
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
    full = census(trial, FOUNDERS)
    return dict(
        weather=weather, seed=seed, name=name, shoot_growth=scale,
        born=int(birth is not None),
        birth_day='' if birth is None else birth['day'],
        parent='' if birth is None else birth['parent'],
        death_day='' if death is None else death['day'],
        death_cause='' if death is None else death['cause'],
        matured=int(matured is not None),
        maturation_day='' if matured is None else matured,
        maturation_condition='' if mat_row is None else mat_row['end_condition'],
        lone_day=lone_day or '',
        herd_at_maturation='' if mat_row is None else mat_row['herd'],
        days_after_maturation='' if matured is None or death is None else death['day'] - matured,
        adult_days=adult_days,
        max_breeding_streak=max_streak,
        healthy_adult_days=healthy_days,
        last_healthy_day='' if last_healthy is None else last_healthy['day'],
        last_healthy_reserve_mj='' if last_healthy is None else last_healthy['end_reserve'],
        streak_break_day='' if break_row is None else break_row['day'],
        break_condition='' if break_row is None else break_row['end_condition'],
        break_reserve_mj='' if break_row is None else break_row['end_reserve'],
        break_tissue_mj='' if break_row is None else break_row['end_tissue'],
        break_unmet_mj='' if break_row is None else break_row['unmet'],
        break_local_kg='' if break_row is None else break_row['local'],
        break_meals='' if break_row is None else break_row['meals'],
        break_nearest_m='' if break_row is None or break_row['nearest'] is None
        else break_row['nearest'],
        tissue_low_days=tissue_low,
        reserve_low_days=reserve_low,
        unmet_adult_days=unmet_days,
        breeding_recovered=int(breeding_recovered),
        first_floor_day='' if first_floor is None else first_floor['day'],
        floor_local_kg='' if first_floor is None else first_floor['local'],
        floor_grazed_kg='' if first_floor is None else first_floor['grazed'],
        floor_ungrazed_kg='' if first_floor is None else first_floor['ungrazed'],
        floor_meals='' if first_floor is None else first_floor['meals'],
        floor_nearest_m='' if first_floor is None or first_floor['nearest'] is None
        else first_floor['nearest'],
        window_min_nearest_m='' if not window or any(item['nearest'] is None for item in window)
        else min(item['nearest'] for item in window),
        window_meals_within_16m=sum(
            item['nearest'] is not None and item['nearest'] <= 16. for item in window),
        recovered_90=int(recovered),
        end_tissue_mj='' if death is None else death['tissue_mj'],
        end_reserve_mj='' if death is None else death['reserve_mj'],
        second_generation_births=full['second_generation_births'],
        extinction_day=full['extinction_day'],
    )


def run():
    rows = []
    for weather, seed, name in CASES:
        row = follow(weather, seed, name, SCALE)
        matched = follow(weather, seed, name, DEFAULT)
        row['matched_default_born'] = matched['born']
        row['matched_default_matured'] = matched['matured']
        row['matched_default_extinction_day'] = matched['extinction_day']
        rows.append(row)
    return rows


if __name__ == '__main__':
    write('doubled_growth_adults.csv', run())

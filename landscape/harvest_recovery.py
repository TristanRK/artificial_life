"""Match Hatfield harvests, then repeat the two-year grazer lifecycle."""
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from statistics import mean, median

import numpy as np

from .annual_grazing import ENTRY_DAY
from .density import TRAITS
from .foraging import Movement
from .grazing import Grazer, GrazingTrial, Physiology
from .hatfield import RAIN, REDUCTIONS, YIELDS, simulate
from .hydrology import Catchment
from .integrated import Integrated
from .juvenile_diagnosis import edible, nearest_meal_m
from .multiyear_trials import FOLLOW_DAYS, YEAR_DAYS, census
from .plants import Rules, Strategy
from .spatial_check import write

FIELD_MEAN = 94.83125
GROWTH_SCALES = (1., 1.25, 1.5, 1.75, 2., 2.25)
RESTARTS = (.12, .24, .48)
DRY_WINDOWS = ((180, 365), (545, 730))
CENSUS_DAYS = (180, 240, 300, 365, 545, 605, 665, 730)
DEFAULT_RESTART = .12
DEFAULT_EFFICIENCY = 2.5


def native_jobs():
    return list(product(RAIN, range(3), (3, 6), (0, 1), (.1, .3), ('native',), (70, 90), REDUCTIONS))


def simulate_native(task):
    job, growth_scale, restart = task
    rules = Rules(efficiency=DEFAULT_EFFICIENCY * growth_scale)
    if restart == DEFAULT_RESTART:
        return simulate(job, plant_rules=rules)
    original = Catchment.step

    def step(self, *args, **kwargs):
        if kwargs.get('strategy') is None:
            mask = np.ones(self.plants[0].shape, dtype=bool)
            kwargs['strategy'] = Strategy(mask, restart=restart)
        return original(self, *args, **kwargs)

    Catchment.step = step
    try:
        return simulate(job, plant_rules=rules)
    finally:
        Catchment.step = original


def hatfield_rows(growth_scale, restart, pool):
    rows = [row for batch in pool.map(simulate_native,
                                      ((job, growth_scale, restart) for job in native_jobs()))
            for row in batch]
    comparison = []
    groups = defaultdict(dict)
    for row in rows:
        key = (int(row['year']), row['season'], row['rule'], row['seed'],
               row['events'], row['soil'], row['retain'])
        groups[key][int(row['cut']), int(row['rest'])] = float(row['harvest'])
    for (year, season), field in YIELDS.items():
        cases = [group for key, group in groups.items() if key[:3] == (year, season, 'native')]
        def harvest(case, level):
            return mean(case[level, days] for days in (70, 90))
        for cut, kg in zip(REDUCTIONS, field):
            values = [harvest(case, cut) for case in cases]
            comparison.append(dict(
                growth_scale=growth_scale, restart=restart, year=year, season=season,
                cut=cut, field=kg / 10, simulated=median(values),
                low=min(values), high=max(values),
            ))
    return comparison


def harvest_summary(rows):
    simulated = [row['simulated'] for row in rows]
    field = [row['field'] for row in rows]
    return dict(
        mean_simulated=mean(simulated),
        mean_field=mean(field),
        mae=mean(abs(sim - obs) for sim, obs in zip(simulated, field)),
        signed=mean(sim - obs for sim, obs in zip(simulated, field)),
        under=sum(sim < obs for sim, obs in zip(simulated, field)),
        over=sum(sim > obs for sim, obs in zip(simulated, field)),
    )


def choose_growth_scale(summaries):
    return min(summaries, key=lambda row: abs(row['mean_simulated'] - FIELD_MEAN))['growth_scale']


def dry_day(day):
    return any(start <= day < end for start, end in DRY_WINDOWS)


def meal_supply(world):
    return edible(world)


def start_trial(n, weather, seed, growth_scale, reproduction):
    world = Integrated(n=n, strategies=('fast', 'saver'), movement='both')
    world.configure(dict(weather='seasonal', climate_seed=weather))
    world.shoot_growth = growth_scale
    world.run(ENTRY_DAY)
    traits = Physiology(tissue_fraction=.1)
    cells = np.random.default_rng(200 + seed).choice(n * n, 12 if n == 12 else 16, replace=False)
    founders = [str(i) for i in range(4)]
    animals = [Grazer(name, *divmod(int(cell), n), traits.capacity_mj, traits)
               for name, cell in zip(founders, cells[:4])]
    trial = GrazingTrial(world.branch(), animals, seed=100 + seed,
                         movement=Movement('directed'),
                         starvation_days=14, reproduction=reproduction)
    return trial, world.branch(), founders


def run_lifecycle(task):
    n, weather, growth_scale = task
    rows = []
    meals = []
    for seed, reproduction in product(range(2), (False, True)):
        trial, ungrazed, founders = start_trial(n, weather, seed, growth_scale, reproduction)
        dry_distances = []
        dry_within = 0
        dry_dawns = 0
        dry_missing = 0
        floor = {}
        forage = []
        year = None
        while trial.world.day < ENTRY_DAY + FOLLOW_DAYS:
            day = trial.world.day
            if day in CENSUS_DAYS:
                supply = meal_supply(trial.world)
                ungrazed_supply = meal_supply(ungrazed)
                forage.append(dict(
                    n=n, weather=weather, seed=seed, reproduction=reproduction,
                    shoot_growth=growth_scale, day=day,
                    grazed_meal_cells=int(np.count_nonzero(
                        supply >= Physiology(tissue_fraction=.1).maintenance_mj
                        / Physiology(tissue_fraction=.1).yield_mj)),
                    ungrazed_meal_cells=int(np.count_nonzero(
                        ungrazed_supply >= Physiology(tissue_fraction=.1).maintenance_mj
                        / Physiology(tissue_fraction=.1).yield_mj)),
                    grazed_edible_kg=float(supply.sum()),
                    ungrazed_edible_kg=float(ungrazed_supply.sum()),
                    herd=len(trial.animals),
                ))
            if dry_day(day) and trial.animals:
                supply = meal_supply(trial.world)
                for animal in trial.animals:
                    nearest = nearest_meal_m(animal, supply)
                    dry_dawns += 1
                    if nearest is None:
                        dry_missing += 1
                    else:
                        dry_distances.append(nearest)
                        dry_within += int(nearest <= trial.movement.travel_m)
            dawn = {animal.name: animal for animal in trial.animals}
            supply = meal_supply(trial.world)
            trial.run(1)
            ungrazed.run(1)
            if trial.world.day == ENTRY_DAY + YEAR_DAYS:
                year = census(trial, founders)
            today = {record['name']: record for record in trial.history
                     if record['day'] == trial.world.day}
            for name, record in today.items():
                animal = dawn.get(name)
                if animal is None or name in floor:
                    continue
                if record['condition'] <= 1e-10 and record['unmet_mj'] > 1e-8:
                    nearest = nearest_meal_m(animal, supply)
                    floor[name] = nearest
        full = census(trial, founders)
        floor_distances = [distance for distance in floor.values() if distance is not None]
        rows.append(dict(
            n=n, weather=weather, seed=seed, reproduction=reproduction,
            shoot_growth=growth_scale,
            fast_efficiency=TRAITS['fast'][3] * growth_scale,
            saver_efficiency=TRAITS['saver'][3] * growth_scale,
            restart=DEFAULT_RESTART,
            births_365=year['births'], deaths_365=year['deaths'],
            matured_365=year['matured'], survivors_365=year['survivors'],
            births=full['births'], deaths=full['deaths'], matured=full['matured'],
            peak=full['peak'], survivors=full['survivors'], juveniles=full['juveniles'],
            second_generation_births=full['second_generation_births'],
            extinction_day=full['extinction_day'],
            first_maturation_day=full['first_maturation_day'],
            dry_animal_dawns=dry_dawns,
            dry_dawns_meal_within_16m=dry_within,
            dry_dawns_without_meal=dry_missing,
            dry_median_meal_m=median(dry_distances) if dry_distances else '',
            floor_animals=len(floor),
            floor_median_meal_m=median(floor_distances) if floor_distances else '',
            floor_meal_within_16m=sum(distance is not None and distance <= 16.
                                      for distance in floor.values()),
        ))
        meals.extend(forage)
    return rows, meals


def hatfield_scan(pool):
    comparison = []
    summaries = []
    for scale in GROWTH_SCALES:
        rows = hatfield_rows(scale, DEFAULT_RESTART, pool)
        comparison.extend(rows)
        summary = harvest_summary(rows)
        summaries.append(dict(growth_scale=scale, restart=DEFAULT_RESTART,
                              efficiency=DEFAULT_EFFICIENCY * scale, **summary))
    chosen = choose_growth_scale(summaries)
    for restart in RESTARTS[1:]:
        rows = hatfield_rows(1., restart, pool)
        comparison.extend(rows)
        summary = harvest_summary(rows)
        summaries.append(dict(growth_scale=1., restart=restart,
                              efficiency=DEFAULT_EFFICIENCY, **summary))
    return comparison, summaries, chosen


if __name__ == '__main__':
    with ProcessPoolExecutor(4) as pool:
        comparison, summaries, chosen = hatfield_scan(pool)
        write('harvest_recovery_hatfield.csv', comparison)
        write('harvest_recovery_scan.csv', summaries)
        lifecycle = []
        forage = []
        for scale in (1., chosen):
            for rows, meals in pool.map(run_lifecycle,
                                        product((12, 24), range(6), (scale,))):
                lifecycle.extend(rows)
                forage.extend(meals)
        write('harvest_recovery.csv', lifecycle)
        write('harvest_recovery_forage.csv', forage)
        print('chosen_growth_scale', chosen)

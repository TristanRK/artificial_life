"""Two-year persistence check for the experimental grazer lifecycle."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product

from .annual_grazing import DAYS
from .scenario import build, scenario
from .spatial_check import write

YEAR_DAYS = DAYS
FOLLOW_DAYS = 2 * DAYS


def census(trial, founders):
    matured = [record for record in trial.history if record.get('matured')]
    return dict(
        births=len(trial.births),
        deaths=len(trial.deaths),
        matured=len(matured),
        peak=max([len(founders)] + [size for _, size in trial.population]),
        survivors=len(trial.animals),
        juveniles=sum(animal.juvenile for animal in trial.animals),
        second_generation_births=sum(birth['parent'] not in founders for birth in trial.births),
        extinction_day=next((day for day, size in trial.population if size == 0), ''),
        first_maturation_day=matured[0]['day'] if matured else '',
    )


def run(task):
    n, weather = task
    rows = []
    for seed, reproduction in product(range(2), (False, True)):
        spec = scenario(n, weather, seed, reproduction)
        trial, _, _ = build(spec)
        founders = [str(i) for i in range(spec.founders)]
        trial.run(YEAR_DAYS)
        year = census(trial, founders)
        trial.run(FOLLOW_DAYS - YEAR_DAYS)
        full = census(trial, founders)
        rows.append(dict(
            n=n, weather=weather, seed=seed, reproduction=reproduction,
            births_365=year['births'], deaths_365=year['deaths'],
            matured_365=year['matured'], survivors_365=year['survivors'],
            births=full['births'], deaths=full['deaths'], matured=full['matured'],
            peak=full['peak'], survivors=full['survivors'], juveniles=full['juveniles'],
            second_generation_births=full['second_generation_births'],
            extinction_day=full['extinction_day'],
            first_maturation_day=full['first_maturation_day'],
        ))
    return rows


if __name__ == '__main__':
    with ProcessPoolExecutor(3) as pool:
        write('multiyear_trials.csv',
              [row for rows in pool.map(run, product((12, 24), range(6))) for row in rows])

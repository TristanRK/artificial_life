"""Partial second-year rain intake of the two 64 m founders that still hold tissue."""
from concurrent.futures import ProcessPoolExecutor

from .dry_season_budget import MEAL_KG
from .lone_travel import start
from .rain_meal_recovery import RAIN_START, local_meals
from .spatial_check import write

FOUNDERS = ((0, 0), (0, 1))
RANGE_M = 64.


def run_founder(seed_pair):
    weather, seed = seed_pair
    trial, ungrazed = start(24, weather, seed, RANGE_M)
    while trial.world.day < RAIN_START:
        trial.run(1)
        ungrazed.run(1)
    days = []
    opening_condition = trial.animals[0].tissue_mj / trial.animals[0].traits.tissue_capacity_mj
    opening_tissue = trial.animals[0].tissue_mj
    while trial.animals:
        animal = trial.animals[0]
        meals, richest = local_meals(trial.world, animal, RANGE_M)
        dawn = dict(
            weather=weather, seed=seed, day=trial.world.day,
            row=animal.row, col=animal.col,
            tissue_mj=animal.tissue_mj, reserve_mj=animal.reserve_mj,
            condition=animal.tissue_mj / animal.traits.tissue_capacity_mj,
            richest_in_range_kg=richest, meals_in_range=meals,
        )
        trial.run(1)
        ungrazed.run(1)
        record = next(item for item in trial.history if item['day'] == trial.world.day)
        days.append(dict(
            **dawn,
            end_row=record['row'], end_col=record['col'],
            distance_m=record['distance_m'], travel_mj=record['travel_mj'],
            accessible_kg=record['accessible_kg'], request_kg=record['request_kg'],
            intake_kg=record['intake_kg'], assimilated_mj=record['assimilated_mj'],
            spent_mj=record['spent_mj'], unmet_mj=record['unmet_mj'],
            mobilised_mj=record['mobilised_mj'],
            end_tissue_mj=record['tissue_mj'], end_condition=record['condition'],
            maintenance_mj=animal.traits.maintenance_mj,
            meal_kg=MEAL_KG,
        ))
    mobile = [row for row in days if row['distance_m'] > 0]
    trapped = [row for row in days if row['distance_m'] == 0]
    summary = dict(
        weather=weather, seed=seed, range_m=RANGE_M,
        condition_365=opening_condition, tissue_mj_365=opening_tissue,
        days_alive=len(days),
        mobile_days=len(mobile), trapped_days=len(trapped),
        first_floor_day=next(row['day'] for row in days if row['end_condition'] <= 1e-10),
        first_trapped_day=trapped[0]['day'] if trapped else '',
        max_intake_kg=max(row['intake_kg'] for row in days),
        max_richest_kg=max(row['richest_in_range_kg'] for row in days),
        mobile_intake_kg=sum(row['intake_kg'] for row in mobile),
        trapped_intake_kg=sum(row['intake_kg'] for row in trapped),
        days_intake_below_meal=sum(row['intake_kg'] < MEAL_KG for row in days),
        days_richest_below_meal=sum(row['richest_in_range_kg'] < MEAL_KG for row in days),
        extinction_day=next(day for day, size in trial.population if size == 0),
    )
    return summary, days


if __name__ == '__main__':
    with ProcessPoolExecutor(2) as pool:
        results = list(pool.map(run_founder, FOUNDERS))
    write('partial_rain_intake.csv', [summary for summary, _ in results])
    write('partial_rain_days.csv', [row for _, days in results for row in days])

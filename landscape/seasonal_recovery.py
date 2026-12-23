"""Matched seasonal refeeding trials after a common restriction history."""
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from itertools import product
from statistics import mean

import numpy as np

from .condition_trials import restriction
from .foraging import Movement
from .grazing import Grazer, GrazingTrial, Physiology
from .integrated import Integrated
from .spatial_check import write

DAYS = 160


def longest_streak(flags):
    longest = current = 0
    for flag in flags:
        current = current+1 if flag else 0
        longest = max(longest,current)
    return longest


def entry_metrics(history):
    depleted = [r['condition'] <= 1e-10 for r in history]
    unmet = [r['unmet_mj'] > 1e-8 for r in history]
    return dict(tissue_floor_days=sum(depleted),longest_floor_days=longest_streak(depleted),
                unmet_days=sum(unmet),longest_unmet_days=longest_streak(unmet),
                cumulative_unmet_mj=sum(r['unmet_mj'] for r in history),
                days_above_90pct_tissue=sum(r['condition']>=.9 for r in history))


def scenario(weather, entry_day=120, *, individual=False, n=12, counts=(1,4,12), boosts=(0,10,20)):
    traits = Physiology(tissue_fraction=.1)
    restricted = list(restriction(.1,.5,recovery=0))[-1]
    loss = traits.tissue_capacity_mj-restricted['tissue_mj']
    world = Integrated(n=n,strategies=('fast','saver'),movement='both')
    world.configure(dict(weather='seasonal',climate_seed=weather))
    world.run(entry_day)
    rows = []
    for seed,count,boost in product(range(2),counts,boosts):
        cells = np.random.default_rng(200+seed).choice(n*n,max(12,max(counts)),replace=False)
        refeeding = replace(traits,max_fraction=traits.max_fraction*(1+boost/100))
        animals = [Grazer(str(i),*divmod(int(cell),n),reserve_mj=restricted['reserve_mj'],
                          traits=refeeding,tissue_loss_mj=loss)
                   for i,cell in enumerate(cells[:count])]
        trial = GrazingTrial(world.branch(),animals,movement=Movement('directed'),seed=100+seed)
        trial.run(DAYS)
        first = {}
        for record in trial.history:
            if (record['condition'] >= 1-1e-10
                    and record['reserve_mj'] >= traits.capacity_mj-1e-8):
                first.setdefault(record['name'],record['day']-entry_day)
        if individual:
            for animal in trial.animals:
                history = [r for r in trial.history if r['name']==animal.name]
                rows.append(dict(entry_day=entry_day,weather=weather,seed=seed,count=count,
                                 boost_pct=boost,animal=animal.name,
                                 first_full_day=first.get(animal.name),
                                 end_condition=history[-1]['condition'],**entry_metrics(history)))
            continue
        recovered = sum(a.tissue_loss_mj < 1e-8
                        and a.reserve_mj >= traits.capacity_mj-1e-8 for a in trial.animals)
        rows.append(dict(weather=weather,seed=seed,count=count,boost_pct=boost,
                         intake_kg=mean(r['intake_kg'] for r in trial.history),
                         unmet_mj=mean(r['unmet_mj'] for r in trial.history),
                         final_mass_kg=mean(a.mass_kg for a in trial.animals),
                         mass_change_kg=loss/traits.tissue_mj_per_kg+
                         mean(a.mass_kg-traits.body_kg for a in trial.animals),
                         reached_full=len(first),full_at_end=recovered,
                         first_full_day=min(first.values(),default=None)))
    return rows


if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:
        write('seasonal_recovery.csv',[row for rows in pool.map(scenario,range(6)) for row in rows])

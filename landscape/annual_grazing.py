"""Follow initially well-conditioned grazers through a full seasonal cycle."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product

import numpy as np

from .foraging import Movement
from .grazing import Grazer, GrazingTrial, Physiology
from .integrated import Integrated
from .seasonal_recovery import entry_metrics
from .spatial_check import write

ENTRY_DAY = 60
DAYS = 365


def summarize(history):
    first_unmet = next((r['day']-1 for r in history if r['unmet_mj'] > 1e-8),None)
    first_floor = next((r['day']-1 for r in history if r['condition'] <= 1e-10),None)
    recovery = next((r['day']-1 for r in history
                     if first_floor is not None and r['day']-1 > first_floor
                     and r['condition'] >= .9),None)
    return dict(first_unmet_day=first_unmet,first_floor_day=first_floor,
                regained_90pct_day=recovery,end_condition=history[-1]['condition'],
                **entry_metrics(history))


def run(task, *, buffer_mj=0., travel_metrics=False):
    n,weather = task
    counts = (1,4) if n==12 else (1,4,16)
    world = Integrated(n=n,strategies=('fast','saver'),movement='both')
    world.configure(dict(weather='seasonal',climate_seed=weather))
    world.run(ENTRY_DAY)
    rows = []
    for seed,count,boost in product(range(2),counts,(0,20)):
        cells = np.random.default_rng(200+seed).choice(n*n,max(12,max(counts)),replace=False)
        traits = Physiology(tissue_fraction=.1,max_fraction=Physiology().max_fraction*(1+boost/100))
        animals = [Grazer(str(i),*divmod(int(cell),n),reserve_mj=traits.capacity_mj,
                          traits=traits) for i,cell in enumerate(cells[:count])]
        trial = GrazingTrial(world.branch(),animals,movement=Movement('directed',travel_buffer_mj=buffer_mj),seed=100+seed)
        trial.run(DAYS)
        histories = {animal.name:[] for animal in animals}
        for record in trial.history:
            histories[record['name']].append(record)
        for name,history in histories.items():
            extra = {}
            if travel_metrics:
                rains = [r for r in history if r['day']-1>=365]
                extra = dict(buffer_mj=buffer_mj,
                             rain_distance_m=sum(r['distance_m'] for r in rains),
                             rain_full_meals=sum(r['assimilated_mj']>=traits.maintenance_mj for r in rains),
                             rain_unmet_mj=sum(r['unmet_mj'] for r in rains))
            rows.append(dict(n=n,weather=weather,seed=seed,count=count,boost_pct=boost,
                             animal=name,**summarize(history),**extra))
    return rows


if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:
        tasks = product((12,24),range(6))
        write('annual_grazing.csv',[row for rows in pool.map(run,tasks) for row in rows])

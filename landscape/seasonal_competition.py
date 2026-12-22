"""Single and mixed seasonal catchments with reciprocal changes to root access."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product
import numpy as np
from .integrated import Integrated
from .spatial_check import write

COMMUNITIES = {'fast': ('fast',), 'saver': ('saver',), 'mixed': ('fast','saver'),
               'fast_deep_uptake': ('fast_deep_uptake',),
               'fast_deep_signal': ('fast_deep_signal',),
               'fast_deep': ('fast_deep',), 'saver_shallow': ('saver_shallow',),
               'both_shallow': ('fast','saver_shallow'), 'both_deep': ('fast_deep','saver')}


def season(w, community, seed, branch, length):
    start = w.plants.sum(axis=0).mean(axis=(1,2))
    w.run(length)
    history = w.history[-length:]
    for i, name in enumerate(w.strategies):
        def series(key):
            if w.strategies == ('fast',):
                key = {'deep':'deep_uptake','shallow':'shallow_uptake'}.get(key,key)
            else:
                key = name+'_'+key
            return np.array([d[key] for d in history])
        shoots = w.plants[0,i]
        mass = w.plants[:,i].sum(axis=0).mean()
        error = mass-start[i]-series('growth').sum()+series('respiration').sum()
        if not abs(error)<1e-7 or not abs(w.residual())<1e-7:
            raise ArithmeticError('Seasonal budget failed')
        low, high = np.quantile(w.z,[1/3,2/3])
        yield dict(seed=seed, community=community, branch=branch, year=(w.day-1)//365+1,
                   season='wet' if length==180 else 'dry', strategy=name,
                   rain=sum(d['rain'] for d in history), peak=series('shoots').max(),
                   mean_shoots=series('shoots').mean(), shoots=shoots.mean(),
                   reserves=w.plants[1,i].mean(), dormant=w.plants[2,i].mean(),
                   shallow=series('shallow').sum(), deep=series('deep').sum(),
                   regrowth=series('regrowth').sum(), growth=series('growth').sum(),
                   low=shoots[w.z<=low].mean(), high=shoots[w.z>=high].mean(),
                   sand=shoots[w.soil==0].mean(), silt=shoots[w.soil==1].mean(),
                   clay=shoots[w.soil==2].mean(), mass_error=error, water_error=w.residual())


def trial(job):
    community,seed = job
    w = Integrated(n=12,seed=0,strategies=COMMUNITIES[community])
    w.configure(dict(weather='seasonal',climate_seed=seed))
    rows = []
    for length in (180,185):
        rows.extend(season(w,community,seed,'shared',length))
    for branch in ('control','exclusion'):
        b = w.branch()
        if branch=='exclusion':
            b.dry_until = b.day+730
        for _ in range(5):
            for length in (180,185):
                rows.extend(season(b,community,seed,branch,length))
    return rows


if __name__ == '__main__':
    with ProcessPoolExecutor(4) as pool:
        trials = pool.map(trial,product(COMMUNITIES,range(6)))
        write('seasonal_competition.csv',[row for rows in trials for row in rows])

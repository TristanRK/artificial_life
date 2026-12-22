"""Paired two-season rain exclusion. Run python3 -m landscape.integrated_trials."""
from concurrent.futures import ProcessPoolExecutor
from .integrated import Integrated
from .weather import forcing
from .spatial_check import write


def year(world, seed, treatment):
    initial = world.plants.sum(axis=(0,1)).mean()
    world.run(365)
    days = world.history[-365:]
    totals = {name:sum(d[name] for d in days) for name in
              ('rain','withheld','evaporation','uptake','growth','respiration','mortality','regrowth')}
    mass_error = world.plants.sum(axis=(0,1)).mean()-initial-totals['growth']+totals['respiration']
    if not abs(mass_error)<1e-7 or not abs(world.residual())<1e-7:
        raise ArithmeticError('Seasonal balance failed')
    return dict(seed=seed, treatment=treatment, year=world.day//365,
                peak=max(d['shoots'] for d in days), wet_end=days[179]['shoots'],
                **{k:days[-1][k] for k in ('shoots','reserves','dormant','litter')},
                **totals, annual_mass_error=mass_error, cumulative_water_error=world.residual(),
                max_daily_water_error=max(abs(d['residual']) for d in days),
                max_local_mass_error=max(d['mass_error'] for d in days))


def trial(seed):
    base = Integrated(n=12, seed=0)
    base.configure(dict(weather='seasonal',climate_seed=seed))
    rows = [year(base,seed,'shared')]
    for label in ('control','exclusion'):
        branch = base.branch()
        if label=='exclusion':
            branch.dry_until = branch.day+730
        rows.extend(year(branch,seed,label) for _ in range(5))
    return rows


def diagnostic(seed):
    """Replay observed model weather with alternate rain timing only in year two."""
    w = Integrated(n=12,seed=0)
    w.configure(dict(weather='seasonal',climate_seed=seed))
    w.run(365)
    schedule = [forcing(w,d) for d in range(365,730)]
    rows = []
    for label in ('seasonal','even_wet','abundant'):
        b = w.branch()
        if label != 'seasonal':
            # One-year CSV forcing uses the original temperature and daily demand.
            b.imported = [[(500/180 if i<180 else 0.) if label=='even_wet' else 8.,
                           demand,temp] for i,(_,demand,temp,_) in enumerate(schedule)]
            b.configure(dict(weather='csv'))
        rows.append(year(b,seed,label))
    return rows


if __name__ == '__main__':
    with ProcessPoolExecutor(3) as pool:
        for fn, name in ((trial,'integrated_trials.csv'),(diagnostic,'integrated_diagnostic.csv')):
            write(name, [r for rows in pool.map(fn,range(6)) for r in rows])

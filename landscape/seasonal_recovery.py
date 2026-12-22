"""Separate post-drought uptake and dormancy cues from prior establishment."""
from .integrated import Integrated
from .seasonal_competition import season
from .spatial_check import write


def compare(seed):
    base = Integrated(n=12, seed=0)
    base.configure(dict(weather='seasonal', climate_seed=seed))
    base.run(365)
    after = base.branch()
    after.dry_until = after.day+730
    after.run(730)
    for label, initial in [('control',base), ('exclusion',after)]:
        for name in ('fast','fast_deep_uptake','fast_deep_signal','fast_deep'):
            w = initial.branch()
            # Diagnostic intervention on a single group. Keep every pool intact.
            w.strategies = (name,)
            yield from season(w,name,seed,label,180)


if __name__ == '__main__':
    write('seasonal_recovery.csv',[row for seed in range(6) for row in compare(seed)])

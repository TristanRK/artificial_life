"""Sensitivity of wet neutrality, drought and reciprocal introductions."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from . import rarity, scaling_controls, subdivision
from .spatial_check import write

SIZES = (.005, .01, .02)


def experiment(job):
    kind, size, maintain, threshold, arrival = job
    traits = dict(unit=size, activation=size, maintain_developing=maintain)
    if kind == 'neutral':
        rows = subdivision.run('reference', support_density=threshold, **traits)
    elif kind == 'recovery':
        rows = scaling_controls.recovery(threshold, **traits)
    else:
        rows = rarity.run((kind, arrival), support_density=threshold, **traits)
    for row in rows:
        row.update(unit=size, maintain_developing=int(maintain), support=threshold)
    return rows


if __name__ == '__main__':
    with ProcessPoolExecutor(4) as pool:
        jobs = [('mosaic', size, True, t, i)
                for size, t, i in product(SIZES, (75,150,300), range(2))]
        jobs.extend(('uniform', size, True, 150, i) for size, i in product(SIZES, range(2)))
        write('bud_competition.csv', [r for trial in pool.map(experiment, jobs) for r in trial])
        for kind in ('neutral','recovery'):
            jobs = product([kind], SIZES, (False,True), [150], [None])
            write('bud_'+kind+'.csv', [r for trial in pool.map(experiment, jobs) for r in trial])

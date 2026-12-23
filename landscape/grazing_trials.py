"""Compare matched ungrazed, single-animal and crowded feeding cells."""
from itertools import product
from .grazing import Grazer, GrazingTrial
from .integrated import Integrated
from .spatial_check import write


def scenario(seed):
    base = Integrated(n=12,strategies=('fast','saver'),movement='both')
    base.configure(dict(weather='seasonal',climate_seed=seed))
    base.run(120)
    feed_rows, comparisons = [],[]
    for count,residual in [(0,10)] + list(product((1,4),(0,10,20))):
        animals = [Grazer(str(i),5,5) for i in range(count)]
        trial = GrazingTrial(base.branch(),animals,residual)
        for day in range(1,31):
            trial.run(1)
            w = trial.world
            comparisons.append(dict(seed=seed,count=count,residual=residual,day=w.day,
                                    shoots=w.plants[0,:,5,5].sum(),
                                    valley=w.plants[0].sum(axis=0).mean(),
                                    water_error=w.residual()))
        feed_rows.extend(dict(seed=seed,count=count,residual=residual,**r) for r in trial.history)
    return feed_rows, comparisons


if __name__ == '__main__':
    results = [scenario(seed) for seed in range(6)]
    for i,name in enumerate(('grazer_intake.csv','grazer_landscape.csv')):
        write(name,[r for result in results for r in result[i]])

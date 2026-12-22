"""Replay selected single-factor perturbations against Hatfield cuts."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from .turnover import CASES, Rules, write
from .field_replay import harvest, score_harvest, REDUCTIONS

TRIALS = ('baseline','stress_half','stress_off','capacity_double','capacity_off')


def run(job):
    case,*args = job
    return case,harvest(args,plant_rules=Rules(**CASES[case]))


if __name__=='__main__':
    jobs = product(TRIALS,(2016,2017),(0,1),(.1,.3),('native',),(70,90),REDUCTIONS,('weather',))
    groups = {case:[] for case in TRIALS}
    with ProcessPoolExecutor(4) as pool:
        for case,rows in pool.map(run,jobs):
            groups[case].extend(rows)
    write('turnover_field.csv',[dict(case=case,**r) for case,rows in groups.items()
          for r in score_harvest(rows,rules=('native',),modes=('weather',))])

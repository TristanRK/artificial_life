"""Test preselected response variants in the existing site replays."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from .stress_recovery import MODES, treatment
from .field_replay import harvest, score_harvest, REDUCTIONS, read, write
from .boundaries import replay
from .deficit import Audit


class Trial(Audit):
    def configure(self,profile):
        super().configure(profile)
        self.response = treatment(self.mode)

    def rules(self,u,v):
        return self.response

    def record(self,r,w,p,u,v,f):
        super().record(r,w,p,u,v,f)
        self.days[-1].update(shoots=f['shoots'],growth=f['growth'],loss=f['mortality'])


def stillwater(job):
    year,mode = job
    data = read(f'stillwater_{year}.csv')
    if year==2024:
        data = [d for d in data if d['date']>='2024-06-03']
    trial = Trial(mode)
    result = replay((year,2,4,'restricted',False,150),data=data,experiment=trial)
    return dict(year=year,mode=mode,upper=result['upper_mae'],lower=result['lower_mae'],
                peak=max(d['shoots'] for d in trial.days),final=trial.days[-1]['shoots'],
                **{k:sum(d[k] for d in trial.days) for k in
                   ('growth','loss','evaporation','shallow_uptake','deep_uptake')})


def hatfield(job):
    mode,*args = job
    return mode,harvest(args,plant_rules=treatment(mode))


if __name__=='__main__':
    jobs = product(MODES,(2016,2017),(0,1),(.1,.3),('native',),(70,90),REDUCTIONS,('weather',))
    groups = {mode:[] for mode in MODES}
    with ProcessPoolExecutor(4) as pool:
        write('drought_stillwater.csv',list(pool.map(stillwater,product((2020,2024),MODES))))
        for mode,rows in pool.map(hatfield,jobs):
            groups[mode].extend(rows)
    write('drought_hatfield.csv',[dict(treatment=m,**r) for m,rows in groups.items()
          for r in score_harvest(rows,rules=('native',),modes=('weather',))])

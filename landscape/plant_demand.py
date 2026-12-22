"""Stillwater vegetation feedback experiments. See PlantDemand.md."""
from dataclasses import replace
from math import exp
import numpy as np
from .surface_drying import Surface, read, write, replay, TEXTURES
from .plants import establish

SURFACES = ('baseline','skin_stage')
TREATMENTS = ('live','prescribed','fixed','vpd','soil','both','lower_request')


def deficit(r):
    """Daily vapour pressure deficit proxy (kPa), matching field_weather."""
    def saturation(t):
        return .6108*exp(17.27*t/(t+237.3))
    return .5*(saturation(float(r['tmin']))+saturation(float(r['tmax'])))*(1-float(r['rh'])/100)


def soil_fraction(water,soil,depth):
    wp,fc = TEXTURES[soil,:2]
    return min(1.,water/(.5*depth*(fc-wp)))


class Feedback(Surface):
    def __init__(self,mode,treatment,states):
        super().__init__(mode)
        self.treatment = treatment
        self.states = states

    def begin(self,r,w):
        if self.treatment=='fixed':
            w.plants = establish((1,1))
        elif self.treatment=='prescribed':
            w.plants = self.states[r['date']].copy()
        elif self.treatment=='live' and self.mode=='baseline':
            self.states[r['date']] = w.plants.copy()
        self.shoots = w.plants[0].sum()
        self.vpd = deficit(r)

    def rules(self,u,v):
        base = super().rules(u,v)
        if self.treatment in ('soil','both'):
            return replace(base,uptake_scale=(soil_fraction(u,1,200),soil_fraction(v,2,800)))
        return base

    def partition(self,total,demand,cover):
        evaporation,self.unregulated = super().partition(total,demand,cover)
        if self.treatment in ('vpd','both'):
            self.request *= 1.5/max(1.5,self.vpd)
        if self.treatment=='lower_request':
            self.request *= .75
        return evaporation,self.request

    def record(self,r,w,p,u,v,f):
        super().record(r,w,p,u,v,f)
        self.days[-1].update(treatment=self.treatment,shoot_open=self.shoots,
                             shoot_close=f['shoots'],vpd=self.vpd,unregulated=self.unregulated,
                             growth=f['growth'],respiration=f['respiration'])


def run(year):
    data = read(f'stillwater_{year}.csv')
    if year==2024:
        data = [r for r in data if r['date']>='2024-06-03']
    states = {}
    days,scores = [],[]
    for treatment in TREATMENTS:
        for mode in SURFACES:
            trial = Feedback(mode,treatment,states)
            result = replay((year,2,4,'restricted',False,150),data=data,experiment=trial)
            rows = trial.days
            days.extend(rows)
            totals = {k:sum(r[k] for r in rows) for k in
                      ('requested','uptake','deep_uptake','evaporation','growth','respiration')}
            t = totals['uptake']
            et = t+totals['evaporation']
            score = dict(year=year,treatment=treatment,mode=mode,upper=result['upper_mae'],
                         lower=result['lower_mae'],mean_cover=np.mean([r['cover'] for r in rows]),
                         **totals,et=et)
            # Prescribed states import/export plant mass each day.
            for key in ('peak_shoot','peak_per_et','peak_per_t','growth_per_t'):
                score[key] = ''
            if treatment not in ('fixed','prescribed'):
                peak = max([rows[0]['shoot_open']]+[r['shoot_close'] for r in rows])
                score.update(peak_shoot=peak,peak_per_et=peak/et,peak_per_t=peak/t,
                             growth_per_t=totals['growth']/t)
            scores.append(score)
    return days,scores


if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(2) as pool:
        results = list(pool.map(run,(2020,2024)))
    write('plant_demand_daily.csv',[r for days,_ in results for r in days])
    write('plant_demand_scores.csv',[r for _,scores in results for r in scores])

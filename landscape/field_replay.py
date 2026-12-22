"""Replay weather without fitting physiology or soil parameters."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from statistics import median
import numpy as np
from .field_weather import read,write
from .hatfield import simulate, REDUCTIONS, YIELDS
from .hydrology import Catchment, Sheet
from .plants import establish
from .soil import TEXTURES, SoilPhysics
from .storm import Storm


def harvest(job, *, plant_rules=None):
    year,soil,retain,rule,rest,cut,mode = job
    daily = [r for r in read('hatfield_weather.csv')
             if f'{year}-09-01'<=r['date']<f'{year+1}-09-01']
    if mode=='rain':
        for r in daily:
            r['demand_mm'] = 3.
    results = simulate((year,0,0,soil,retain,rule,rest,cut),daily,plant_rules=plant_rules)
    for r in results:
        del r['seed'],r['events']
        r['mode'] = mode
    return results


def score_harvest(rows, *, rules=('native','access'), modes=('rain','weather')):
    for (year,season),field in YIELDS.items():
        for rule,mode in product(rules,modes):
            part = [r for r in rows if r['year']==year and r['season']==season
                    and r['rule']==rule and r['mode']==mode]
            assert len(part)==32
            def values(cut):
                return np.array([np.mean([r['harvest'] for r in part if
                    (r['cut'],r['soil'],r['retain'])==(cut,s,f)]) for s,f in product((0,1),(.1,.3))])
            control = values(0)
            for cut,observed in zip(REDUCTIONS,field):
                v = values(cut)
                yield dict(year=year,season=season,rule=rule,mode=mode,cut=cut,field=observed/10,
                           simulated=median(v),low=min(v),high=max(v),
                           field_drop=100*(1-observed/field[0]),drop=median(100*(1-v/control)))


def layers(r):
    # Nearest probe to each depth, with ties at the midpoints.
    def weighted(depths,weights):
        values = [r['vwc'+str(d)] for d in depths]
        if '' in values:
            return np.nan
        return np.dot(np.array(values,float),weights)
    return np.array([weighted((5,10,20),(.375,.375,.25)),
                     weighted((20,50,100),(.1875,.5,.3125))])


def station(soil,mode,*,data=None,physics=SoilPhysics(),audit=None):
    if data is None:
        data = read('stillwater.csv')
    w = Catchment(n=1,kind='flat',soil=soil)
    w.configure(dict(boundary='column'))
    w.plants = establish((1,1))
    wp,_,sat = TEXTURES[soil,:3]
    thickness = np.array([200,800])
    initial = (np.clip(layers(data[0]),wp,sat)-wp)*thickness
    w.upper.fill(initial[0])
    w.lower.fill(initial[1])
    w.ledger['initial'] = w.storage()
    previous = initial/thickness+wp
    for r in data[1:]:
        w.configure(dict(demand=float(r['demand_mm']) if mode=='weather' else 3.))
        w.step(pulse=float(r['rain_mm']),sheet=Sheet(cell_m=8),storm=Storm(3600),physics=physics)
        current = np.array([w.upper.item(),w.lower.item()])/thickness+wp
        if audit is not None:
            audit(r,previous,current,w.history[-1])
        predicted = (previous+current)/2
        previous = current
        if not abs(w.residual())<1e-7:
            raise ArithmeticError('Water budget failed')
        for i,obs in enumerate(layers(r)):
            yield dict(date=r['date'],soil=soil,mode=mode,layer=('upper','lower')[i],
                       observed=obs if np.isfinite(obs) else '',simulated=predicted[i],
                       initial=layers(data[0])[i],residual=w.residual())


def scores(rows):
    for soil,mode,layer in product(range(3),('fixed','weather'),('upper','lower')):
        group = [r for r in rows if (r['soil'],r['mode'],r['layer'])==(soil,mode,layer)
                 and r['observed']!='']
        obs = np.array([r['observed'] for r in group])
        sim = np.array([r['simulated'] for r in group])
        yield dict(soil=soil,mode=mode,layer=layer,n=len(obs),bias=np.mean(sim-obs),
                   mae=np.mean(abs(sim-obs)),rmse=np.mean((sim-obs)**2)**.5,
                   initial_mae=np.mean(abs(group[0]['initial']-obs)),
                   correlation=np.corrcoef(sim,obs)[0,1])


if __name__=='__main__':
    jobs = product((2016,2017),(0,1),(.1,.3),('native','access'),(70,90),REDUCTIONS,('rain','weather'))
    with ProcessPoolExecutor(max_workers=4) as pool:
        harvests = [r for result in pool.map(harvest,jobs) for r in result]
    write('weather_harvest.csv',harvests)
    write('weather_comparison.csv',list(score_harvest(harvests)))
    water = [r for s,m in product(range(3),('fixed','weather')) for r in station(s,m)]
    write('stillwater_replay.csv',water)
    write('stillwater_scores.csv',list(scores(water)))

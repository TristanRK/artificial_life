"""Stillwater two-layer storage and flux audit. All water depths in mm."""
from itertools import product
import numpy as np
from .field_weather import read, write
from .field_replay import layers, station
from .soil import SoilPhysics, TEXTURES

DEPTH = np.array([200,800])
FLUX = ('rain','export','entry','recharge','drainage','evaporation','shallow_uptake','deep_uptake')


def audit(data,soil,sd,*,physics=None):
    wp,fc,sat,k,_,sigma = TEXTURES[soil]
    observed = np.array([layers(r) for r in data])
    key = dict(year=data[0]['date'][:4],soil=soil,conductivity_sd=sd)
    days = []

    def record(r,start,end,f):
        delta = (end-start)*DEPTH
        budget = [f['entry']-f['recharge']-f['evaporation']-f['shallow_uptake'],
                  f['recharge']-f['drainage']-f['deep_uptake']]
        if not np.allclose(delta,budget,atol=1e-8,rtol=0):
            raise ArithmeticError('Layer imbalance')
        days.append(dict(**key,date=r['date'],**{name:f[name] for name in FLUX},
                         upper_change=delta[0],lower_change=delta[1]))

    rows = list(station(soil,'weather',data=data,physics=physics or SoilPhysics(conductivity_sd=sd),
                        audit=record))
    sim = np.array([r['simulated'] for r in rows]).reshape(-1,2)
    totals = {name:sum(d[name] for d in days) for name in FLUX}
    summary = dict(**key,half_life_days=np.log(2)*(sat-fc)*800/(10*10**(k+sigma*sd)),**totals)
    for i,label in enumerate(('upper','lower')):
        obs = observed[1:,i]
        summary[label+'_outside'] = int(((obs<wp)|(obs>sat)).sum())
        summary[label+'_n'] = int(np.isfinite(obs).sum())
        summary[label+'_mae_pp'] = 100*np.nanmean(abs(sim[:,i]-obs))
        summary[label+'_initial_clip_mm'] = (np.clip(observed[0,i],wp,sat)-observed[0,i])*DEPTH[i]
    spells = []
    start = 0
    for stop in range(len(days)+1):
        if stop<len(days) and days[stop]['rain']==0:
            continue
        if stop-start>=5:
            # Compare daily means over the same endpoints, excluding gaps.
            for i,label in enumerate(('upper','lower')):
                obs = observed[start+1:stop+1,i]
                if np.isfinite(obs[[0,-1]]).all():
                    spells.append(dict(**key,layer=label,first=days[start]['date'],
                        last=days[stop-1]['date'],observed_loss=(obs[0]-obs[-1])*DEPTH[i],
                        simulated_loss=(sim[start,i]-sim[stop-1,i])*DEPTH[i]))
        start = stop+1
    return days,summary,spells


if __name__=='__main__':
    daily,summary,spells = [],[],[]
    for file,soil,sd in product(('stillwater.csv','stillwater_2023.csv'),range(3),(0,-1)):
        d,s,p = audit(read(file),soil,sd)
        daily.extend(d)
        summary.append(s)
        spells.extend(p)
    write('partition_daily.csv',daily)
    write('partition.csv',summary)
    write('partition_spells.csv',spells)

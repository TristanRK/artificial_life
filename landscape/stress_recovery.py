"""Experimental daily stress memory. See Drought.md for interpretation."""
from itertools import product
import numpy as np
from .plants import Rules, advance, establish, cover
from .field_weather import write

MODES = ('baseline','half','closure','memory','threshold','combined','buffer')
DURATIONS = (0,1,3,7,14,28,56)


class Response:
    def __init__(self,mode):
        if mode not in MODES:
            raise ValueError('Unknown drought treatment')
        self.mode = mode
        self.memory = 0.
        self.spent = 0.

    def regulate(self,requests,dt):
        if dt!=1:
            raise ValueError('Drought trials require daily plant steps')
        self.potential = requests.sum()
        if self.mode in ('closure','combined','buffer'):
            return requests*(1-.6*self.memory)
        return requests

    def respond(self,requests,stress,shoot,available,rules):
        unmet = np.where(requests>0,stress,0.)
        tau = np.where(unmet>self.memory,7.,2.)
        self.memory = unmet+(self.memory-unmet)*np.exp(-1/tau)
        self.request = requests.sum()
        severity = unmet
        if self.mode=='memory':
            severity = unmet*self.memory
        if self.mode in ('threshold','combined','buffer'):
            severity = unmet*np.clip((self.memory-.4)/.6,0,1)
        cost = np.zeros_like(shoot)
        if self.mode=='buffer':
            # Pay one unit of reserves per unit of shoot loss avoided.
            risk = shoot*rules.stress_loss*severity*rules.mortality
            cost = np.minimum(.5*risk,np.maximum(0,available))
            severity = severity*(1-np.divide(cost,risk,out=np.zeros_like(cost),where=risk>0))
        self.spent += cost.sum()
        self.unmet = unmet.mean()
        self.severity = severity.mean()
        return severity,cost


def treatment(mode):
    if mode=='baseline':
        return Rules()
    if mode=='half':
        return Rules(stress_loss=.0225)
    return Rules(drought=Response(mode))


def challenge(mode,length,*,split=False):
    """Prescribed daily supply isolates physiology from changing soil stores."""
    rules = treatment(mode)
    plants = establish((1,1))
    schedule = [False]*14+[True]*length
    if split:
        schedule = [False]*14+[True]*7+[False]*7+[True]*7
    schedule += [False]*28
    rows = []
    for i,dry in enumerate(schedule):
        # Available before evaporation. Restrict both layers on stress days.
        u,v = (.5,.25) if dry else (8.,8.)
        before = plants.sum()
        plants,e,t,b,f = advance(plants,np.array([[u]]),np.array([[v]]),4.,
                                  cover(plants),rules=rules)
        if abs(plants.sum()-before-f['growth']+f['respiration'])>1e-8:
            raise ArithmeticError('Mass imbalance')
        response = rules.drought
        rows.append(dict(mode=mode,pattern='split' if split else str(length),day=i+1,
                         dry=int(dry),shoot=f['shoots'],reserve=plants[1].sum(),
                         buds=plants[2].sum(),litter=plants[3].sum(),growth=f['growth'],
                         respiration=f['respiration'],uptake=f['shallow_uptake']+f['deep_uptake'],
                         evap=e.item(),memory=response.memory.mean() if response else '',
                         spent=response.spent if response else 0.))
    pre = rows[13]['shoot']
    end = rows[-29]
    return rows,dict(mode=mode,pattern=end['pattern'],start=pre,end=end['shoot'],
                     day7=rows[-22]['shoot'],day28=rows[-1]['shoot'],
                     recovery=next((i for i,r in enumerate(rows[-29:]) if r['shoot']>=pre),''),
                     reserve=rows[-1]['reserve'],spent=rows[-1]['spent'],
                     dry_uptake=sum(r['uptake'] for r in rows if r['dry']))


if __name__=='__main__':
    results = [challenge(m,n) for m,n in product(MODES,DURATIONS)]
    results.extend(challenge(m,14,split=True) for m in MODES)
    write('drought_daily.csv',[r for rows,_ in results for r in rows])
    write('drought_scores.csv',[s for _,s in results])

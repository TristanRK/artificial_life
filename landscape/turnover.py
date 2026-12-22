"""Daily plant mass budgets for the paired Stillwater histories."""
from itertools import product
import numpy as np
from .boundaries import replay, read, write
from .plants import Rules, Strategy
from .deficit import Audit

CASES = dict(baseline={}, efficiency_up=dict(efficiency=3.125),
             storage_half={}, maintenance_off=dict(maintenance=0.),
             mortality_half=dict(mortality=.5), stress_half=dict(stress_loss=.0225),
             stress_off=dict(stress_loss=0.), capacity_double=dict(capacity=800.),
             capacity_off=dict(capacity=float('inf')))


class Ledger(Audit):
    def begin(self,r,w):
        self.before = w.plants.copy()

    def options(self,u,v):
        self.rule = Rules(**CASES[self.mode])
        opts = dict(rules=self.rule,budget=self.budget)
        if self.mode=='storage_half':
            opts['strategy'] = Strategy(mask=np.ones_like(self.before[0],dtype=bool),storage=.1)
        return opts

    def budget(self,growth,bank,restart,respiration,discard,loss):
        shoot,reserve,dormant,_ = self.before
        death = np.where(reserve<=restart+respiration,dormant,0)
        buds = np.minimum(.05*growth,np.maximum(0,5-dormant))
        routine = .008*self.rule.mortality*shoot
        # These histories must not attribute an extinction write-off to stress.
        self.parts = dict(growth=growth,bank=bank,buds=buds,restart=restart,
                          maintenance=respiration,death=death,discard=discard,
                          routine=routine,stress=loss-death-discard-routine,
                          new_shoot=growth-bank-buds)

    def record(self,r,w,p,u,v,f):
        a = self.parts
        if np.any((w.plants[0]==0)&(self.before[0]>0)):
            raise ArithmeticError('Extinction requires a separate shoot write-off')
        loss = a['routine']+a['stress']
        change = np.stack([a['new_shoot']+a['restart']-loss,
                           a['bank']-a['restart']-a['maintenance']-a['discard'],
                           a['buds']-a['death'],loss+a['death']+a['discard']])
        if not np.allclose(w.plants-self.before,change,atol=1e-8,rtol=0):
            raise ArithmeticError('Pool budget failed')
        self.days.append(dict(case=self.mode,date=r['date'],opening=self.before[0].sum(),
            shoots=f['shoots'],reserve=w.plants[1].sum(),dormant=w.plants[2].sum(),
            litter=w.plants[3].sum(),uptake=f['uptake'],et=f['uptake']+f['evaporation'],
            uncapped=self.rule.efficiency*f['uptake'],**{k:x.sum() for k,x in a.items()}))


def window(rows,label):
    first,last = rows[0],rows[-1]
    totals = {k:sum(d[k] for d in rows) for k in
              ('uptake','et','uncapped','growth','new_shoot','bank','buds','restart',
               'maintenance','death','discard','routine','stress')}
    gain = last['shoots']-first['opening']
    return dict(year=last['date'][:4],case=last['case'],window=label,start=first['date'],
                end=last['date'],days=len(rows),opening=first['opening'],closing=last['shoots'],
                gain=gain,**totals,net_per_et=gain/totals['et'],net_per_t=gain/totals['uptake'],
                growth_per_t=totals['growth']/totals['uptake'],
                production_per_et=totals['new_shoot']/totals['et'],
                production_per_t=totals['new_shoot']/totals['uptake'])


def run(job):
    year,case = job
    data = read(f'stillwater_{year}.csv')
    if year==2024:
        data = [r for r in data if r['date']>='2024-06-03']
    ledger = Ledger(case)
    result = replay((year,2,4,'restricted',False,150),experiment=ledger,data=data)
    days = ledger.days
    peak = 1+int(np.argmax([d['shoots'] for d in days]))
    summaries = [window(days,'full'),window(days[:peak],'to_peak')]
    if peak<len(days):
        summaries.append(window(days[peak:],'after_peak'))
    return days,summaries,dict(year=year,case=case,peak=days[peak-1]['shoots'],
                              peak_date=days[peak-1]['date'],final=days[-1]['shoots'],
                              upper_mae=result['upper_mae'],lower_mae=result['lower_mae'])


if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as pool:
        results = list(pool.map(run,product((2020,2024),CASES)))
    write('turnover_daily.csv',[d for days,_,_ in results for d in days])
    write('turnover_windows.csv',[s for _,scores,_ in results for s in scores])
    write('turnover_scores.csv',[s for _,_,s in results])

"""Paired controlled supply challenges. See RepeatedStress.md."""
from itertools import product
import numpy as np
from .plants import Rules, Strategy, advance, cover, establish
from .stress_recovery import Response
from .field_weather import write

TYPES = ('half','combined','buffer','saver','spender')
PAIRS = (('half','buffer'),('combined','buffer'),('spender','saver'))
CONTROLS = tuple((t,t) for t in TYPES)
ROOTS = {'equal':(.6,.6),'shallow_first':(.85,.35),'deep_first':(.35,.85)}
DRY = {'wet':(0,), 'brief':(7,), 'regular':(28,), 'long':(56,), 'variable':(7,21,56)}
SUPPLY = {'full':(8.,8.),'partial':(3.,1.)}
BURN = 6
CYCLES = 18


class Mixed(Response):
    """Use the same memory and protection equations as the single trials."""
    def __init__(self,types):
        super().__init__('buffer')
        self.half = types=='half'
        self.protect = ~(self.half | (types=='combined'))

    def regulate(self,requests,dt):
        return np.where(self.half,requests,super().regulate(requests,dt))

    def respond(self,requests,stress,shoot,available,rules):
        severity,self.cost = super().respond(requests,stress,shoot,
                                             available*self.protect,rules)
        self.empty = available<=self.cost+1e-10
        return np.where(self.half,.5*stress,severity),self.cost


def designs():
    # Five single populations and paired communities in independent columns.
    for name in TYPES:
        yield name,name,'equal',1.
    for (a,b),roots,start in product(PAIRS+CONTROLS,ROOTS,(.01,.05,.5,.95,.99)):
        yield a,b,roots,start


def simulate(job, *, burn=BURN, cycles=CYCLES, audit=None):
    regime,recovery,supply = job
    configs = list(designs())
    if audit is not None:
        configs = audit.design(configs)
    n = len(configs)
    types = np.array([[a,b] for a,b,_,_ in configs]).T[:,:,None]
    roots = np.array([ROOTS[k] for _,_,k,_ in configs]).T[:,:,None]
    share = np.array([x for *_,x in configs])
    # Rare arms start with a single resident. Equal starts share initial pools.
    initial = np.where(share==.5,.5,(share>.5).astype(float))
    plants = establish((n,1))*np.stack([initial,1-initial])[None,:,:,None]
    response = Mixed(types)
    rules = Rules(drought=response)
    strategy = Strategy(mask=(types=='saver')|(types=='spender'),
                        storage=np.where(types=='saver',.35,.05))
    daily_shape = (2,n,1)
    history = []
    spend = np.zeros(daily_shape)
    exhausted = np.zeros(daily_shape,dtype=bool)
    low = np.zeros_like(exhausted)
    empty_buds = np.zeros_like(exhausted)
    def step(amount):
        nonlocal plants
        upper,lower = (np.full((n,1),x) for x in amount)
        before = plants.sum(axis=(0,1))
        plants,e,t,b,f = advance(plants,upper,lower,4.,cover(plants),rules=rules,
                                 uptake_roots=roots,regrowth_roots=roots,strategy=strategy)
        if (np.any(e+t>upper+1e-9) or np.any(b>lower+1e-9) or
                np.any(e+t+b>4+1e-9) or not np.isfinite(before).all()):
            raise ArithmeticError('Invalid column')
        if audit is not None:
            audit.filter(plants)
        spend[:] += response.cost
        exhausted[:] |= response.empty
        low[:] |= plants[1]<1e-9
        empty_buds[:] |= plants[2]<1e-9

    for _ in range(14):
        step(SUPPLY['full'])
    for cycle in range(-burn,cycles):
        if audit is not None:
            audit.observe(cycle,plants)
        if cycle==0:
            # Replace a fraction of the resident with an equal mass of the
            # entrant in the resident's pool proportions and stress state.
            for j,s in enumerate(share):
                if s in (.5,1.) or (audit is not None and not audit.allowed[j]):
                    continue
                stock = plants[:3,:,j,0].sum(axis=1)
                plants[:3,:,j,0] = stock[:,None]*np.array([s,1-s])
                response.memory[:,j,0] = response.memory[int(s<.5),j,0]
        dry = DRY[regime][cycle%len(DRY[regime])]
        spend.fill(0)
        exhausted.fill(False)
        low.fill(False)
        empty_buds.fill(False)
        opening = plants[:3].sum(axis=0)
        old = plants[0].copy()
        reserve = plants[1].copy()
        for _ in range(dry):
            step((.5,.25))
        trough = plants[0].copy()
        recovered = np.where(trough>=old,0,-1)
        for i in range(1,recovery+1):
            step(SUPPLY[supply])
            recovered[(plants[0]>=old)&(recovered<0)] = i

        if audit is not None:
            continue
        for j,(a,b,k,s) in enumerate(configs):
            if cycle<0 and s!=1:
                continue
            for g in range(1 if s==1 else 2):
                history.append(dict(regime=regime,wet=recovery,supply=supply,a=a,b=b,roots=k,
                    start=s,group=g,cycle=cycle+1,dry=dry,opening=opening[g,j,0],
                    shoot_start=old[g,j,0],reserve_start=reserve[g,j,0],dry_end=trough[g,j,0],
                    shoots=plants[0,g,j,0],reserve=plants[1,g,j,0],buds=plants[2,g,j,0],
                    spent=spend[g,j,0],depleted=int(exhausted[g,j,0]),empty_close=int(low[g,j,0]),bud_loss=int(empty_buds[g,j,0]),
                    recovered=int(recovered[g,j,0]) if old[g,j,0]>0 else -1))
    if audit is not None:
        audit.observe(cycles,plants)
    return history


def summarize(history):
    groups = {}
    for r in history:
        if r['cycle']<=0:
            continue
        key = tuple(r[k] for k in ('regime','wet','supply','a','b','roots','start','group'))
        groups.setdefault(key,[]).append(r)
    for rows in groups.values():
        first,last = rows[0],rows[-1]
        def live(r):
            return r['shoots']+r['reserve']+r['buds']
        yield dict(**{k:first[k] for k in ('regime','wet','supply','a','b','roots','start','group')},
                   opening=first['opening'],early=live(rows[2]),final=live(last),
                   mean_shoot=np.mean([r['shoots'] for r in rows[-3:]]),
                   reserve=last['reserve'],spent=sum(r['spent'] for r in rows),
                   depleted=sum(r['depleted'] for r in rows),empty_close=sum(r['empty_close'] for r in rows),bud_loss=sum(r['bud_loss'] for r in rows),
                   recovered=sum(r['recovered']>=0 for r in rows))


def invasion(scores):
    # Replace the rare entrant with a clone of the resident at the same
    # starting fraction and root assignment. Both arms use the same schedule.
    index = {(r['a'],r['b'],r['roots'],r['start'],r['group']):r for r in scores}
    def share(a,b,k,s,g,t):
        masses = [index[a,b,k,s,i][t] for i in (0,1)]
        if sum(masses)<=0:
            raise ArithmeticError('Empty community')
        return masses[g]/sum(masses)
    for a,b in PAIRS:
        for k,f in product(ROOTS,(.01,.05)):
            row = dict(regime=scores[0]['regime'],wet=scores[0]['wet'],supply=scores[0]['supply'],
                       a=a,b=b,roots=k,fraction=f)
            for g,name,s,resident in [(0,'a',f,b),(1,'b',1-f,a)]:
                candidate = index[a,b,k,s,g]
                row[name+'_gain'] = candidate['final']/candidate['opening']
                for t in ('early','final'):
                    row[name+'_'+t] = share(a,b,k,s,g,t)
                    row[name+'_control_'+t] = share(resident,resident,k,s,g,t)
            row['both'] = int(all(row[name+'_gain']>1 and
                all(row[name+'_'+t]>max(f,row[name+'_control_'+t])+1e-8 for t in ('early','final'))
                for name in ('a','b')))
            yield row


def followup(job):
    wet,burn = job
    rows = simulate(('brief',wet,'partial'),burn=burn,cycles=120)
    return [dict(burn=burn,**r) for r in rows if r['a']=='half' and r['b']=='buffer'
            and r['roots']=='deep_first' and r['cycle'] in (1,3,18,60,120)]


if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    jobs = list(product(('brief','regular','long','variable'),(7,21,56),SUPPLY))
    jobs.append(('wet',56,'full'))
    with ProcessPoolExecutor(4) as pool:
        histories = list(pool.map(simulate,jobs))
        extended = list(pool.map(followup,product((7,21),(6,60))))
    write('repeated_extended.csv',[r for rows in extended for r in rows])
    scores = [list(summarize(h)) for h in histories]
    write('repeated_scores.csv',[s for group in scores for s in group])
    write('repeated_invasion.csv',[s for group in scores for s in invasion(group)])
    write('repeated_cycles.csv',[r for h in histories for r in h
          if r['start']==1 or (r['a']!=r['b'] and r['roots']=='equal' and r['start'] in (.05,.5,.95))])

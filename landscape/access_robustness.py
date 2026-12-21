"""Matched water requirement and topsoil experiments, Phase 2C.5i."""
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from .regrowth_rules import accessible, Strategy, CLIMATES
from .variability import scenario, association, field_groups, write

GRID = {f'q{q}_f{f}': (q,f/100) for q in (1,2,4) for f in (60,80,95)}
REFERENCE = 'q2_f80'
TOP = {'upper13':1.3,'upper16':1.6}
MAIN = ('native',REFERENCE,*TOP)


class Gate:
    def __init__(self, case):
        self.case = case

    def __call__(self, upper, lower, wet):
        if self.case in GRID:
            signal = accessible(upper,lower,*GRID[self.case])
        elif self.case in TOP:
            signal = upper>=TOP[self.case]
        else:
            signal = wet[0]
        self.signal = signal
        return np.stack([signal,wet[1]])


def jobs():
    for c in CLIMATES:
        for seed in range(3):
            for soil in ('flat','patch'):
                for case in MAIN:
                    yield c,soil,seed,case,20 if c=='standard' else 10
    for seed in range(3):
        for soil in ('flat','patch'):
            for case in GRID:
                if case!=REFERENCE:
                    yield 'standard',soil,seed,case,10


def run(job):
    climate,soil,seed,case,years = job
    w,settings = scenario(soil,seed,0,association(field_groups()))
    annual,wet_days = CLIMATES[climate]
    w.configure(dict(annual=annual,wet_days=wet_days))
    mask = np.zeros_like(w.plants[0],dtype=bool)
    mask[0] = True
    gate = Gate(case)
    strategy = Strategy(mask,wet_rule=gate)
    rows = []
    flux = []
    for year in range(1,years+1):
        peak = np.zeros_like(w.upper)
        totals = np.zeros((6,*peak.shape))
        opening = w.plants[1,0].copy()
        disagree = {k:0 for k in TOP}
        actionable = disagree.copy()
        for day in range(365):
            before = w.plants
            flux.clear()
            w.step(**settings,strategy=strategy,budget=lambda *v:flux.extend(v))
            np.maximum(peak,w.plants[0,0],out=peak)
            for dst,src in zip(totals,flux):
                dst += src[0]
            if case==REFERENCE:
                ready = (before[0,0]<15)&(before[1,0]>0)&(before[2,0]>0)
                for k,limit in TOP.items():
                    diff = gate.signal!=(w.upper>=limit)
                    disagree[k] += int(diff.sum())
                    actionable[k] += int((diff&ready).sum())
        growth,bank,restart,cost,discard,loss = totals
        err = w.plants[1,0]-opening-bank+restart+cost+discard
        if not (abs(w.residual())<1e-7 and np.max(abs(err))<1e-8):
            raise ArithmeticError('Water or reserve budget failed')
        a,b = w.plants[:3].sum(axis=0)
        row = dict(climate=climate,soil=soil,seed=seed,case=case,year=year,
                   occupied=int((a>.01).sum()),active=int((peak>=.01).sum()),
                   substantial=int((a>1).sum()),shared=int(((a>.01)&(b>.01)).sum()),
                   deep=int((b>.01).sum()),living=a.mean(),reserve=w.plants[1,0].mean(),
                   peak=peak.mean(),growth=growth.mean(),loss=loss.mean(),
                   maintenance=cost.mean(),restart=restart.mean(),residual=w.residual())
        for k in TOP:
            row['diff_'+k] = disagree[k] if case==REFERENCE else ''
            row['ready_'+k] = actionable[k] if case==REFERENCE else ''
        rows.append(row)
    return rows


if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=4) as pool:
        write('access_robustness.csv',[r for batch in pool.map(run,jobs()) for r in batch])

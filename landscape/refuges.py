"""Track the same cells through years 1–40 of the shallow access experiment."""
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
import numpy as np
from .access_robustness import Gate, REFERENCE
from .plants import Strategy
from .variability import scenario, association, field_groups, write

BRANCHES = ('continued','drought','changed')


def forcing(seed,branch,year):
    return dict(annual=250 if branch=='drought' and year in (21,22) else 500,
                climate_seed=seed+10 if branch=='changed' and year>20 else seed)


def neighbours(a):
    """Sum orthogonal neighbours, without wrapping at valley boundaries."""
    padded = np.pad(a.astype(int),1)
    return padded[2:,1:-1]+padded[:-2,1:-1]+padded[1:-1,:-2]+padded[1:-1,2:]


def annual(w,settings,year):
    peak = np.zeros_like(w.upper)
    upper,lower,entry = np.zeros((3,*w.soil.shape))
    for _ in range(365):
        w.step(**settings)
        np.maximum(peak,w.plants[0,0],out=peak)
        upper += w.upper
        lower += w.lower
        entry += w.entry
    if w.day!=year*365 or not abs(w.residual())<1e-7:
        raise ArithmeticError('Calendar or water budget failed')
    a,b = w.plants[:3].sum(axis=0)
    return dict(shallow=a,deep=b,peak=peak,upper=upper/365,lower=lower/365,
                entry=entry,around_s=neighbours(a>.01),around_d=neighbours(b>.01))


def records(meta,year,branch,fields,mask):
    for y,x in zip(*np.where(mask)):
        yield dict(**meta,year=year,branch=branch,row=y+1,col=x+1,
                   **{k:v[y,x] for k,v in fields.items()})


def run(job):
    pattern,seed = job
    w,settings = scenario('patch',seed,pattern,association(field_groups()))
    mask = np.zeros_like(w.plants[0],dtype=bool)
    mask[0] = True
    settings['strategy'] = Strategy(mask,wet_rule=Gate(REFERENCE))
    meta = dict(pattern=pattern,seed=seed)
    history = []
    counts = []
    for year in range(1,21):
        fields = annual(w,settings,year)
        history.append(fields)
        a,b = fields['shallow'],fields['deep']
        counts.append(dict(**meta,year=year,occupied=int((a>.01).sum()),
                           shared=int(((a>.01)&(b>.01)).sum()),deep=int((b>.01).sum()),
                           living=a.mean(),residual=w.residual()))
    focal = a>.01
    print(job,'occupied',int(focal.sum()),'shared',counts[-1]['shared'],flush=True)
    cells = dict(fields,texture=w.soil,elevation=w.z,
                 ratio=settings['physics'].grid.conductivity_ratio)
    trace = [r for year,item in enumerate(history,1)
             for r in records(meta,year,'original',item,focal)]
    if focal.any():
        # Same map and weather with the shallow group absent from initialisation.
        alone,_ = scenario('patch',seed,pattern,association(field_groups()))
        alone.plants[:,0] = 0
        for year in range(1,21):
            other = annual(alone,settings,year)
            trace.extend(records(meta,year,'deep_alone',other,focal))
        cells['deep_alone'] = other['deep']
        for branch in BRANCHES:
            v = deepcopy(w)
            for year in range(21,41):
                v.configure(forcing(seed,branch,year))
                item = annual(v,settings,year)
                trace.extend(records(meta,year,branch,item,focal))
    else:
        cells['deep_alone'] = np.full_like(a,'',dtype=object)
    return counts,list(records(meta,20,'original',cells,mask[0])),trace


if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=4) as pool:
        jobs = [(p,s) for s in (0,2,1,3) for p in range(3)]
        results = list(pool.map(run,jobs))
    for i,name in enumerate(('refuge_counts','refuge_map','refuge_history')):
        write(name+'.csv',[r for result in results for r in result[i]])

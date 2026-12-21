"""Phase 2C.5b. Run python3 -m landscape.recruitment."""
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
import numpy as np
from .variability import scenario, field_groups, association, write
from .dispersal import clear, pulse


def gap_mask(side):
    mask = np.zeros((12,12),bool)
    lo = (12-side)//2
    mask[lo:lo+side,lo:lo+side] = True
    return mask


def record(w, mask, meta, isolated):
    a,b = w.plants[:3].sum(axis=0)[:,mask]
    return dict(**meta, isolated=int(isolated), year=w.day//365,
                occupied=int(((a+b)>.01).sum()), shallow=int((a>.01).sum()),
                deep=int((b>.01).sum()), shared=int(((a>.01)&(b>.01)).sum()),
                living=(a+b).mean(), residual=w.residual())


def track(w, settings, cohort, meta, remove, irrigate):
    # Follow cells empty of shallow plants immediately before the year 3 pulse.
    if remove:
        w.plants[3,1,cohort] += w.plants[:3,1,cohort].sum(axis=0)
        w.plants[:3,1,cohort] = 0
    rows = []
    for day in range(120,366):
        rain = 5 if irrigate and day>180 and day%5==0 else 0
        w.step(pulse=rain,**settings)
        if day in (120,180,210,240,270,300,330,365):
            a,r,b = w.plants[:3,0,cohort]
            rows.append(dict(**meta,remove=int(remove),irrigate=int(irrigate),day=day,
                             cells=len(a),present=int(((a+r+b)>.01).sum()),
                             shoot=a.sum(),reserve=r.sum(),buds=b.sum(),
                             upper=w.upper[cohort].sum(),residual=w.residual()))
    return rows


def run(job):
    weather, pattern, side = job
    meta = dict(weather=weather,pattern=pattern,side=side)
    w, settings = scenario('patch',weather,pattern,association(field_groups()))
    mask = gap_mask(side)
    rows, diagnostics = [], []
    for year in range(1,11):
        if year==2:
            clear(w.plants,(mask,))
            if w.plants[:3,:,mask].any():
                raise ArithmeticError("Gap clearance failed")
        if year==5:
            branch = deepcopy(w)
        for day in range(1,366):
            if year>=2 and day==120:
                empty = w.plants[:3,0].sum(axis=0)==0
                _, recruits = pulse(w.plants,w.upper,True)
                if side==4 and year==3:
                    cohort = mask & empty & (recruits[0]>0)
                    for remove in (False,True):
                        for irrigate in (False,True):
                            diagnostics.extend(track(deepcopy(w),settings,cohort,meta,remove,irrigate))
                if year>=5:
                    pulse(branch.plants,branch.upper,True,isolated=mask)
            w.step(**settings)
            if year>=5:
                branch.step(**settings)
        if year>=2:
            rows.append(record(w,mask,meta,False))
        if year>=5:
            rows.append(record(branch,mask,meta,True))
    return rows, diagnostics


if __name__=='__main__':
    jobs = [(w,p,s) for s in (4,2,6) for w in range(3) for p in range(3)]
    with ProcessPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(run,jobs))
    for i,name in enumerate(('gap_size','recruit_fate')):
        write(name+'.csv',[r for pair in results for r in pair[i]])

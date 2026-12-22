"""Small-population response grid. No input unless explicitly introduced."""
from itertools import product
import numpy as np
from .viability import filter_pools, POLICIES, write
from .plants import advance, cover

PATTERNS = {'balanced':(1,1,1),'shoot_only':(1,0,0),'buds_only':(0,0,1),
            'reserve_only':(0,1,0),'dormant':(0,1,1),'poor':(0,.1,1),
            'tiny_bud':(0,1,1e-6),'bud_bank':(0,10,1)}
SIZES = (1e-12,1e-8,1e-5,.001,.01,.1,1.)
REPS = 64


def grid(dry):
    rng = np.random.default_rng(7200+dry)
    jobs = list(product(PATTERNS,SIZES,POLICIES,(.001,.01,.1)))
    policy = np.array([j[2] for j in jobs])[None,:,None]
    cutoff = np.array([j[3] for j in jobs])[None,:,None]
    p = np.zeros((4,2,len(jobs),REPS))
    for i,(name,size,_,_) in enumerate(jobs):
        p[:3,0,i] = np.array(PATTERNS[name])[:,None]*size
    filter_pools(p,policy,cutoff,rng)
    first = np.zeros(p.shape[2:],dtype=int)
    for day in range(1,dry+366):
        water = np.full(p.shape[2:],0. if day<=dry else 8.)
        before = p.sum(axis=(0,1))
        empty = p[:3].sum(axis=0)==0
        p,_,_,_,f = advance(p,water,water,4.,cover(p))
        mass = p.sum(axis=0)
        filter_pools(p,policy,cutoff,rng)
        if (not np.allclose(mass,p.sum(axis=0),rtol=0,atol=1e-9)
                or np.any(p[:3].sum(axis=0)[empty]>0) or not np.isfinite(before).all()):
            raise ArithmeticError('Invalid extinction transition')
        if day>dry:
            first[(first==0)&(p[0,0]>=1)] = day-dry
    for i,(name,size,mode,threshold) in enumerate(jobs):
        hits = first[i,first[i]>0]
        yield dict(dry=dry,pattern=name,size=size,policy=mode,threshold=threshold,
                   trials=REPS,reached=len(hits),median_day=np.median(hits) if len(hits) else '',
                   extinct=int((p[:3,0,i].sum(axis=0)==0).sum()))


if __name__=='__main__':
    write('viability_grid.csv',[row for dry in (0,28) for row in grid(dry)])

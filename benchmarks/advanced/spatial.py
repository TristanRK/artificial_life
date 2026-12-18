"""Periodic radius queries. Include self once per query."""
import json
from pathlib import Path
import random
import time
import numpy as np
from numba import njit
from scipy.spatial import cKDTree


@njit(inline='always')
def near(x, y, a, b, width):
    dx, dy = abs(x-a), abs(y-b)
    dx, dy = min(dx, width-dx), min(dy, width-dy)
    return dx*dx+dy*dy <= 1.


@njit
def brute(p, width):
    out = np.zeros(len(p), dtype=np.int64)
    for i, (x,y) in enumerate(p):
        for a,b in p:
            out[i] += near(x,y,a,b,width)
    return out


@njit
def cells(p, width, sparse):
    heads = np.full(0 if sparse else width**2, -1, dtype=np.int64)
    table = {-1: -1}
    links = np.empty(len(p), dtype=np.int64)
    for i,(x,y) in enumerate(p):
        key = int(x)*width+int(y)
        if sparse:
            links[i] = (table[key] if key in table else -1)
            table[key] = i
        else:
            links[i] = heads[key]
            heads[key] = i
    out = np.zeros(len(p), dtype=np.int64)
    for i,(x,y) in enumerate(p):
        for dx in (-1,0,1):
            for dy in (-1,0,1):
                key = ((int(x)+dx)%width)*width+(int(y)+dy)%width
                j = (table[key] if key in table else -1) if sparse else heads[key]
                while j >= 0:
                    out[i] += near(x,y,p[j,0],p[j,1],width)
                    j = links[j]
    return out


def compare(p, width, repeats):
    methods = {'grid':lambda: cells(p,width,False),
               'hash':lambda: cells(p,width,True),
               'tree':lambda: cKDTree(p,boxsize=width).query_ball_point(
                   p,1.,return_length=True)}
    if len(p)<=10000:
        methods['brute'] = lambda: brute(p,width)
    ref = None
    timings = {k:[] for k in methods}
    for _ in range(repeats):
        for name in order.sample(list(methods),len(methods)):
            start = time.perf_counter()
            counts = methods[name]()
            timings[name].append(1000*(time.perf_counter()-start))
            if ref is None:
                ref = counts
            np.testing.assert_array_equal(counts,ref)
    return dict(milliseconds=timings,pairs=int((ref.sum()-len(p))//2))


order = random.Random(42)
rng = np.random.default_rng(42)
edge = np.array([[0.,0.],[9.9,0.],[1.,0.],[0.,9.9],[0.,0.]])
compare(edge,10,1)
np.testing.assert_array_equal(brute(edge,10),[5,4,3,4,5])
results = {}
for size,width in [(1000,32),(10000,100),(100000,316),(1000000,1000),(10000,2000)]:
    result = compare(rng.random((size,2))*width,width,3)
    results[f'{size}/{width}'] = result
    print(size,width,result,flush=True)
Path(__file__).with_name('spatial.json').write_text(json.dumps(results,indent=2)+'\n')

"""Check the selected 1.30 mm/day history signal on the original domain."""
from concurrent.futures import ThreadPoolExecutor
from . import World
from .resilience import OUT, store
import numpy as np


def check(origin):
    start = World(seed=0)
    parent = start.branch(rain=origin).run(500)
    fields = parent.fields.copy()
    fields[2] *= start.fields[2]/4
    fields[2] *= parent.fields[2].mean()/fields[2].mean()
    w = World(parent.branch(rain=1.3).cfg,0,fields)
    rows = []
    for t in range(0,2001,50):
        w.run(t-w.day)
        p = w.fields[2]
        rows.append(dict(origin=origin,t=t,mean=p.mean(),sd=p.std(),
                         water_error=w.history[-1]['water_error'] if t else 0,
                         plant_error=w.history[-1]['plant_error'] if t else 0))
    np.save(OUT/f'history-{origin}.npy',p)
    return rows


if __name__=='__main__':
    OUT.mkdir(exist_ok=True)
    with ThreadPoolExecutor(2) as pool:
        series = pool.map(check,[1.1,1.6])
        store('domain_check',[row for trial in series for row in trial])

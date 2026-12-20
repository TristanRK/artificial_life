"""Compare one 40 mm storm and five further dry days under step refinement."""
from .hydrology import Catchment
import numpy as np


def simulate(kind,steps):
    w = Catchment(kind)
    if kind=='basin':
        w.configure(dict(boundary='closed'))
    w.step(40,steps)
    storm = w.surface.copy()
    for _ in range(5):
        w.step(steps=steps)
    return w,storm


if __name__=='__main__':
    for kind in ('valley','slope','basin'):
        ref,storm = simulate(kind,768)
        for steps in (48,96,192,384):
            w,p = simulate(kind,steps)
            print(kind,steps, 'storm relative L1',np.abs(storm-p).sum()/storm.sum(),
                  'six-day storage error mm',abs(w.storage()-ref.storage()),
                  'residual',w.residual())

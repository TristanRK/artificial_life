"""Paired L02 drought sweep. No changes to the L01 equations."""
from concurrent.futures import ThreadPoolExecutor
import csv
from pathlib import Path
import sys
import time

import numpy as np
from . import World

OUT = Path('runs/L02')
DURATIONS = (7, 10, 12, 14, 16, 18, 21, 24, 27, 30, 60)
HORIZON = 1095
ARMS = [(d, False) for d in DURATIONS] + [(d, True) for d in (14, 30, 60)]


def source(seed):
    path = Path(f'runs/L01/base-{seed}-full/365.npy')
    if path.exists():
        return np.load(path, allow_pickle=False)
    return World(seed=seed).run(365).fields


def restore(world):
    """One 5 mm pulse on a central disc of radius 40 m on the first wet day."""
    n = world.cfg.n
    y, x = (np.indices((n, n)) + .5 - n/2)*world.cfg.h
    mask = x*x + y*y <= 40**2
    world.fields[0, mask] += 5
    world.external[0] += 5*mask.mean()


def trial(seed):
    output = OUT/f'seed-{seed}.csv'
    if output.exists():
        return
    start = time.monotonic()
    control = World(seed=seed, fields=source(seed))
    dry = control.branch(rain=0)
    active = {}
    with output.with_suffix('.part').open('w') as stream:
        writer = csv.writer(stream,lineterminator='\n')
        writer.writerow(['seed','dry','pulse','day','control','mean','ratio','map_error',
                         'sd','soil','surface','water_residual','plant_residual'])
        for t in range(1, max(DURATIONS)+HORIZON+1):
            control.run(1)
            if t <= max(DURATIONS):
                dry.run(1)
            ref = control.fields[2]
            for duration, pulse in ARMS:
                since = t-duration
                if not 0 <= since <= HORIZON:
                    continue
                if since == 0:
                    w = dry.branch(rain=1.1)
                    active[duration,pulse] = w
                    if pulse:
                        restore(w)
                else:
                    w = active[duration,pulse].run(1)
                p = w.fields[2]
                row = w.history[-1]
                writer.writerow([seed,duration,int(pulse),since,ref.mean(),p.mean(),
                                 p.mean()/ref.mean(),np.abs(p-ref).mean()/ref.mean(),
                                 p.std(),w.fields[1].mean(),w.fields[0].mean(),
                                 row['water_error'],row['plant_error']])
            if t%100 == 0:
                stream.flush()
                print(seed,t,round(time.monotonic()-start),flush=True)
    output.with_suffix('.part').replace(output)


if __name__ == '__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(int(sys.argv[1]) if len(sys.argv)>1 else 4) as pool:
        list(pool.map(trial,range(10)))

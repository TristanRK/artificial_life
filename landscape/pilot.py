"""Run one paired year of L01 and store selected snapshots."""
import sys
import time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from . import World


def spectrum(p,h):
    if p.std()<1e-10:
        return None,None
    n = len(p)
    k = np.fft.fftfreq(n)*n
    bins = np.rint(np.hypot(k[:,None],k)).astype(int)
    power = abs(np.fft.fft2(p-p.mean()))**2
    radial = np.bincount(bins.ravel(),weights=power.ravel())
    radial[0] = 0
    return n*h/int(radial.argmax()),radial[7:11].sum()/radial.sum()


def run(name):
    start = time.perf_counter()
    world = World(seed=0).branch(feedback=name in ('full','local'),
                                 surface=100 if name in ('full','fixed') else 0)
    for day in (0,30,60,100,150,200,250,300,365):
        world.run(day-world.day)
        world.save(folder/f'{name}-{day}.npz')
    print(name,world.fields[2].std(),spectrum(world.fields[2],2),
          time.perf_counter()-start,flush=True)


if __name__=='__main__':
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(run,['full','local','fixed','neither']))

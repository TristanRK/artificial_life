"""Reconnection across shifted strips, from an explicitly cleared bridge."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product
import numpy as np
from .corridor_trials import SHAPE, Trial, write


def average(field,block):
    h,w = SHAPE
    blocks = field.reshape(h//block,block,w//block,block).mean(axis=(1,3))
    return blocks.repeat(block,0).repeat(block,1).ravel()


def run(job):
    width,offset,block,seed = job
    trial = Trial(width,seed,offset=offset)
    p = trial.p
    p.litter[trial.strip] = p.mass()[trial.strip]
    for pool in (p.shoot,p.reserve,p.developing,p.buds,p.area):
        pool[trial.strip] = 0
    trial.full = average(trial.full,block)
    return dict(width=width,offset=offset,block=block,seed=seed,**trial.recover(1200))


if __name__=='__main__':
    jobs = product((1,2,4),(-2,-1,0,1),(1,2,4),range(3))
    with ProcessPoolExecutor(3) as pool:
        write('corridor_alignment.csv',list(pool.map(run,jobs)))

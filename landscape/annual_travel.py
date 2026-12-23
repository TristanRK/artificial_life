"""Paired annual outcomes with and without protected travel energy."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product

from .annual_grazing import run
from .spatial_check import write


def scenario(task):
    n,weather,buffer = task
    return run((n,weather),buffer_mj=buffer,travel_metrics=True)


if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:
        tasks = product((12,24),range(6),(0.,.05))
        write('annual_travel.csv',[r for rows in pool.map(scenario,tasks) for r in rows])

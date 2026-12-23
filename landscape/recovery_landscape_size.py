"""Seasonal recovery at fixed counts and fixed grazing densities."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product

from .seasonal_recovery import scenario
from .spatial_check import write


def run(task):
    n,entry,weather = task
    counts = (1,4) if n==12 else (1,4,16)
    return [dict(n=n,**r) for r in scenario(weather,entry,individual=True,n=n,
                                          counts=counts,boosts=(0,20))]


if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:
        tasks = product((12,24),(60,300),range(6))
        write('recovery_landscape_size.csv',[row for rows in pool.map(run,tasks) for row in rows])

import sys
import time
import numpy as np
from numba import njit, prange, set_num_threads


@njit(parallel=True)
def trial(n, animals, water, out):
    size = n*n
    steps = max(4, 4000000//size)
    for idx in prange(size):
        i = np.int64(idx)
        up = (i+size-n)%size
        down = (i+n)%size
        soil = i%3+1
        total = 0
        for t in range(steps):
            wet = (6*water[i]+water[up]+water[down])//8+min(soil*3,t%13)
            available = max(0,wet-3)
            nutrient = i%23+1
            growth = min(available//4,nutrient)
            value = available-growth+17*growth+31*(nutrient-growth)
            if not animals:
                total += value
                continue
            species = i%5
            age = (i+t)%120
            radius = species%3+1
            target = (i+radius*n)%size
            velocity = 1 if water[target]>water[i] else -1
            position = (i+velocity*n+size)%size
            energy = i%80+min(growth,species+2)-species-1
            if energy>0 and age<115:
                fertile = age>20 and energy>55
                total += position+energy*13+fertile*97+value
        out[i] = total


if __name__ == '__main__':
    n, threads, animals = map(int, sys.argv[1:])
    set_num_threads(threads)
    i = np.arange(n*n)
    water = (i*7919+i%13)%101
    out = np.empty_like(i)
    weights = i%29+1
    for _ in range(6):
        start = time.perf_counter()
        trial(n, bool(animals), water, out)
        print(time.perf_counter()-start, weights @ out)

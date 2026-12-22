"""Opt-in biomass-supported reserve and bud targets."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from .rarity import HABITATS, run
from .spatial_check import write


def challenge(job):
    return run(job, support_density=150.)


if __name__ == '__main__':
    with ProcessPoolExecutor(4) as pool:
        trials = pool.map(challenge, product(HABITATS, range(2)))
        write('scaled_introductions.csv', [r for trial in trials for r in trial])

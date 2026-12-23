"""Matched diagnosis of forage recovery in the second rainy season."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product

import numpy as np

from .annual_grazing import ENTRY_DAY
from .foraging import CELL_M, Movement, destinations
from .grazing import Grazer, GrazingTrial, Physiology
from .integrated import Integrated
from .spatial_check import write

RAIN_START = 365
RAIN_END = 545


def edible(world, residual):
    return np.maximum(0.,world.plants[0].sum(axis=0)-residual)*CELL_M**2/1000


def access(trial, supply):
    """Separate local supply from the additional limit imposed by travel energy."""
    geometric = affordable = 0
    for animal in trial.animals:
        need = animal.traits.maintenance_mj/animal.traits.yield_mj
        options = destinations(animal.row,animal.col,trial.movement.travel_m,supply.shape)
        rich = [(r,c,d) for r,c,d in options if supply[r,c]>=need]
        geometric += bool(rich)
        available = animal.reserve_mj+animal.tissue_mj
        cost = animal.mass_kg*trial.movement.cost_per_kg_m
        affordable += any(d*cost<=available for _,_,d in rich)
    return geometric,affordable


def run(task):
    n,weather = task
    traits = Physiology(tissue_fraction=.1)
    need = traits.maintenance_mj/traits.yield_mj
    world = Integrated(n=n,strategies=('fast','saver'),movement='both')
    world.configure(dict(weather='seasonal',climate_seed=weather))
    world.run(ENTRY_DAY)
    never_grazed = world.branch().run(RAIN_START-ENTRY_DAY)
    reference = []
    for day in range(RAIN_START,RAIN_END):
        supply = edible(never_grazed,10.)
        reference.append((supply.sum(),np.count_nonzero(supply>=need)))
        never_grazed.run(1)
    rows = []
    for seed,count in product(range(2),(1,4)):
        cells = np.random.default_rng(200+seed).choice(n*n,12,replace=False)
        animals = [Grazer(str(i),*divmod(int(cell),n),reserve_mj=traits.capacity_mj,
                          traits=traits) for i,cell in enumerate(cells[:count])]
        trial = GrazingTrial(world.branch(),animals,movement=Movement('directed'),seed=100+seed)
        trial.run(RAIN_START-ENTRY_DAY)
        released = trial.world.branch()
        for day,(reference_mass,reference_cells) in enumerate(reference,RAIN_START):
            supply = edible(trial.world,trial.residual)
            release_supply = edible(released,trial.residual)
            geometric,affordable = access(trial,supply)
            trial.run(1)
            fed = sum(r['assimilated_mj']>=traits.maintenance_mj for r in trial.history[-count:])
            rows.append(dict(n=n,weather=weather,seed=seed,count=count,day=day,
                             untouched_kg=reference_mass,released_kg=release_supply.sum(),
                             grazed_kg=supply.sum(),untouched_cells=reference_cells,
                             released_cells=np.count_nonzero(release_supply>=need),
                             grazed_cells=np.count_nonzero(supply>=need),
                             within_range=geometric,affordable=affordable,
                             ate_maintenance=fed))
            released.run(1)
    return rows


if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:
        tasks = product((12,24),range(6))
        write('returning_rains.csv',[r for rows in pool.map(run,tasks) for r in rows])

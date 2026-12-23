"""Matched hunger, quality and locomotion-reserve controls."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product
import numpy as np
from .foraging import Movement
from .grazing import Grazer, GrazingTrial
from .integrated import Integrated
from .spatial_check import write

RULES = {
    'directed': Movement('directed'),
    'directed_buffer': Movement('directed',travel_buffer_mj=.05),
    'adaptive': Movement('adaptive'),
    'buffer': Movement('adaptive',travel_buffer_mj=.05),
    'quality_directed': Movement('directed',quality=.1),
    'quality_adaptive': Movement('adaptive',quality=.1),
    'quality_buffer': Movement('adaptive',quality=.1,travel_buffer_mj=.05),
}


def scenario(weather):
    base = Integrated(n=12,strategies=('fast','saver'),movement='both')
    base.configure(dict(weather='seasonal',climate_seed=weather))
    base.run(120)
    rows = []
    for seed,count in product(range(4),(1,4,12)):
        cells = np.random.default_rng(200+seed).choice(144,12,replace=False)
        animals = [Grazer(str(i),*divmod(int(cell),12)) for i,cell in enumerate(cells[:count])]
        for treatment,rule in RULES.items():
            t = GrazingTrial(base.branch(),animals,movement=rule,seed=seed+100)
            for day in range(1,31):
                t.run(1)
                records = t.history[-count:]
                def mean(key):
                    return sum(r[key] for r in records)/count
                rows.append(dict(weather=weather,seed=seed,count=count,treatment=treatment,
                                 day=day,intake_kg=mean('intake_kg'),fast_kg=mean('fast_kg'),
                                 energy_mj=mean('assimilated_mj'),reserve_mj=mean('reserve_mj'),
                                 travel_mj=mean('travel_mj'),distance_m=mean('distance_m'),
                                 hunger=mean('hunger'),rest=mean('resting'),search=mean('explored'),
                                 unmet_mj=mean('unmet_mj'),
                                 deficient=sum(r['unmet_mj']>1e-8 for r in records)/count,
                                 depleted=sum(r['reserve_mj']<=1e-10 for r in records)/count,
                                 water_error=t.world.residual()))
    return rows


if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:
        write('hunger.csv',[r for rows in pool.map(scenario,range(6)) for r in rows])

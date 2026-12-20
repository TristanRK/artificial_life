"""Paired rainfall experiments with explicit observation windows."""
import csv
from pathlib import Path
import numpy as np
from . import Config,World

OUT = Path('runs')
PILOT = Path(__file__).parent.parent/'lab/reference.npz'


def recovery():
    # Use the same initial state and an undisturbed, same-date comparison.
    source = World.load(PILOT)
    rows = []
    for duration in (0,7,30,60):
        w = source.branch()
        w.schedule.update(dict.fromkeys(range(w.day,w.day+duration),0.))
        for t in range(426):
            if t:
                w.run(1)
            p = w.fields[2]
            if not duration:
                np.save(OUT/f'control-{t}.npy',p)
            control = np.load(OUT/f'control-{t}.npy')
            rows.append(dict(duration=duration,t=t,mean=p.mean(),sd=p.std(),
                             ratio=p.mean()/control.mean(),
                             map_error=np.abs(p-control).mean()/control.mean(),
                             water_error=w.history[-1]['water_error'],
                             plant_error=w.history[-1]['plant_error']))
        print('dry days',duration,'end',rows[-1],flush=True)
    store('recovery',rows)


def histories():
    rows = []
    for seed in range(3):
        start = World(Config(n=25),seed=seed)
        # Equal zero-mean perturbations seed both histories at the switch.
        noise = start.fields[2]-4
        for origin in (1.1,1.6):
            parent = start.branch(rain=origin).run(500)
            for rain in (.85,1.1,1.3):
                fields = parent.fields.copy()
                fields[2] *= 1+noise/4
                fields[2] *= parent.fields[2].mean()/fields[2].mean()
                w = World(Config(n=25,rain=rain),seed,fields)
                for t in (0,100,365,1000,1700,2000):
                    w.run(t-w.day)
                    p = w.fields[2]
                    rows.append(dict(seed=seed,origin=origin,rain=rain,t=t,
                                     mean=p.mean(),sd=p.std(),
                                     water_error=w.history[-1]['water_error'] if t else 0,
                                     plant_error=w.history[-1]['plant_error'] if t else 0))
                print(rows[-1],flush=True)
    store('histories',rows)


def store(name,rows):
    with (OUT/f'{name}.csv').open('w') as file:
        writer = csv.DictWriter(file,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__=='__main__':
    OUT.mkdir(exist_ok=True)
    histories()
    recovery()

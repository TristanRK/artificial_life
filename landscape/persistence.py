"""L01 paired persistence and refinement runs. Resume completed trajectories."""
import csv
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
import time
import numpy as np
from . import Config, World
from .pilot import spectrum

ARMS = ('full','fixed','local','neither')
ROOT = Path('runs/L01')
GRIDS = {'base': Config(), 'half': Config(steps=256),
         'fine': Config(n=400,h=1,steps=512), 'wide': Config(n=400)}


def trial(job):
    grid,seed,arm = job
    folder = ROOT/f'{grid}-{seed}-{arm}'
    folder.mkdir(parents=True,exist_ok=True)
    done = folder/'summary.json'
    if done.exists():
        return json.loads(done.read_text())
    start = time.monotonic()
    cfg = GRIDS[grid]
    initial = World(cfg=Config(n=400 if grid=='wide' else 200),seed=seed).fields
    if grid=='fine':
        initial = initial.repeat(2,1).repeat(2,2)
    w = World(cfg,seed,initial).branch(feedback=arm in ('full','local'),
                                        surface=100 if arm in ('full','fixed') else 0)
    end = 3000 if grid=='base' else 365
    metrics = {}
    for day in sorted({0,365,*range(100,end+1,100)}):
        w.run(day-w.day)
        np.save(folder/f'{day}.npy',w.fields)
        p = w.fields[2]
        spacing,power = spectrum(p,cfg.h)
        metrics[str(day)] = dict(mean=p.mean(),sd=p.std(),spacing=spacing,band=power)
        if day==365:
            print(job,'365',metrics['365'],flush=True)
    with (folder/'daily.csv').open('w') as file:
        writer = csv.DictWriter(file,fieldnames=list(w.history[0]))
        writer.writeheader()
        writer.writerows(w.history)
    result = dict(grid=grid,seed=seed,arm=arm,metrics=metrics,
                  final_sd=np.mean([r['sd'] for r in w.history[-300:]]),
                  final_mean=np.mean([r['P'] for r in w.history[-300:]]),
                  errors={k:max(abs(r[k]) for r in w.history) for k in
                          ('water_error','plant_error','step_water_error','step_plant_error')},
                  seconds=time.monotonic()-start)
    temp = folder/'summary.tmp'
    temp.write_text(json.dumps(result))
    temp.replace(done)
    print(job,'finished',round(result['seconds'],1),flush=True)
    return result


if __name__=='__main__':
    jobs = [('base',s,a) for s in range(10) for a in ARMS]
    jobs += [(g,0,a) for g in ('half','fine','wide') for a in ARMS]
    with ThreadPoolExecutor(int(sys.argv[1]) if len(sys.argv)>1 else 4) as pool:
        list(pool.map(trial,jobs))

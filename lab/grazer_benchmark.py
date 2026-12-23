"""Measure simulation, frames, and checkpoints for paired grazer workloads."""
import argparse
import cProfile
import pstats
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter
from unittest.mock import patch

import numpy as np

from landscape.grazing import Grazer, Physiology
from landscape.spatial_check import write
from .ecosystem import EcosystemLab, pack_frame


def workload(n,count,days,folder):
    with patch('lab.ecosystem.SAVES',folder):
        lab = EcosystemLab()
        lab.reset(0,n,120)
        traits = Physiology(tissue_fraction=.1)
        cells = np.random.default_rng(71).choice(n*n,count,replace=False)
        lab.active_trial.animals = [
            Grazer(str(i),*divmod(int(cell),n),traits.capacity_mj,traits)
            for i,cell in enumerate(cells)
        ]
        started = perf_counter()
        lab.active_trial.run(days)
        lab.control.run(days)
        stepped = perf_counter()
        frame = lab.frame()
        framed = perf_counter()
        payload = pack_frame(frame)
        packed = perf_counter()
        name = lab.save()
        saved = perf_counter()
        lab.load(name)
        loaded = perf_counter()
        if frame['active'] != lab.frame()['active']:
            raise RuntimeError('Checkpoint changed the active snapshot')
        return dict(step_ms=(stepped-started)*1000,frame_ms=(framed-stepped)*1000,
                    pack_ms=(packed-framed)*1000,save_ms=(saved-packed)*1000,
                    load_ms=(loaded-saved)*1000,frame_bytes=len(payload),
                    checkpoint_bytes=(folder/(name+'.zip')).stat().st_size,
                    animal_days=len(lab.active_trial.history))


def benchmark():
    for n,count,days in ((12,4,30),(24,16,365),(48,16,730),(48,64,730)):
        samples = []
        for _ in range(3):
            with TemporaryDirectory() as tmp:
                samples.append(workload(n,count,days,Path(tmp)))
        yield dict(n=n,count=count,days=days,
                   **{key: median(s[key] for s in samples) for key in samples[0]})


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output',default='grazer_benchmark.csv')
    parser.add_argument('--profile',action='store_true')
    parser.add_argument("--memory",action="store_true")
    args = parser.parse_args()
    if args.memory:
        import tracemalloc
        for days in (30,365):
            with TemporaryDirectory() as tmp:
                tracemalloc.start()
                workload(48,64,days,Path(tmp))
                _,peak = tracemalloc.get_traced_memory()
                tracemalloc.stop()
                print(f'{days} days: {peak/1024**2:.1f} MiB peak traced Python allocations')
    elif args.profile:
        with TemporaryDirectory() as tmp:
            profiler = cProfile.Profile()
            profiler.runcall(workload,48,64,365,Path(tmp))
            pstats.Stats(profiler).strip_dirs().sort_stats('cumulative').print_stats(25)
    else:
        write(args.output,list(benchmark()))

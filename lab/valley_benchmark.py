"""Run python3 -m lab.valley_benchmark with the native solver built."""
import json
from time import perf_counter
import numpy as np
from .valley import Plot


def benchmark(n):
    plots = [Plot(mode, 0, 0, n) for mode in ('patch','flat')]
    times = []
    for days in [30]*12+[5]:
        start = perf_counter()
        for plot in plots:
            plot.advance(days)
        json.dumps([p.frame() for p in plots], allow_nan=False)
        times.append(perf_counter()-start)
    residual = max(abs(p.world.residual()) for p in plots)
    print(f'{n} × {n} paired year {sum(times):.3f} s, '
          f'median batch {1000*np.median(times):.1f} ms, '
          f'max {1000*max(times):.1f} ms, residual {residual:.2g} mm')


if __name__ == '__main__':
    for size in (6,12,24):
        benchmark(size)

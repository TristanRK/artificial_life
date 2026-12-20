"""H04b.5 experiments. Run python3 -m landscape.storm_check."""
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from .hydrology import Catchment, PROFILES, Sheet
from .spatial_check import OUT, WIDTH, valley, write
from .storm import Storm, infiltrate


def event(job):
    terrain, n, hours, interval = job
    w = valley(n) if terrain == 'smooth' else Catchment(n=n)
    w.configure(dict(weather='manual', rain=0))
    graph = []
    cfg = Sheet(cell_m=WIDTH/n)
    storm = Storm(int(hours*3600), interval=interval)
    w.step(20, sheet=cfg, storm=storm, record=graph)
    day = w.history[-1]
    result = dict(terrain=terrain, n=n, hours=hours, interval=interval,
                  intensity=day['intensity_mm_h'], infiltration=day['entry'],
                  export=day['export'], ponded=day['ponded'], peak=day['peak_mm_h'],
                  residual=w.residual(), next_day_ponded='')
    if abs(w.residual()) > 1e-7:
        raise ArithmeticError('Catchment imbalance')
    if terrain=='smooth' and n==24 and interval==60:
        write(f'storm_{hours}h.csv', graph)
    if terrain=='irregular':
        w.step(sheet=cfg, storm=storm)
        result['next_day_ponded'] = w.surface.mean()
    return result


def runon(interval):
    w = valley(24)
    rain = np.zeros_like(w.z)
    rain[:8] = 20.
    depth, entry, _, export, _ = infiltrate(
        w.z, w.surface, rain, PROFILES[w.soil,2], 'south', 0.,
        Sheet(cell_m=4), Storm(3600, interval=interval))
    return dict(interval=interval, rain=rain.mean(), upstream=entry[:8].mean(),
                downstream=entry[8:].mean(), ponded=depth.mean(), export=export,
                residual=rain.mean()-entry.mean()-depth.mean()-export)


def season(job):
    hours, seed, scale = job
    w = valley(12, seed)
    storm = Storm(hours*3600, entry_scale=scale)
    rows = []
    for year in range(1,4):
        for _ in range(365):
            w.step(sheet=Sheet(cell_m=8), storm=storm)
            if abs(w.residual())>1e-7:
                raise ArithmeticError('Seasonal imbalance')
        daily = w.history[-365:]
        rows.append(dict(hours=hours, seed=seed, year=year, scale=scale,
                         rain=sum(r['rain'] for r in daily),
                         export=sum(r['export'] for r in daily),
                         infiltration=sum(r['entry'] for r in daily),
                         uptake=sum(r['uptake'] for r in daily),
                         peak_shoots=max(r['shoots'] for r in daily), residual=w.residual()))
    return rows


def main():
    jobs = [('smooth', n, h, dt) for n in (12,24,48)
            for h in (1, 12) for dt in (300,60,15)]
    jobs += [('irregular',24,h,60) for h in (1,12)]
    with ProcessPoolExecutor(max_workers=3) as pool:
        write('storm_events.csv', list(pool.map(event, jobs)))
        write('storm_runon.csv', [runon(dt) for dt in (300,60,15)])
        jobs = [(h,s,k) for k in (1,4,12) for s in range(3) for h in (1,12)]
        write('storm_seasons.csv', [r for result in pool.map(season, jobs) for r in result])


if __name__ == '__main__':
    main()

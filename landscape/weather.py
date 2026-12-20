"""H03 synthetic forcing or repeated October–September observations."""
import csv
from datetime import date, timedelta
from functools import lru_cache
import io
import math
import numpy as np

DEFAULTS = dict(annual=500., events=35, wet_days=180, climate_seed=0,
                temperature=22., amplitude=6., base_demand=3.)
LIMITS = dict(annual=(0,3000), events=(1,365), wet_days=(1,365),
              climate_seed=(0,999999), temperature=(-10,45),
              amplitude=(0,20), base_demand=(0,15))
FIRST = date(2000,10,1)


def calendar(day):
    return f'Year {day//365+1} · {(FIRST+timedelta(days=int(day%365))).strftime("%d %b")}'


def parse_csv(text):
    """Require one complete, ordered non-leap model year. Never fill gaps."""
    if not isinstance(text,str) or len(text)>100000:
        raise ValueError('Choose a weather CSV under 100 kB')
    rows = csv.reader(io.StringIO(text.lstrip('\ufeff')))
    if next(rows,None)!=['day','rain_mm','demand_mm','temp_c']:
        raise ValueError('Expected day,rain_mm,demand_mm,temp_c')
    values = []
    for day,row in enumerate(rows,1):
        try:
            index,rain,demand,temp = map(float,row)
        except ValueError:
            raise ValueError(f'Invalid weather row for day {day}') from None
        if not (index==day and 0<=rain<=1000 and 0<=demand<=50 and -80<=temp<=70):
            raise ValueError(f'Invalid day or weather value on day {day}')
        values.append([rain,demand,temp])
    if len(values)!=365:
        raise ValueError('Expected 365 daily rows beginning 1 October')
    return values


@lru_cache(maxsize=64)
def storms(seed,year,events,wet_days):
    # Draw once per model year independently of terrain and brush operations.
    rng = np.random.Generator(np.random.PCG64([seed,year]))
    dates = rng.choice(wet_days,events,replace=False)
    weights = rng.gamma(2.,1.,events)
    rain = np.zeros(365)
    rain[dates] = weights/weights.sum()
    return tuple(map(float,rain))


def forcing(w, day):
    year,d = divmod(day,365)
    s = w.settings
    mode = s['weather']
    demand = s['demand']
    temp = None
    if mode=='csv':
        rain,demand,temp = w.imported[d]
    elif mode=='seasonal':
        rain = s['annual']*storms(s['climate_seed'],year,s['events'],s['wet_days'])[d]
        temp = s['temperature']+s['amplitude']*math.cos(2*math.pi*(d-90)/365)
        # Explicit scenario rule, not a meteorological ET estimate.
        demand = max(0., s['base_demand']*(1+(temp-22)/18))
    elif mode=='manual':
        rain = s['rain']
    else:
        count = 50 if mode=='frequent' else 25
        rain = 500/count if d in event_days(count) else 0.
    effective = 0. if day<w.dry_until else rain
    return effective,demand,temp,rain


@lru_cache(maxsize=2)
def event_days(count):
    return frozenset(180*j//count for j in range(count))

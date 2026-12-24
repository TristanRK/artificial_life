"""H02. Isolated finite water columns with synchronous overland routing."""
import ctypes as ct
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import numpy as np
from . import plants
from .weather import DEFAULTS, LIMITS, forcing

GRID = np.ctypeslib.ndpointer(np.float64, ndim=2, flags=('C_CONTIGUOUS','ALIGNED'))
_route = ct.CDLL(str(Path(__file__).with_name('routing.so'))).route
_route.argtypes = [ct.c_int,ct.c_int,ct.c_int,ct.c_double,GRID,GRID,GRID]
_route.restype = ct.c_double
# H01 available storage in 0–20 cm, 20–100 cm, entry per day, in mm.
PROFILES = np.array([[18.,72.,25.],[34.,136.,15.],[24.,96.,10.]])
BOUNDARIES = ('closed','south','column')
TERRAINS = ('valley','basin','slope','flat')


@dataclass(frozen=True)
class Sheet:
    cell_m: float = 4.
    roughness: float = .1
    seconds: float = 86400.
    max_dt: float = 86400.
    safety: float = .4
    relaxation: float = 0.

    def __post_init__(self):
        if not (0 <= self.relaxation <= .001 and 0 < self.safety <= .5 and .01 <= self.cell_m <= 10000
                and .001 <= self.roughness <= 10 and 0 < self.seconds <= 86400
                and 0 < self.max_dt <= 86400):
            raise ValueError('Invalid sheet flow settings')


@lru_cache(maxsize=1)
def _sheet():
    fn = ct.CDLL(str(Path(__file__).with_name('sheet.so'))).sheet
    fn.argtypes = [ct.c_int]*2 + [ct.c_double]*7 + [GRID]*3
    fn.restype = ct.c_double
    return fn


def route(z, depth, boundary='closed', stage=0., steps=96, *, sheet=None):
    z = np.require(z,dtype=float,requirements=['C','A'])
    water = np.array(depth,dtype=float,order='C',copy=True)
    if (z.ndim != 2 or not 1<=len(z)<=4096 or z.shape!=(len(z),len(z))
            or water.shape!=z.shape or not np.isfinite(z).all()
            or not np.isfinite(water).all() or water.min()<0
            or not np.isfinite(stage) or type(steps) is not int or not 48<=steps<=4096
            or boundary not in BOUNDARIES):
        raise ValueError('Invalid routing input')
    flow = np.zeros_like(water)
    if boundary=='column':
        return np.zeros_like(water), flow, water.mean()
    if sheet is None:
        exported = _route(len(z),steps,int(boundary=='south'),stage,z,water,flow)
    else:
        exported = _sheet()(len(z), int(boundary=='south'), stage, sheet.cell_m,
                            sheet.roughness, sheet.seconds, sheet.max_dt, sheet.safety, sheet.relaxation,
                            z, water, flow)
        if not exported >= 0 or not np.isfinite(water).all() or water.min() < 0:
            raise ArithmeticError('Sheet flow failed to advance within stability limits')
    return water,flow,exported/water.size


def terrain(n, kind, seed):
    if kind not in TERRAINS:
        raise ValueError('Unknown terrain')
    rng = np.random.default_rng(seed)
    y,x = np.mgrid[0:1:complex(n),0:1:complex(n)]
    def hills():
        return sum(a*np.sin(x*fx+y*fy+phase) for fx,fy,phase,a in
                   rng.uniform([-22,-22,0,.1],[22,22,6.28,.6],(9,4)))
    ridge = hills()
    channel = x-.5-.12*np.sin(8*y+seed)
    if kind=='valley':
        z = 6*(1-y)+np.abs(channel)*(14+ridge*3)+.25*ridge
    elif kind=='basin':
        z = 26*((x-.5)**2+(y-.5)**2)+ridge*.65
    elif kind=='slope':
        z = 8*(1-y)
    else:
        z = np.zeros_like(x)
    soils = np.digitize(hills(),[-.45,.45]).astype(np.uint8)
    return z,soils


class Catchment:
    density_model = False

    def __init__(self, kind='valley', seed=0, n=128, soil='mixed'):
        if type(seed) is not int or not 0<=seed<=999999:
            raise ValueError('Seed must be an integer from 0 to 999999')
        self.seed,self.kind = seed,kind
        self.z,self.soil = terrain(n,kind,seed)
        if soil!='mixed':
            if soil not in (0,1,2):
                raise ValueError('Invalid soil')
            self.soil.fill(soil)
        self.surface = np.zeros_like(self.z)
        self.upper,self.lower = np.moveaxis(PROFILES[self.soil]/2,-1,0)[:2].copy()
        self.flow = np.zeros_like(self.z)
        self.entry = self.flow.copy()
        self.recharge = self.flow.copy()
        self.drain = self.flow.copy()
        self.plants = None
        self.day = 0
        self.settings = dict(boundary='south',stage=0.,rain=0.,demand=3.,share=.8,
                             weather='manual', **DEFAULTS)
        self.dry_until = 0
        self.imported = None
        self.ledger = dict(initial=self.storage(),added=0.,rain=0.,export=0.,
                           drainage=0.,evaporation=0.,uptake=0.)
        self.history = []

    def storage(self):
        return float((self.surface+self.upper+self.lower).mean())

    def residual(self):
        b = self.ledger
        return (self.storage()-b['initial']-b['rain']-b['added']+b['export']
                +b['drainage']+b['evaporation']+b['uptake'])

    def configure(self, changes):
        for k,v in changes.items():
            if k=='boundary' and v in BOUNDARIES:
                continue
            if k=='weather' and v in ('manual','frequent','intense','seasonal','csv'):
                if v=='csv' and not self.imported:
                    raise ValueError('Import a climate CSV first')
                continue
            if k in ('events','wet_days','climate_seed') and type(v) is not int:
                raise ValueError('Use whole days, events and seed')
            limits = dict(**LIMITS,rain=(0,100),stage=(-10,20),share=(0,1),demand=(0,10))
            if k not in limits or not limits[k][0]<=v<=limits[k][1]:
                raise ValueError('Invalid setting')
        proposed = {**self.settings,**changes}
        if proposed['events']>proposed['wet_days']:
            raise ValueError('Events cannot exceed wet-season days')
        self.settings.update(changes)

    def rainfall(self):
        return forcing(self,self.day)[0]

    def step(self, pulse=0., steps=96, *, rules=plants.DEFAULT, plant_steps=1, routes=1, sheet=None, storm=None, record=None,
             physics=None, strategy=None, budget=None, deep_shade=True,
             deep_uptake=True, water_observer=None):
        if self.density_model and self.plants is not None and (
                plant_steps != 1 or rules is not plants.DEFAULT or strategy is not None
                or budget is not None or not deep_shade or not deep_uptake or water_observer is not None):
            raise ValueError('H04 plant overrides do not apply to the daily density model')
        columns = None
        if physics is not None:
            if storm is None:
                raise ValueError('Soil physics requires timed surface routing')
            columns = physics.columns(self)
        if record is not None and storm is None:
            raise ValueError("A hydrograph requires a timed storm")
        if storm is not None and sheet is None:
            raise ValueError("Specify physical grid settings for timed storms")
        if sheet is not None and routes != 1:
            raise ValueError("Use sheet duration instead of repeated routing")
        if plant_steps not in (1, 2, 4, 8) or routes not in (1, 2, 4):
            raise ValueError("Invalid substeps")
        if not 0<=pulse<=100:
            raise ValueError('Invalid storm')
        s = self.settings
        effective,demand,temp,scheduled = forcing(self,self.day)
        rain = effective+pulse
        old = self.storage()
        cap1,cap2,limit = np.moveaxis(PROFILES[self.soil],-1,0)
        wet = self.surface+rain
        if self.plants is not None:
            canopy = plants.cover(self.plants)
            limit = limit * (1 + rules.entry_feedback * canopy)
        if storm is None:
            entry = np.minimum(wet,limit)
        else:
            from .storm import infiltrate
            surface, entry, flow, export, peak = infiltrate(
                self.z, self.surface, rain, limit, s['boundary'], s['stage'], sheet, storm, record,
                columns=columns)
        if columns is None:
            u = self.upper+entry
            recharge = np.maximum(0,u-cap1)
            u = np.minimum(u,cap1)
            v = self.lower+recharge
            drain = np.maximum(0,v-cap2)
            v = np.minimum(v,cap2)
        else:
            u, v = columns.upper, columns.lower
            recharge, drain = columns.recharge, columns.drain
        metrics = {}
        next_plants = None
        if self.plants is None:
            evap = np.minimum(u,.3*demand)
            top = np.minimum(u-evap,.7*demand*s['share'])
            bottom = np.minimum(v,.7*demand*(1-s['share']))
            u -= evap
            u -= top
            v -= bottom
        elif self.density_model:
            from .density import advance
            next_plants, evap, top, bottom, metrics = advance(
                self.plants, u, v, demand, canopy, self.strategies,
                growth_scale=getattr(self, 'shoot_growth', 1.),
                demand_scale=getattr(self, 'demand_scale', 1.),
                stress_scale=getattr(self, 'stress_scale', 1.),
                storage_scale=getattr(self, 'storage_scale', 1.))
            u -= evap
            u -= top
            v -= bottom
        else:
            next_plants = self.plants
            for i in range(plant_steps):
                if i:
                    canopy = plants.cover(next_plants)
                next_plants, e, t, b, daily = plants.advance(
                    next_plants, u, v, demand/plant_steps, canopy,
                    rules=rules, dt=1/plant_steps, stores=(cap1, cap2),
                    strategy=strategy, budget=budget, deep_shade=deep_shade,
                    deep_uptake=deep_uptake, water_observer=water_observer)
                if rules.plants_first:
                    u -= t
                    u -= e
                else:
                    u -= e
                    u -= t
                v -= b
                if i == 0:
                    evap, top, bottom, metrics = e, t, b, daily
                else:
                    evap += e
                    top += t
                    bottom += b
                    for key, value in daily.items():
                        if key == 'shoots':
                            metrics[key] = value
                        elif key == 'mass_error':
                            metrics[key] = max(metrics[key], value)
                        else:
                            metrics[key] += value
        if storm is None:
            surface,flow,export = route(self.z,wet-entry,s['boundary'],s['stage'],steps,sheet=sheet)
        else:
            metrics.update(peak_mm_h=peak, storm_seconds=storm.duration,
                           intensity_mm_h=rain*3600/storm.duration)
        for _ in range(routes-1):
            surface, more, extra = route(self.z,surface,s['boundary'],s['stage'],steps)
            flow += more
            export += extra
        flux = dict(rain=rain,export=export,drainage=drain.mean(),
                    evaporation=evap.mean(),uptake=(top+bottom).mean())
        change = (surface+u+v).mean()-old
        residual = change-rain+export+flux['drainage']+flux['evaporation']+flux['uptake']
        if not abs(residual)<1e-9 or min(surface.min(),u.min(),v.min())<0:
            raise ArithmeticError('Water budget failed')
        self.plants = next_plants
        self.surface,self.upper,self.lower = surface,u,v
        self.entry,self.flow,self.recharge,self.drain = entry,flow,recharge,drain
        for key,value in flux.items():
            self.ledger[key] += value
        self.day += 1
        self.history.append(dict(day=self.day,**metrics,**flux,entry=entry.mean(),
                                 temperature=temp,demand=demand,scheduled=scheduled,
                                 withheld=scheduled-effective,pulse=pulse,
                                 shallow=u.mean(),deep=v.mean(),
                                 unmet=demand-evap.mean()-top.mean()-bottom.mean(),
                                 recharge=recharge.mean(),storage=self.storage(),
                                 ponded=surface.mean(),residual=residual))

    def paint(self, tool, points, radius, strength):
        if (type(radius) is not int or not 1<=radius<=24 or not 1<=len(points)<=512
                or not .01<=strength<=100):
            raise ValueError('Invalid brush')
        n = len(self.z)
        weight = np.zeros_like(self.z)
        for x,y in points:
            if type(x) is not int or type(y) is not int or not (0<=x<n and 0<=y<n):
                raise ValueError('Stroke outside map')
            window = np.s_[max(0,y-radius):y+radius+1,max(0,x-radius):x+radius+1]
            yy,xx = np.ogrid[window]
            weight[window] = np.maximum(weight[window],1-((yy-y)**2+(xx-x)**2)/(radius+.5)**2)
        mask = weight>0
        if tool in ('raise','lower'):
            self.z += weight*strength*(1 if tool=='raise' else -1)
        elif tool=='water':
            self.surface[mask] += strength
            self.ledger['added'] += mask.mean()*strength
        elif tool in ('sand','silt','clay'):
            self.soil[mask] = ('sand','silt','clay').index(tool)
            # Retain available water. Displaced water fills the deeper
            # store first, then returns to the surface.
            upper,lower,_ = np.moveaxis(PROFILES[self.soil],-1,0)
            self.lower += np.maximum(0,self.upper-upper)
            self.upper = np.minimum(self.upper,upper)
            self.surface += np.maximum(0,self.lower-lower)
            self.lower = np.minimum(self.lower,lower)
        else:
            raise ValueError('Invalid tool')
        if not abs(self.residual())<1e-7:
            raise ArithmeticError('Edit balance failed')

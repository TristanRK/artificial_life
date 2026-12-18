"""Deterministic flat dryland reference model. See docs/landscape."""
import ctypes as ct
import json
from dataclasses import asdict, dataclass, replace
from pathlib import Path
import numpy as np

_vector = np.ctypeslib.ndpointer(np.float64, flags=('C_CONTIGUOUS', 'ALIGNED'))
_evolve = ct.CDLL(str(Path(__file__).with_name('engine.so'))).evolve_v2
_evolve.argtypes = [ct.c_int, ct.c_int, ct.c_double] + [_vector]*4 + [ct.c_void_p]
_evolve.restype = ct.c_int
FLUX = ('rain', 'infiltration', 'uptake', 'soil_loss', 'growth', 'mortality')
REVISION = 'dryland-euler-1'


@dataclass(frozen=True)
class Config:
    n: int = 200
    steps: int = 128
    h: float = 2.
    rain: float = 1.1
    alpha: float = .2
    bare: float = .2
    k2: float = 5.
    uptake: float = .05
    k1: float = 5.
    loss: float = .2
    conversion: float = 10.
    mortality: float = .25
    surface: float = 100.
    soil: float = .1
    spread: float = .1
    feedback: bool = True
    variation: float = 0.

    def __post_init__(self):
        if not (type(self.n) is int and 3 <= self.n <= 26000 and
                type(self.steps) is int and 0 < self.steps < 2**31):
            raise ValueError('Invalid grid or step count')
        if not all(np.isfinite(v) and v >= 0 for v in asdict(self).values()):
            raise ValueError('Nonfinite or negative parameter')
        if min(self.h,self.k1,self.k2) <= 0 or self.bare > 1 or self.variation > 1:
            raise ValueError('Invalid spacing, saturation or bare fraction')

    def rates(self, rain):
        return np.array([self.h,rain,self.alpha,self.bare,self.k2,self.uptake,
                         self.k1,self.loss,self.conversion,self.mortality,
                         self.surface,self.soil,self.spread,
                         -1 if self.feedback else 1/9], dtype=np.float64)


def integrate(fields, cfg, rain, count, pattern=None):
    """Return a new state and daily diagnostics without mutating inputs."""
    data = np.array(fields, dtype=np.float64, order='C', copy=True)
    if data.shape != (3,cfg.n,cfg.n) or not np.isfinite(data).all() or data.min()<0:
        raise ValueError('Expected three finite nonnegative square fields')
    if not np.isfinite(rain) or rain < 0 or type(count) is not int or not 0<count<=cfg.steps:
        raise ValueError('Invalid rainfall or step count')
    scratch = np.empty_like(data)
    stats = np.zeros(9)
    if pattern is not None:
        pattern = np.require(pattern,dtype=np.float64,requirements=['C','A'])
        if (pattern.shape != (cfg.n,cfg.n) or pattern.min()<0 or
                not np.isclose(pattern.mean(),1,rtol=0,atol=1e-12)):
            raise ValueError('Rain multipliers must be nonnegative with mean one')
    index = _evolve(cfg.n,count,1/cfg.steps,data,scratch,cfg.rates(rain),stats,
                    None if pattern is None else pattern.ctypes.data)
    if index < 0:
        raise ArithmeticError({-1:'Subdivision limit',-2:'Invalid state',
                               -3:'Balance failure'}[index])
    return (data,scratch)[index], stats


class World:
    def __init__(self, cfg=Config(), seed=0, fields=None):
        self.cfg = cfg
        self.weather_seed = seed
        self.rng = np.random.Generator(np.random.PCG64(seed))
        if fields is None:
            noise = self.rng.uniform(-1,1,(cfg.n,cfg.n))
            fields = np.empty((3,cfg.n,cfg.n))
            fields[0], fields[1], fields[2] = 9.9,5.,4+.04*(noise-noise.mean())
        self.fields = np.array(fields, dtype=float, copy=True)
        if self.fields.shape != (3,cfg.n,cfg.n) or not np.isfinite(self.fields).all() or self.fields.min()<0:
            raise ValueError('Invalid initial fields')
        self.initial = self.fields.mean(axis=(1,2))
        self.day = 0
        self.schedule = {}
        self.totals = np.zeros(6)
        self.history = []
        self.external = np.zeros(2)  # net surface water and plant additions

    def branch(self, **changes):
        from copy import deepcopy
        other = deepcopy(self)
        other.cfg = replace(self.cfg, **changes)
        if (other.cfg.n,other.cfg.h) != (self.cfg.n,self.cfg.h):
            raise ValueError('Branch must preserve geometry')
        return other

    def run(self, days):
        if type(days) is not int or days < 0:
            raise ValueError('Use whole nonnegative days')
        for _ in range(days):
            rain = self.schedule.get(self.day,self.cfg.rain)
            pattern = None
            if rain and self.cfg.variation:
                # Paired worlds share the same weather on the same date,
                # even after a drought or a random vegetation disturbance.
                weather = np.random.default_rng([self.weather_seed,self.day])
                index = np.arange(self.cfg.n)*10//self.cfg.n
                tiles = weather.uniform(-1,1,(10,10))
                pattern = 1+self.cfg.variation*tiles[index[:,None],index]
                pattern /= pattern.mean()
            fields,s = integrate(self.fields,self.cfg,rain,self.cfg.steps,pattern)
            totals = self.totals+s[:6]
            o,w,p = means = fields.mean(axis=(1,2))
            water = self.initial[:2].sum()+totals[0]+self.external[0]
            biomass = self.initial[2]+totals[4]+self.external[1]
            dw = o+w-water+totals[2]+totals[3]
            dp = p-biomass+totals[5]
            if not (abs(dw)<1e-8*max(1,water) and abs(dp)<1e-8*max(1,biomass)):
                raise ArithmeticError(f'Cumulative residuals {dw}, {dp}')
            self.day += 1
            self.fields, self.totals = fields,totals
            row = dict(zip(FLUX,s[:6]))
            row.update(day=self.day,water_error=dw,plant_error=dp,
                       step_water_error=s[6],step_plant_error=s[7],
                       steps=int(s[8]),sd=fields[2].std())
            for key,field,mean in zip(('O','W','P'),fields,means):
                row.update({key:mean,key+'_min':field.min(),key+'_max':field.max()})
            self.history.append(row)
        return self

    def save(self, path):
        meta = dict(weather_seed=self.weather_seed,revision=REVISION,cfg=asdict(self.cfg),day=self.day,
                    schedule=self.schedule,rng=self.rng.bit_generator.state,
                    history=self.history)
        with open(path,'wb') as f:
            np.savez_compressed(f,fields=self.fields,initial=self.initial,
                                external=self.external,totals=self.totals,meta=json.dumps(meta))

    @classmethod
    def load(cls,path):
        with np.load(path,allow_pickle=False) as data:
            meta = json.loads(str(data['meta']))
            if meta['revision'] != REVISION:
                raise ValueError('Incompatible checkpoint')
            world = cls(Config(**meta['cfg']),fields=data['fields'])
            if 'external' in data:
                world.external = data['external']
            world.initial,world.totals = data['initial'],data['totals']
        world.weather_seed = meta.get('weather_seed',0)
        world.day,world.history = meta['day'],meta['history']
        world.schedule = {int(k):v for k,v in meta['schedule'].items()}
        world.rng.bit_generator.state = meta['rng']
        return world

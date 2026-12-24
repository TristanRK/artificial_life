"""Headless 2D.3 seasonal catchment with continuous vegetation."""
from copy import deepcopy
from pathlib import Path
import json
import numpy as np
from .hydrology import Catchment, PROFILES
from . import density, recolonisation

REVISION = 'density-catchment-3'
FIELDS = ('z','soil','surface','upper','lower','flow','entry','recharge','drain','plants')


class Integrated(Catchment):
    density_model = True
    strategies = ()
    movement = 'off'
    barrier = None

    def __init__(self, *args, planted=True, strategies=('fast',), movement='off', **kwargs):
        super().__init__(*args, **kwargs)
        if movement != 'off':
            if not planted:
                raise ValueError('Movement requires vegetation')
            self.set_movement(movement)
        if planted:
            self.shoot_growth = 1.
            self.demand_scale = 1.
            self.stress_scale = 1.
            self.storage_scale = 1.
            self.strategies = tuple(strategies)
            self.plants = density.establish(self.z.shape, self.strategies)

    def set_movement(self, mode, barrier=None):
        """Optional rectangular exclusion zone (row start, stop, column start, stop)."""
        if mode not in recolonisation.MODES:
            raise ValueError('Unknown movement mode')
        if barrier is not None:
            y,yy,x,xx = barrier
            if not (all(type(i) is int for i in barrier) and 0<=y<yy<=len(self.z)
                    and 0<=x<xx<=len(self.z)):
                raise ValueError('Invalid barrier')
        self.movement = mode
        self.barrier = None if barrier is None else tuple(barrier)

    def step(self, *args, **kwargs):
        super().step(*args, **kwargs)
        if self.movement == 'off' or self.plants is None:
            return
        day = (self.day-1)%365+1
        if day>180 or day%30:
            return
        blocked = None
        if self.barrier is not None:
            y,yy,x,xx = self.barrier
            blocked = np.zeros_like(self.z,dtype=bool)
            blocked[y:yy,x:xx] = True
        cost, accepted, failed = recolonisation.pulse(
            self.plants, self.upper, self.movement, blocked)
        record = self.history[-1]
        for key, pool in zip(('shoots','reserves','dormant','litter'),self.plants):
            record[key] = pool.sum(axis=0).mean()
        for i,name in enumerate(self.strategies):
            record[name+'_shoots'] = self.plants[0,i].mean()
            record[name+'_dormant'] = self.plants[2,i].mean()
            record[name+'_invested'] = cost[i].mean()
            record[name+'_established'] = accepted[i].mean()
            record[name+'_failed'] = failed[i].mean()

    def branch(self):
        return deepcopy(self)

    def run(self, days):
        for _ in range(days):
            self.step()
        return self

    def save(self, path):
        metadata = {k:v for k,v in vars(self).items() if k not in FIELDS}
        arrays = {k:getattr(self,k) for k in FIELDS if getattr(self,k) is not None}
        with Path(path).open('wb') as f:
            np.savez_compressed(f, revision=REVISION, metadata=json.dumps(metadata,allow_nan=False),
                                **arrays)

    @classmethod
    def load(cls, path):
        with np.load(path,allow_pickle=False) as data:
            if str(data['revision']) not in (REVISION, 'density-catchment-2', 'density-catchment-1'):
                raise ValueError('Unsupported catchment checkpoint')
            meta = json.loads(str(data['metadata']))
            n = len(data['z'])
            planted = 'plants' in data
            if planted:
                if str(data['revision']) == 'density-catchment-1':
                    meta['strategies'] = ['fast']
                meta['strategies'] = tuple(meta['strategies'])
            w = cls(n=n,planted=planted,strategies=meta.get('strategies', ()))
            if 'movement' in meta:
                w.set_movement(meta['movement'],meta['barrier'])
                meta['barrier'] = w.barrier
            if planted:
                meta.setdefault('shoot_growth', 1.)
                meta.setdefault('demand_scale', 1.)
                meta.setdefault('stress_scale', 1.)
                meta.setdefault('storage_scale', 1.)
            if set(meta) != set(vars(w))-set(FIELDS):
                raise ValueError('Incomplete catchment state')
            for key in FIELDS:
                expected = getattr(w,key)
                if expected is None:
                    continue
                a = data[key]
                if (a.shape != expected.shape or a.dtype != expected.dtype
                        or not np.isfinite(a).all() or (key!='z' and a.min()<0)
                        or (key=='soil' and a.max()>=len(PROFILES))):
                    raise ValueError('Invalid checkpoint field '+key)
                setattr(w,key,a)
            vars(w).update(meta)
            w.configure(w.settings.copy())
            if w.day != len(w.history) or not abs(w.residual()) < 1e-7:
                raise ValueError('Invalid catchment history or balance')
            return w

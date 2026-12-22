"""Headless 2D.2 seasonal catchment with continuous vegetation."""
from copy import deepcopy
from pathlib import Path
import json
import numpy as np
from .hydrology import Catchment, PROFILES
from . import density

REVISION = 'density-catchment-2'
FIELDS = ('z','soil','surface','upper','lower','flow','entry','recharge','drain','plants')


class Integrated(Catchment):
    density_model = True
    strategies = ()

    def __init__(self, *args, planted=True, strategies=('fast',), **kwargs):
        super().__init__(*args, **kwargs)
        if planted:
            self.strategies = tuple(strategies)
            self.plants = density.establish(self.z.shape, self.strategies)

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
            if str(data['revision']) not in (REVISION, 'density-catchment-1'):
                raise ValueError('Unsupported catchment checkpoint')
            meta = json.loads(str(data['metadata']))
            n = len(data['z'])
            planted = 'plants' in data
            if planted:
                if str(data['revision']) == 'density-catchment-1':
                    meta['strategies'] = ['fast']
                meta['strategies'] = tuple(meta['strategies'])
            w = cls(n=n,planted=planted,strategies=meta.get('strategies', ()))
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

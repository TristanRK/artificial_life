"""Paired, bounded decade runs using the H04b.9 solver."""
from functools import lru_cache
import numpy as np
from landscape import dispersal
from landscape.dormancy import states
from landscape.variability import association, field_groups, scenario

MODES = ('flat', 'proxy', 'mild', 'patch', 'shuffle', 'wide', 'pore', 'slow', 'compact')


@lru_cache(maxsize=1)
def stats():
    return association(field_groups())


class Plot:
    def __init__(self, mode, weather, pattern, n=12, treatment=None):
        self.treatment = treatment
        self.world, self.settings = scenario(mode, weather, pattern, stats(), n)
        self.totals = {k: np.zeros((n,n)) for k in ('entry','drain','flow')}
        self.annual = []

    def advance(self, days):
        w = self.world
        for _ in range(days):
            if w.day % 365 == 0:
                for a in self.totals.values():
                    a.fill(0)
            if self.treatment:
                dispersal.step(w,self.settings,self.treatment)
            else:
                w.step(**self.settings)
            for k, a in self.totals.items():
                a += getattr(w,k)
            if w.day % 365 == 0:
                self.annual.append(self.metrics())

    def metrics(self):
        w = self.world
        a,b = w.plants[:3].sum(axis=0)
        days = w.history[((w.day-1)//365)*365:]
        return dict(**(dict(gap=dispersal.occupied(w.plants)) if self.treatment else {}), shallow=float(a.mean()), deep=float(b.mean()),
                    shallow_area=float((a>.01).mean()), deep_area=float((b>.01).mean()),
                    shared=float(((a>.01)&(b>.01)).mean()),
                    peak=float(max((r['shoots'] for r in days),default=w.plants[0].sum(axis=0).mean())),
                    **{k:float(sum(r[k] for r in days)) for k in
                       ('rain','entry','export','drainage','uptake')})

    def frame(self):
        w = self.world
        a,b = w.plants[:3].sum(axis=0)
        layers = dict(self.totals, moisture=w.upper+w.lower,
                      conductivity=self.settings['physics'].grid.conductivity_ratio,
                      shoots=w.plants[0].sum(axis=0), shallow=a, deep=b,
                      occupancy=(a>.01).astype(int)+2*(b>.01))
        for i,group in enumerate(('shallow','deep')):
            layers[group+'State'] = states(w.plants[:,i])
            for pool,values in zip(('Shoot','Reserve','Buds'),w.plants[:3,i]):
                layers[group+pool] = values
        return dict(metrics=self.metrics(), annual=self.annual,
                    layers={k:v.ravel().tolist() for k,v in layers.items()})


class ValleyLab:
    def __init__(self, mode='patch', weather=0, pattern=0, recovery=False):
        if type(recovery) is not bool:
            raise ValueError("Invalid experiment")
        if mode not in MODES or any(type(x) is not int or x not in range(3)
                                    for x in (weather,pattern)):
            raise ValueError('Unknown soil scenario or seed')
        self.config = dict(mode=mode,weather=weather,pattern=pattern,recovery=recovery)
        if recovery:
            self.plots = [Plot(mode,weather,pattern,treatment=t) for t in ('mobile','local')]
        else:
            self.plots = [Plot(m,weather,pattern) for m in (mode,'flat')]

    def frame(self):
        return dict(**self.config, day=self.plots[0].world.day,
                    plots=[p.frame() for p in self.plots])

    def handle(self, msg):
        if not isinstance(msg,dict):
            raise ValueError('Invalid request')
        if msg.get('action') == 'reset':
            self.__init__(msg['mode'],msg['weather'],msg['pattern'],msg.get('recovery',False))
        else:
            days = msg.get('days')
            if type(days) is not int or not 1 <= days <= 30:
                raise ValueError('Advance by 1 to 30 days')
            days = min(days,3650-self.plots[0].world.day)
            for p in self.plots:
                p.advance(days)
        return self.frame()

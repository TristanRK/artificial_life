"""2C.6e. Isolate environmental averaging from demographic subdivision."""
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
from dataclasses import replace
from itertools import product
import numpy as np
from .competition import FAST
from .hybrid_cycle import Patches
from .spatial_check import write

SIDE = 2.
WIDTHS = (.125, .25, .5, 1.)
MODES = ('continuous', 'cell', 'territory')
CFG = replace(FAST, unit=.02, activation=.02, support_density=150.,
              maintain_developing=True)


def field(width, territory, strip):
    """Aligned squares. Remap by overlap, pooling water within a territory."""
    x = np.indices((16,16))[1]
    water = np.where((x<2) & strip, 8., 0.)
    for side in (width, territory):
        n = int(SIDE/side)
        k = 16//n
        pooled = water.reshape(n,k,n,k).mean(axis=(1,3))
        water = pooled.repeat(k,0).repeat(k,1)
    return pooled.ravel()


class Continuous(Patches):
    """Fractional bud equivalents with deterministic mortality and activation."""
    def units(self, mass):
        return mass/self.cfg.unit, np.zeros_like(mass)

    def cleanup(self):
        # Suppress floating-point tails using a density floor independent of cell size.
        residual = self.shoot <= 1e-12*self.area
        self.litter[residual] += self.shoot[residual]
        self.shoot[residual] = 0.
        empty = residual & (self.buds == 0)
        self.litter[empty] += self.reserve[empty]
        self.reserve[empty] = self.area[empty] = 0.

    def advance(self, request, uptake, wet, canopy):
        c = self.cfg
        density = np.divide(self.shoot,self.area,out=np.zeros_like(self.area),where=self.area>0)
        growth = c.rules.efficiency*uptake*self.area*np.maximum(0,1-canopy/c.rules.capacity)
        stress = np.clip(1-uptake/np.maximum(request,1e-30),0,1)
        loss = self.shoot*(.008+c.rules.stress_loss*stress)*c.rules.mortality
        tissue = self.buds*c.unit
        supported = np.minimum(tissue, self.reserve/c.rules.maintenance)
        respiration = supported*c.rules.maintenance
        self.reserve = np.maximum(0., self.reserve-respiration)
        surviving = supported*(1-c.hazard)
        activation = np.minimum(self.reserve, surviving*c.recruit)*((density<15)&wet)
        self.reserve -= activation
        support = self.shoot/np.maximum(c.support_density,canopy)
        bank = np.minimum(c.storage*growth,np.maximum(0,50*support-self.reserve))
        remaining = surviving-activation
        invest = np.minimum(c.bud_fraction*growth,np.maximum(0,5*support-remaining))
        self.buds = (remaining+invest)/c.unit
        self.reserve += bank
        self.shoot += growth-bank-invest+2*activation-loss
        self.litter += loss+tissue-surviving
        self.cleanup()
        return growth-respiration


class Landscape:
    def __init__(self, mode, width, repeats=12):
        self.mode, self.width = mode, width
        self.side = .5 if mode=='territory' else width
        self.area = self.side**2
        self.n = int(SIDE/self.side)**2
        self.repeats = 1 if mode=='continuous' else repeats
        cls = Continuous if mode=='continuous' else Patches
        self.plants = [cls(self.n*self.repeats, 1700+i, CFG, area=self.area,
                           shoot=150*self.area*f, reserve=50*self.area*f,
                           bud_mass=5*self.area*f) for i,f in enumerate((.05,.95))]
        self.expected = [p.mass().copy() for p in self.plants]
        self.error = self.water_error = 0.

    def advance(self, days, supply):
        water = np.broadcast_to(supply,(self.repeats,self.n)).ravel()
        for _ in range(days):
            shoot = np.stack([p.shoot for p in self.plants])/self.area
            canopy = shoot.sum(axis=0)
            fraction = shoot/np.maximum(canopy,1e-30)
            demand = 3.2*(1-np.exp(-canopy/100))
            evaporation = np.minimum(water,4-demand)
            top = np.minimum(water-evaporation,.85*demand)
            bottom = np.minimum(water,.15*demand)
            upper,lower = water-evaporation-top,water-bottom
            wet = .85*upper+.15*lower>2
            uptake = fraction*(top+bottom)
            residual = 2*water-evaporation-upper-lower-uptake.sum(axis=0)
            self.water_error = max(self.water_error,abs(residual).max()*self.area)
            for i,p in enumerate(self.plants):
                request = fraction[i]*demand
                if self.mode=='continuous':
                    net = p.advance(request,uptake[i],wet,canopy)
                else:
                    flux = (request,uptake[i],fraction[i]*evaporation,wet,canopy)
                    f = p.step(water,water,community=flux)
                    net = f['growth']-f['respiration']
                self.expected[i] += net
                self.error = max(self.error, abs(p.mass()-self.expected[i]).max())
            if self.water_error>1e-9 or self.error>1e-7:
                raise ArithmeticError('Local budget failed')

    def census(self, phase):
        a,b = self.plants
        for k in range(self.repeats):
            s = slice(k*self.n,(k+1)*self.n)
            yield dict(mode=self.mode, grid_m=self.width, territory_m=self.side,
                       replicate=k, phase=phase, rare=a.shoot[s].sum()/SIDE**2,
                       total=(a.shoot[s]+b.shoot[s]).sum()/SIDE**2,
                       rare_ready=a.buds[s].sum()*CFG.unit/SIDE**2,
                       rare_active=(a.shoot[s]>0).mean(),
                       active=((a.shoot[s]+b.shoot[s])>0).mean(),
                       mass_error=self.error, water_error=self.water_error)


def run(job):
    world = Landscape(*job)
    world.advance(720,8.)
    rows = list(world.census('wet'))
    for strip in (False, True):
        trial = deepcopy(world)
        label = 'strip' if strip else 'dry'
        trial.advance(1800,field(world.width,world.side,strip))
        rows.extend(trial.census(label))
        trial.advance(180,8.)
        rows.extend(trial.census(label+'_recovery'))
    return rows


if __name__ == '__main__':
    with ProcessPoolExecutor(4) as pool:
        trials = pool.map(run,product(MODES,WIDTHS))
        write('representation.csv',[r for trial in trials for r in trial])

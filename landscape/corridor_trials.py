"""Controlled resilience experiments on the 2C.5y patch network."""
from copy import deepcopy
from itertools import product
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.ndimage import label
from .hybrid_cycle import Patches, Config
from .patch_network import AREA, SHAPE, Roots, neighbours, habitat, spread
from .field_weather import write

EDGES = neighbours(SHAPE)
N = int(np.prod(SHAPE))
SEEDS = range(6)
CHECKS = (60,180,720,1800,3000)


def masks(width,offset=0):
    pools,_ = habitat(True)
    y,x = np.indices(SHAPE)
    first = 7-(width-1)//2+offset
    strip = (y>=first)&(y<first+width)&(x>=10)&(x<22)
    return pools,strip.ravel()


def connected(mask):
    ids,_ = label(mask.reshape(SHAPE))
    return int(ids[7,6]!=0 and ids[7,6]==ids[7,25])


class Adaptive(Roots):
    """Redistribute requests among nonempty sources before rationing."""
    def __init__(self):
        super().__init__(SHAPE,.4)
        self.base = self.weight.copy()

    def share(self,supply,request):
        weights = self.base*(supply[self.site]>0)
        norm = np.bincount(self.plant,weights,minlength=self.n)[self.plant]
        self.weight = np.divide(weights,norm,out=np.zeros_like(norm),where=norm>0)
        return super().share(supply,request)


class Trial:
    def __init__(self,width,seed,mode='viable',offset=0):
        self.pools,self.strip = masks(width,offset)
        self.full = self.pools+self.strip
        self.mode = mode
        self.roots = Adaptive() if mode=='adaptive' else Roots(SHAPE,.4)
        self.rng = np.random.default_rng(seed+2000)
        p = self.p = Patches(N,seed,Config(speed=0.),area=AREA,shoot=150*AREA,
                             reserve=50*AREA,bud_mass=5*AREA)
        for pool in (p.shoot,p.reserve,p.developing,p.buds,p.area):
            pool[self.full==0] = 0
        self.expected = p.mass().sum()
        self.weak = np.zeros(N,int)
        self.entries = self.day = 0
        self.err = self.water_err = 0.
        self.refuge_min = 1.
        for _ in range(100):
            self.step(self.full,False)

    def step(self,field,arrive):
        self.day += 1
        p = self.p
        water = 8*field
        bare = np.minimum(water[p.area==0],4.).sum()*AREA
        f = p.step(water,water,root_allocator=self.roots)
        self.expected += (f['growth']-f['respiration']).sum()
        unused = (self.roots.upper+self.roots.lower).sum()*AREA
        self.water_err = max(self.water_err,abs(2*water.sum()*AREA-bare-unused-
                                              f['uptake'].sum()-f['evaporation'].sum()))
        if self.mode=='forced':
            self.weak = np.where((p.area>0)&(p.shoot<AREA)&(field<.5),self.weak+1,0)
            release = self.weak>=30
            p.litter[release] = p.mass()[release]
            for pool in (p.shoot,p.reserve,p.developing,p.buds,p.area):
                pool[release] = 0
        if arrive and self.day%10==0:
            self.entries += len(spread(p,EDGES,field,self.rng))
        self.err = max(self.err,abs(p.mass().sum()-self.expected))
        if self.err>1e-7 or self.water_err>1e-8:
            raise ArithmeticError('Landscape budget failed')
        active = (p.shoot>0).reshape(SHAPE)
        self.refuge_min = min(self.refuge_min,active[4:12,2:10].mean(),active[4:12,22:30].mean())

    def status(self):
        p = self.p
        return dict(active=connected(p.shoot>0),living=connected(p.area>0),
                    buds=p.buds[self.strip].sum(),reserve=p.reserve[self.strip].sum(),
                    occupied=np.mean(p.area[self.strip]>0),shoot=p.shoot[self.strip].sum())

    def recover(self,days,arrive=True,partial=None):
        before = self.entries
        first = 0 if connected(self.p.shoot>0) else None
        for i in range(1,days+1):
            self.step(partial if partial is not None and i<=900 else self.full,arrive)
            if first is None and i%10==0 and connected(self.p.shoot>0):
                first = i
        return dict(first=first if first is not None else '',end=connected(self.p.shoot>0),
                    transfers=self.entries-before,refuge_min=self.refuge_min,
                    mass_error=self.err,water_error=self.water_err)


def duration(job):
    width,seed,mode = job
    trial = Trial(width,seed,mode)
    rows = []
    for i in range(1,CHECKS[-1]+1):
        trial.step(trial.pools,False)
        if i in CHECKS:
            status = trial.status()
            for arrive in (False,True):
                recovery = deepcopy(trial).recover(1000,arrive)
                rows.append(dict(width=width,seed=seed,mode=mode,dry=i,arrivals=int(arrive),
                                 **status,**recovery))
    return rows


def repeated(job):
    seed,mode = job
    trial = Trial(1,seed,mode)
    rows = []
    for i in range(1,9):
        for _ in range(180):
            trial.step(trial.pools,False)
        rows.append(dict(seed=seed,mode=mode,cycle=i,**trial.status(),**trial.recover(180)))
    return rows


def intervention(field,strip,shape):
    y,x = np.indices(SHAPE)
    sites = {'line':y==7,'stones':np.isin(x,[11,14,17,20]),
             'edges':np.isin(x,[10,11,20,21])}
    return field+(strip & sites[shape].ravel())


def restore(job):
    seed,mode = job
    trial = Trial(3,seed,mode)
    for _ in range(3000):
        trial.step(trial.pools,False)
    rows = []
    for shape in ('line','stones','edges','none','full'):
        partial = trial.full if shape=='full' else trial.pools if shape=='none' else intervention(
            trial.pools,trial.strip,shape)
        t = deepcopy(trial)
        early = t.recover(900,partial=partial)
        active = (t.p.shoot[t.strip]>0).sum()
        late = t.recover(1000)
        rows.append(dict(seed=seed,mode=mode,shape=shape,litres=900*16*AREA*(partial-trial.pools).sum(),
                         before=trial.status()['occupied'],early=early['end'],sites=active,
                         first=early['first'] if early['first']!='' else
                         (900+late['first'] if late['first']!='' else ''),end=late['end'],
                         mass_error=t.err,water_error=t.water_err))
    return rows


if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:
        for name,fn,jobs in (
            ('duration',duration,product((1,2,4),SEEDS,('viable','forced','adaptive'))),
            ('repeated',repeated,product(SEEDS,('viable','forced','adaptive'))),
            ('restore',restore,product(SEEDS,('viable','adaptive')))):
            results = list(pool.map(fn,jobs))
            write('corridor_'+name+'.csv',[r for group in results for r in group])

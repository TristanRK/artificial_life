"""Experimental single-column unsaturated flow. See Retention.md."""
from dataclasses import dataclass
from math import ceil, expm1, sqrt
from itertools import product
from .soil import SoilPhysics, Columns, TEXTURES
from .partition import audit, read, write

# Rosetta texture means, residual water fraction and log10(n).
CURVES = ((.049,.242),(.050,.225),(.111,.121))
MODES = ('control','bottom','gravity','downward','bidirectional')


@dataclass(frozen=True)
class Trial(SoilPhysics):
    mode: str = 'bottom'
    seconds: int = 900

    def columns(self,world):
        if self.mode not in MODES or self.seconds<=0 or world.soil.size!=1 or self.grid is not None:
            raise ValueError('Expected a single unmapped trial column and positive timestep')
        if self.mode=='control':
            return super().columns(world)
        return Retention(world,self)


class Retention(Columns):
    def __init__(self,world,physics):
        super().__init__(world,physics)
        self.trial = physics
        i = world.soil.item()
        self.wp,_,self.sat,_,alpha,_ = map(float,TEXTURES[i])
        self.residual,log_n = CURVES[i]
        self.n = 10**log_n
        self.m = 1-1/self.n
        self.scale = 10/10**alpha
        self.k = self.ks.item()

    def hydraulic(self,theta):
        """Positive suction (mm) and conductivity (mm/day)."""
        s = min(1.,(theta-self.residual)/(self.sat-self.residual))
        suction = self.scale*(s**(-1/self.m)-1)**(1/self.n)
        return suction,self.k*sqrt(s)*(1-(1-s**(1/self.m))**self.m)**2

    def mobile(self):
        return True

    def redistribute(self,days):
        count = ceil(days*86400/self.trial.seconds)
        if not count:
            return
        dt = days/count
        u,v = self.upper.item(),self.lower.item()
        umax,vmax,fc = self.max_u.item(),self.max_v.item(),self.fc.item()
        for _ in range(count):
            hv,kv = self.hydraulic(self.wp+v/800)
            out = min(v,kv*dt)
            v -= out
            if self.trial.mode=='bottom':
                q = max(0,u-fc)*-expm1(-self.k*dt/(umax-fc))
            else:
                hu,ku = self.hydraulic(self.wp+u/200)
                gradient = 1+(hv-hu)/500
                if self.trial.mode=='gravity':
                    gradient = 1
                elif self.trial.mode=='downward':
                    gradient = max(0,gradient)
                q = dt*gradient/(.2/ku+.8/kv)
            q = max(-v,u-umax,min(q,u,vmax-v))
            u -= q
            v += q
            self.recharge[0,0] += q
            self.drain[0,0] += out
        self.upper.fill(u)
        self.lower.fill(v)


def run(job):
    file,soil,mode,seconds = job
    days,s,_ = audit(read(file),soil,0,physics=Trial(mode=mode,seconds=seconds))
    del s['half_life_days'],s['conductivity_sd']
    return dict(mode=mode,seconds=seconds,**s,first_drain=days[0]['drainage'],
                net_up_days_mm=sum(max(0,-d['recharge']) for d in days))


if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    jobs = product(('stillwater.csv','stillwater_2023.csv'),range(3),MODES,(900,300))
    with ProcessPoolExecutor(4) as pool:
        write('retention.csv',list(pool.map(run,jobs)))

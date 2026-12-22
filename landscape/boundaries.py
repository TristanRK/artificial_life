"""Single-column sensitivity experiments, isolated from application settings."""
from itertools import product
from math import ceil
import numpy as np
from .field_replay import Catchment, Storm, Sheet, establish, layers, read, write
from .retention import Trial, Retention, TEXTURES


class Profile:
    """Persistent lower cells. The plant model still sees two root zones."""
    def __init__(self,deep,count,boundary,seconds=300):
        if count not in (1,4) or not 0<seconds<=300:
            raise ValueError('Use one or four lower cells and at most 300 seconds')
        self.deep = Retention(Catchment(n=1,kind='flat',soil=deep),Trial())
        self.count = count
        self.boundary = boundary
        self.seconds = seconds
        self.water = None
        self.inflow = self.outflow = 0.
        self.up = self.down = 0.
        self.upward_scale = 1.

    def columns(self,world):
        return Stack(world,self)


class Stack(Retention):
    def __init__(self,world,p):
        super().__init__(world,Trial())
        self.p = p
        self.dz = 800/p.count
        total = self.lower.item()
        if p.water is None or sum(p.water)==0:
            p.water = [total/p.count]*p.count
        else:
            # Apportion the preceding daily root removal by available water.
            factor = total/sum(p.water)
            p.water = [x*factor for x in p.water]
        self.width = [200]+[self.dz]*p.count
        self.capacity = [self.max_u.item()]+[p.deep.max_v.item()/p.count]*p.count

    def redistribute(self,days):
        p = self.p
        n = max(1,ceil(days*86400/p.seconds))
        dt = days/n
        x = [self.upper.item(),*p.water]
        for _ in range(n):
            state = [self.hydraulic(self.wp+x[0]/200)]
            state.extend(p.deep.hydraulic(p.deep.wp+w/self.dz) for w in x[1:])
            h,k = state[-1]
            if p.boundary=='free':
                rate = k
            elif p.boundary=='restricted':
                rate = .1*k
            elif p.boundary=='table':
                # Fixed pressure head -200 mm at 1 m, water table at 1.2 m.
                rate = k*(1+(200-h)/(self.dz/2))
            else:
                raise ValueError('Unknown boundary')
            out = min(x[-1],max(x[-1]-self.capacity[-1],rate*dt))
            x[-1] -= out
            p.inflow += max(0,-out)
            p.outflow += max(0,out)
            self.drain[0,0] += out
            for i in range(p.count-1,-1,-1):
                hu,ku = state[i]
                hv,kv = state[i+1]
                a,b = self.width[i]/2,self.width[i+1]/2
                q = dt*(a+b+hv-hu)/(a/ku+b/kv)
                if i==0 and q<0:
                    q *= p.upward_scale
                q = max(-x[i+1],x[i]-self.capacity[i],
                        min(q,x[i],self.capacity[i+1]-x[i+1]))
                x[i] -= q
                x[i+1] += q
                if i==0:
                    p.up += max(0,-q)
                    p.down += max(0,q)
                    self.recharge[0,0] += q
        p.water = x[1:]
        self.upper.fill(x[0])
        self.lower.fill(sum(p.water))


def replay(job, *, data=None, trace=None, spring=False, experiment=None):
    year,deep,count,boundary,warm,seconds = job
    if data is None:
        data = read('stillwater.csv' if year==2022 else f'stillwater_{year}.csv')
    p = Profile(deep,count,boundary,seconds)
    if experiment is not None:
        experiment.configure(p)
    w = Catchment(n=1,kind='flat',soil=1)
    w.configure(dict(boundary='column'))
    w.plants = establish((1,1))
    wp,fc,sat = TEXTURES[[1,deep],:3].T
    depth = np.array([200,800])
    initial = fc if warm or spring else np.clip(layers(data[0]),wp,sat)
    w.upper.fill((initial[0]-wp[0])*200)
    w.lower.fill((initial[1]-wp[1])*800)
    w.ledger['initial'] = w.storage()

    def step(r):
        u,v = w.upper.item(),w.lower.item()
        w.configure(dict(demand=float(r['demand_mm'])))
        if experiment is not None:
            experiment.begin(r,w)
        options = {} if experiment is None else dict(rules=experiment.rules(u,v))
        w.step(pulse=float(r['rain_mm']),sheet=Sheet(cell_m=8),storm=Storm(3600),physics=p,**options)
        f = w.history[-1]
        if experiment is not None:
            experiment.record(r,w,p,u,v,f)
        du = f['entry']-f['recharge']-f['evaporation']-f['shallow_uptake']
        dv = f['recharge']-f['drainage']-f['deep_uptake']
        if max(abs(w.residual()),abs(w.upper.item()-u-du),abs(w.lower.item()-v-dv))>1e-7:
            raise ArithmeticError('Layer budget failed')

    if warm:
        for r in read('antecedent.csv'):
            if r['date'].startswith(str(year)):
                step(r)
        step(data[0])
        w.plants = establish((1,1))
    p.inflow = p.outflow = 0.
    def moisture():
        return wp+np.array([w.upper.item(),w.lower.item()])/depth
    previous = start = moisture()
    errors = []
    for r in (data if spring else data[1:]):
        step(r)
        current = moisture()
        predicted = (previous+current)/2
        observed = layers(r)
        errors.append(predicted-observed)
        if trace is not None:
            trace(r,observed,predicted,w.history[-1])
        previous = current
    mae = 100*np.nanmean(np.abs(errors),axis=0)
    bias = 100*np.nanmean(errors,axis=0)
    return dict(year=year,deep=deep,cells=count+1,boundary=boundary,warm=int(warm),
                seconds=seconds,start_upper=start[0],start_lower=start[1],
                upper_mae=mae[0],lower_mae=mae[1],upper_bias=bias[0],lower_bias=bias[1],
                inflow=p.inflow,outflow=p.outflow)


if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    jobs = product((2022,2023),(0,1,2),(1,4),('free','restricted','table'),(False,True),(300,150))
    with ProcessPoolExecutor(4) as pool:
        write('boundaries.csv',list(pool.map(replay,jobs)))

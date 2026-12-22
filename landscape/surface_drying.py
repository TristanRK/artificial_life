"""Single-column diagnostic of evaporation access and atmospheric partition."""
from dataclasses import dataclass
from itertools import product
from .boundaries import read, write, replay, TEXTURES
from .plants import Rules
from .deficit import Audit, totals

WP,FC,SAT = TEXTURES[1,:3]
MODES = ('baseline','stage','skin','skin_stage','shade','partition','half_up',
         'no_up','skin_stage_half_up','skin_stage_shade','skin_stage_partition')


def reduction(water,depth):
    # 9 mm of readily evaporable water per 100 mm of soil.
    return min(1.,water/(depth*(FC-WP-.09)))


@dataclass(frozen=True)
class SurfaceRules(Rules):
    trial: object = None

    def water_demand(self,upper,demand,shade,canopy):
        return self.trial.partition(upper.item(),demand,canopy.item())


class Surface(Audit):
    def configure(self,profile):
        super().configure(profile)
        profile.upward_scale = 0 if self.mode=='no_up' else .5 if 'half_up' in self.mode else 1.
        self.split = 'skin' in self.mode
        self.depth = 100 if self.split else 200
        self.store = None

    def rules(self,u,v):
        self.opening = u
        if self.store is None:
            self.store = u*self.depth/200
        return SurfaceRules(trial=self)

    def partition(self,total,demand,cover):
        # Upper-zone entry is its change before ET plus net downward flow.
        down = self.profile.down-self.down
        up = self.profile.up-self.up
        entry = total-self.opening+down-up
        if self.split:
            # Entry wets the surface first. Upward flow enters the lower half.
            # Overflow in either direction remains inside the 20 cm root zone.
            cap = 100*(SAT-WP)
            self.store = min(total,cap,max(total-cap,self.store+entry))
        else:
            self.store = total
        self.factor = reduction(self.store,self.depth) if 'stage' in self.mode else 1.
        shade = 1. if 'shade' in self.mode or 'partition' in self.mode else .8
        share = 1. if 'partition' in self.mode else .8
        self.cover = cover
        self.potential = demand*(1-shade*cover)
        self.request = demand*share*cover
        return min(self.store,self.factor*self.potential),self.request

    def record(self,r,w,p,u,v,f):
        super().record(r,w,p,u,v,f)
        # Proportional shallow uptake after surface evaporation.
        remaining = w.upper.item()+f['shallow_uptake']
        self.store = max(0.,self.store-f['evaporation'])*w.upper.item()/remaining if remaining else 0.
        if not (-1e-8<=w.upper.item()-self.store<=(200-self.depth)*(SAT-WP)+1e-8):
            raise ArithmeticError('Invalid surface split')
        if f['evaporation']+f['uptake']>f['demand']+1e-8:
            raise ArithmeticError('Demand exceeded')
        self.days[-1].update(cover=self.cover,surface_mm=self.store,upper_mm=w.upper.item(),
                             factor=self.factor,demand=f['demand'],potential=self.potential,
                             requested=self.request,uptake=f['uptake'])


def run(job):
    year,mode = job
    data = read(f'stillwater_{year}.csv')
    if year==2024:
        data = [d for d in data if d['date']>='2024-06-03']
    trial = Surface(mode)
    result = replay((year,2,4,'restricted',False,150),data=data,experiment=trial)
    days = trial.days
    return days,dict(year=year,mode=mode,upper=result['upper_mae'],lower=result['lower_mae'],
                     **totals(days),**{k:sum(d[k] for d in days)
                                       for k in ('demand','potential','requested','uptake')})


if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as pool:
        results = list(pool.map(run,product((2020,2024),MODES)))
    write('drying_daily.csv',[d for days,_ in results for d in days])
    write('drying_scores.csv',[s for _,s in results])

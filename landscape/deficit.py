"""Diagnostic perturbations of the Stillwater 2020 replay."""
import numpy as np
from .boundaries import replay, write, TEXTURES
from .plants import Rules

FLUX = ('rain','export','entry','evaporation','shallow_uptake','deep_uptake',
        'recharge','drainage','deep_change')
SCALES = {'baseline':(1.,1.),'half_deep':(1.,.5),'no_deep':(1.,0.),
          'half_all':(.5,.5),'no_roots':(0.,0.)}
WP,FC = TEXTURES[2,:2]


class Audit:
    def __init__(self,mode):
        self.mode = mode
        self.days = []
        self.last = None
        self.up = self.down = 0.

    def configure(self,profile):
        self.profile = profile

    def begin(self,r,w):
        """Optional intervention before daily canopy and weather calculations."""

    def options(self,u,v):
        return dict(rules=self.rules(u,v))

    def rules(self,u,v):
        # Diagnostic stress ramp over the last half of available capacity.
        scale = (1.,min(1.,v/(400*(FC-WP)))) if self.mode=='taper' else SCALES[self.mode]
        return Rules(uptake_scale=scale)

    def record(self,r,w,p,u,v,f):
        if self.last is None:
            self.last = np.full(4,v/4)
        # Stack.water precedes today's root withdrawal. Reconstruct its closing
        # distribution using the same proportional allocation as the next step.
        lower = w.lower.item()
        cells = np.array(p.water)
        if cells.sum()>0:
            cells *= lower/cells.sum()
        if abs(cells.sum()-lower)>1e-8 or abs(self.last.sum()-v)>1e-8:
            raise ArithmeticError('Subcell storage mismatch')
        mean = WP+(cells+self.last)/400
        self.last = cells
        row = dict(mode=self.mode,date=r['date'],deep_change=lower-v,
                   available_mm=lower,total_mm=lower+800*WP,
                   **{k:f[k] for k in FLUX if k!='deep_change'})
        for d,theta in zip((20,50,100),mean[[0,1,3]]):
            row[f'sim{d}'] = theta
            row[f'obs{d}'] = r[f'vwc{d}']
        row['upper_edge'] = TEXTURES[1,0]+(u+w.upper.item())/400
        row['up'] = p.up-self.up
        row['down'] = p.down-self.down
        self.up,self.down = p.up,p.down
        self.days.append(row)


def totals(days):
    return {k:sum(day[k] for day in days) for k in (*FLUX,'up','down')}


def run(mode):
    audit = Audit(mode)
    result = replay((2020,2,4,'restricted',False,150),experiment=audit)
    days = audit.days
    weekly = [dict(mode=mode,start=part[0]['date'],end=part[-1]['date'],
                   closing_mm=part[-1]['total_mm'],**totals(part))
              for i in range(0,len(days),7) for part in [days[i:i+7]]]
    score = dict(mode=mode,upper_mae=result['upper_mae'],lower_mae=result['lower_mae'],
                 floor=next((d['date'] for d in days if d['available_mm']<1e-8),''),
                 **totals(days))
    for depth,key in [(20,'sim20'),(20,'upper_edge'),(50,'sim50'),(100,'sim100')]:
        errors = [100*(d[key]-float(d[f'obs{depth}'])) for d in days if d[f'obs{depth}']!='']
        score[key+'_n'] = len(errors)
        score[key+'_mae'] = np.mean(np.abs(errors))
        score[key+'_bias'] = np.mean(errors)
    return days,weekly,score


if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as pool:
        results = list(pool.map(run,[*SCALES,'taper']))
    write('deficit_daily.csv',[d for days,_,_ in results for d in days])
    write('deficit_weekly.csv',[w for _,weeks,_ in results for w in weeks])
    write('deficit_scores.csv',[s for _,_,s in results])

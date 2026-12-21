"""Phase 2C.5h. Fixed calendar probes and water-dependent shallow restart rules."""
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from .plants import Strategy, ROOTS
from .niches import CLIMATES
from .variability import scenario, association, field_groups, write

WINDOWS = dict(early=range(181,211), middle=range(261,291),
               late=range(336,366), sparse=range(262,290,3))
RULES = ('native','sustained','access','access5')


def accessible(upper, lower, request=2., fraction=.8):
    """Probe remaining storage without withdrawing water."""
    if not (0 < request < np.inf and 0 < fraction <= 1):
        raise ValueError('Expected positive finite request and fraction in (0, 1]')
    weight = ROOTS[0,0,0]
    return np.minimum(upper,request*weight)+np.minimum(lower,request*(1-weight)) >= request*fraction


class Permission:
    def __init__(self,case):
        self.case = case
        self.day = 0
        self.streak = 0

    def __call__(self,upper,lower,wet):
        self.day = self.day%365+1
        signal = accessible(upper,lower) if self.case in ('access','access5') else wet[0]
        if self.case in ('sustained','access5'):
            self.streak = np.where(signal,self.streak+1,0)
            signal = self.streak>=5
        if self.case in WINDOWS and self.day>180:
            signal = np.full_like(signal,self.day in WINDOWS[self.case])
        self.allowed = signal
        return np.stack([signal,wet[1]])


def run(job, years=5):
    climate,soil,seed,case = job
    w,settings = scenario(soil,seed,0,association(field_groups()))
    annual,wet_days = CLIMATES[climate]
    w.configure(dict(annual=annual,wet_days=wet_days))
    mask = np.zeros_like(w.plants[0],dtype=bool)
    mask[0] = True
    gate = Permission(case)
    strategy = Strategy(mask,wet_rule=gate)
    rows = []
    flux = []
    for year in range(1,years+1):
        for start,end in ((1,wet_days),(wet_days+1,365)):
            opening = w.plants[1,0].copy()
            totals = np.zeros((8,*w.soil.shape))
            first = np.zeros_like(w.upper)
            peak = np.zeros_like(w.upper)
            for day in range(start,end+1):
                flux.clear()
                w.step(**settings,strategy=strategy,budget=lambda *v:flux.extend(v))
                restart = flux[2][0]>0
                totals[0] += gate.allowed
                totals[1] += restart
                first[restart & (first==0)] = day
                for dst,src in zip(totals[2:],flux):
                    dst += src[0]
                np.maximum(peak,w.plants[0,0],out=peak)
            err = w.plants[1,0]-opening-totals[3]+totals[4]+totals[5]+totals[6]
            if not (abs(w.residual())<1e-7 and np.max(abs(err))<1e-8):
                raise ArithmeticError('Water or reserve imbalance')
            a,b = w.plants[:3].sum(axis=0)
            for label,area in [('all',mask[0]),('silt',w.soil==1)]:
                dates = first[area]
                rows.append(dict(climate=climate,soil=soil,seed=seed,case=case,year=year,
                                 area=label,day=end,first_sum=int(dates.sum()),
                                 restarted=int((dates>0).sum()),active=int((peak[area]>=.01).sum()),
                                 occupied=int((a[area]>.01).sum()),positive=int((a[area]>0).sum()),
                                 shared=int(((a[area]>.01)&(b[area]>.01)).sum()),
                                 deep=int((b[area]>.01).sum()),living=a[area].mean(),
                                 reserve=w.plants[1,0,area].mean(),
                                 **dict(zip(('allowed','days','growth','bank','restart',
                                             'maintenance','discard','loss'),totals[:,area].mean(axis=1)))))
    return rows


if __name__=='__main__':
    jobs = [(c,s,i,k) for c in CLIMATES for i in range(3) for s in ('flat','patch')
            for k in (RULES+tuple(WINDOWS) if c=='standard' else RULES)]
    with ProcessPoolExecutor(max_workers=4) as pool:
        write('regrowth_rules.csv',[r for rows in pool.map(run,jobs) for r in rows])

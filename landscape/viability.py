"""Experimental viability filters and resident-screened reciprocal introductions."""
from itertools import product
import numpy as np
from .plants import advance, cover
from .repeated_stress import simulate, PAIRS, ROOTS, SUPPLY
from .field_weather import write

POLICIES = ('original','mass','buds','hazard')


def filter_pools(p,policy,threshold,rng):
    """Post-step mortality moves remaining live pools into local litter."""
    s,r,b,l = p
    small = s<threshold
    failed = ((policy=='mass') & (s+r+b<threshold))
    failed |= (policy=='buds') & small & ((b<threshold)|(r<.12*b))
    failed |= (policy=='hazard') & (rng.random(s.shape)<np.exp(-(s+b)/threshold))
    l += np.where(failed,s+r+b,0.)
    p[:3] *= ~failed


class Screen:
    def __init__(self,seed):
        self.rng = np.random.default_rng(seed)
        self.ends = []
        self.results = {}

    def design(self,configs):
        self.configs = [c for c in configs if c[3] not in (.5,1.)]
        self.policy = np.repeat(POLICIES,len(self.configs))[None,:,None]
        return self.configs*len(POLICIES)

    def filter(self,p):
        filter_pools(p,self.policy,.01,self.rng)

    def observe(self,cycle,p):
        if -5<=cycle<=0:
            self.ends.append(p[:3].sum(axis=(0,1))[:,0])
        if cycle==0:
            early,late = np.array(self.ends).reshape(2,3,-1)
            self.allowed = (np.minimum(early,late).min(axis=0)>=1.) & (
                np.abs(late-early)<=.05*early).all(axis=0)
        if cycle in (0,3,18,60):
            self.results[cycle] = p[:3].sum(axis=0)[:,:,0]

    def scores(self,job):
        for i,policy in enumerate(POLICIES):
            idx = {c:i*len(self.configs)+j for j,c in enumerate(self.configs)}
            for (a,b),k,f in product(PAIRS,ROOTS,(.01,.05)):
                row = dict(regime=job[0],wet=job[1],supply=job[2],policy=policy,
                           a=a,b=b,roots=k,fraction=f)
                passed = True
                eligible = True
                for name,g,s,res in [('a',0,f,b),('b',1,1-f,a)]:
                    j,h = idx[a,b,k,s],idx[res,res,k,s]
                    stock = self.results[0][:,j].sum()
                    row[name+'_resident'] = stock
                    ok = self.allowed[j] and self.allowed[h]
                    eligible &= ok
                    for t in (3,18,60):
                        masses = self.results[t]
                        def share(col):
                            total = masses[:,col].sum()
                            return masses[g,col]/total if total>0 else 0.
                        x,y = share(j),share(h)
                        row[name+str(t)] = x if ok else ''
                        row[name+'_ref'+str(t)] = y if ok else ''
                        passed &= x>max(f,y)+1e-8 and masses[:,h].sum()>0
                    passed &= masses[g,j]>stock*f and masses[1-g,j]>=.01
                yield dict(**row,eligible=int(eligible),both=int(eligible and passed))


def compete(item):
    seed,job = item
    screen = Screen(3300+seed)
    simulate(job,burn=60,cycles=60,audit=screen)
    return list(screen.scores(job))


if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    jobs = list(product(('brief','regular','long','variable'),(7,21,56),SUPPLY))
    jobs.append(('wet',56,'full'))
    with ProcessPoolExecutor(4) as pool:
        results = list(pool.map(compete,enumerate(jobs)))
    write('viability_competition.csv',[r for group in results for r in group])

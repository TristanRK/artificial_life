"""Finite-rate rainfall loops on 50 m periodic tiles."""
from . import World,Config
from .resilience import OUT, store


def cycle():
    rows = []
    for seed in range(3):
        for hold in (250,750):
            cfg = Config(n=25)
            w = World(cfg,seed).run(500)
            perturb = (World(cfg,seed).fields[2]-4)/4
            for direction,levels in [('up',range(110,141,5)),('down',range(135,109,-5))]:
                for level in levels:
                    # Reintroduce the same relative contrast at each plateau,
                    # conserving biomass, so uniformity cannot trap the solver.
                    fields = w.fields.copy()
                    fields[2] *= 1+perturb
                    fields[2] *= w.fields[2].mean()/fields[2].mean()
                    w = World(Config(n=25,rain=level/100),seed,fields).run(hold)
                    rows.append(dict(seed=seed,hold=hold,direction=direction,
                                     rain=level/100,mean=w.fields[2].mean(),sd=w.fields[2].std(),
                                     drift=w.history[-1]['sd']-w.history[-101]['sd']))
            print(seed,hold,flush=True)
    store('cycle',rows)


if __name__=='__main__':
    OUT.mkdir(exist_ok=True)
    cycle()

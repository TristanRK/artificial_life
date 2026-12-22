"""Integrate a corner-anchored square over a uniform or striped habitat."""
import numpy as np
from .hybrid_cycle import Patches
from .field_weather import write


def supply(area,side,edge,extent=4.):
    # The wet strip and patch are both anchored at x=0. Integrate out y.
    cell = extent/side
    x = np.arange(side)*cell
    wet = np.clip((edge-x)/cell,0,1)
    width = np.sqrt(area)
    overlap = np.clip(width[:,None]-x,0,cell)
    fraction = np.divide((overlap*wet).sum(axis=1),width,
                         out=np.zeros_like(width),where=width>0)
    return 1.+7.*fraction


def grid():
    for edge in (4.,1.3,.65):
        for side in (1,2,4,8,16,32,64):
            p = Patches(64,93)
            water = np.zeros_like(p.area)
            for _ in range(540):
                depth = supply(p.area,side,edge)
                f = p.step(depth,depth)
                water += f['uptake']
            yield dict(edge=edge,side=side,cell_area=16/side**2,area=p.area.mean(),
                       shoot=p.shoot.mean(),active=np.mean(p.shoot>0),dormant=np.mean((p.area>0)&(p.shoot==0)),extinct=np.mean(p.area==0),uptake=water.mean())


if __name__=='__main__':
    write('hybrid_space.csv',list(grid()))

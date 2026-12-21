"""Follow individual cells for a decade on a single matched weather sequence."""
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from .variability import valley, field_groups, association, make_map, write
from .soil import SoilPhysics
from .storm import Storm, Sheet


def follow(mode):
    w = valley(12,0)
    seed = -1 if mode in ('flat','compact') else 0
    grid = make_map(w.soil,mode,seed,association(field_groups()))
    physics = SoilPhysics(grid=grid)
    rows = []
    for year in range(1,11):
        for day in range(365):
            w.step(sheet=Sheet(cell_m=8),storm=Storm(3600),physics=physics)
            if not abs(w.residual())<1e-7:
                raise ArithmeticError('Cumulative water imbalance')
        a,b = w.plants[:3].sum(axis=0)
        if year in (5,10):
            for i,j in np.ndindex(a.shape):
                rows.append(dict(mode=mode,year=year,row=i,col=j,ratio=grid.conductivity_ratio[i,j],
                                 shallow=a[i,j],deep=b[i,j]))
    return rows


def main():
    with ProcessPoolExecutor(max_workers=3) as pool:
        results = pool.map(follow, ('flat','patch','shuffle','wide','compact'))
        write('variation_cells.csv',[r for result in results for r in result])


if __name__=='__main__':
    main()

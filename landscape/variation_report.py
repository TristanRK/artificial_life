"""Paired deviations and spatial persistence. Run after variability and variation_maps."""
import csv
import numpy as np
from .spatial_check import OUT, write


def read(name):
    with (OUT/name).open() as f:
        return list(csv.DictReader(f))


def paired(data, year, control="flat"):
    def key(row):
        return row['weather'],row['year'],row['pattern'] if control=='patch' else '-1'
    controls = {key(r):r for r in data if r['mode']==control}
    for r in read('soil_seasons.csv'):
        if control=='flat' and r['mode']=='texture' and r['hours']=='1':
            c = controls[r['seed'],r['year'],'-1']
            for k in ('entry','export','uptake','drainage'):
                np.testing.assert_allclose(float(r[k]),float(c[k]),rtol=1e-12,atol=0)
    rows = []
    for mode in dict.fromkeys(r['mode'] for r in data):
        if control=='patch' and mode!='shuffle':
            continue
        cases = [r for r in data if r['mode']==mode and int(r['year'])==year]
        for metric in ('entry','export','drainage','uptake','peak','shallow','deep',
                       'richness','shared','shallow_area','deep_area','wet_sd','moran'):
            values = np.array([float(r[metric]) for r in cases])
            delta = values-[float(controls[key(r)][metric]) for r in cases]
            rows.append(dict(year=year,control=control,mode=mode,metric=metric,runs=len(delta),median=np.median(values),
                             min_change=delta.min(),median_change=np.median(delta),
                             max_change=delta.max(),increased=(delta>0).sum()))
    return rows


def verify(data, cells):
    for mode in {r['mode'] for r in cells}:
        for year in ('5','10'):
            subset = [r for r in cells if r['mode']==mode and r['year']==year]
            annual, = [r for r in data if r['mode']==mode and r['year']==year
                       and r['weather']=='0' and r['pattern'] in ('0','-1')]
            for group in ('shallow','deep'):
                np.testing.assert_allclose(np.mean([float(r[group]) for r in subset]),
                                           float(annual[group]),rtol=1e-12,atol=0)


def maps(cells):
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap
    from matplotlib.patches import Patch
    colors = ['#eee6d5','#d58229','#267593','#235939']
    modes = ['flat','patch','shuffle','wide','compact']
    fig,axes = plt.subplots(3,len(modes),figsize=(11,7))
    for col,(mode,label) in enumerate(zip(modes,['Reference','Patches','Shuffled','Wide spread','Compaction'])):
        axes[0,col].set_title(label)
        for row,year in enumerate(('5','10'),1):
            subset = [r for r in cells if r['mode']==mode and r['year']==year]
            def field(k):
                return np.array([float(r[k]) for r in subset]).reshape(12,12)
            if row==1:
                im = axes[0,col].imshow(np.log10(field('ratio')),vmin=-1,vmax=1,cmap='BrBG',
                                        interpolation='nearest')
            a,b = field('shallow'),field('deep')
            ids = (a>.01).astype(int)+2*(b>.01)
            axes[row,col].imshow(ids,cmap=ListedColormap(colors),vmin=0,vmax=3,interpolation='nearest')
            print(mode,year,np.bincount(ids.ravel(),minlength=4))
    for ax in axes.flat:
        ax.set(xticks=[],yticks=[])
        for spine in ax.spines.values():
            spine.set_visible(False)
    for ax,label in zip(axes[:,0],['Conductivity','Year 5','Year 10']):
        ax.set_ylabel(label)
    fig.subplots_adjust(left=.055,right=.9,bottom=.11,top=.94,wspace=.07,hspace=.08)
    bar = fig.colorbar(im,cax=fig.add_axes([.92,.695,.012,.23]),ticks=[-1,0,1])
    bar.ax.set_yticklabels(['0.1×','1×','10×'])
    fig.legend(handles=[Patch(color=c,label=l) for c,l in zip(colors,
               ['Neither above threshold','Shallow only','Deep only','Both groups'])],
               loc='lower center',frameon=False,ncol=4)
    fig.savefig(OUT/'variation.png',dpi=150)


if __name__=='__main__':
    data = read('variation_runs.csv')
    for r in data:
        r['richness'] = float(r['shallow_area'])+float(r['deep_area'])
    write('variation_summary.csv',[r for y in (5,10) for c in ('flat','patch')
                                   for r in paired(data,y,c)])
    cells = read('variation_cells.csv')
    verify(data,cells)
    maps(cells)

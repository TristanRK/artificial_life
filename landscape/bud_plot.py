"""Plot replicate outcomes of the bud-resolution experiments."""
import csv
import numpy as np
from matplotlib import pyplot as plt
from .spatial_check import OUT
from .bud_resolution import SIZES


def records(name, **filters):
    with (OUT/('bud_'+name+'.csv')).open() as source:
        return [r for r in csv.DictReader(source)
                if all(float(r[k]) == value for k, value in filters.items())]


def plot():
    fig, axes = plt.subplots(1, 3, figsize=(12,4.4))
    wet, dry, mosaic = axes
    x = np.arange(len(SIZES))
    for flag, color, offset, label in [(0,'#b4542a',-.09,'Completed buds only'),
                                       (1,'#147066',.09,'All bud tissue')]:
        for i, size in enumerate(SIZES):
            filt = dict(maintain_developing=flag, unit=size)
            shares = [100*float(r['share']) for r in records('neutral',cycle=10,start=.05,**filt)]
            sites = [100*int(r['active_sites'])/36 for r in records('recovery',dry_days=1800,start=0,**filt)]
            for ax, values in ((wet,shares),(dry,sites)):
                pos = i+offset
                ax.vlines(pos,min(values),max(values),color=color)
                ax.scatter(pos,np.median(values),color=color,label=label if i==0 else None)
    wet.axhline(5,ls='--',lw=1,c='gray')
    wet.set_title('Rare label after 10 wet cycles')
    wet.set_ylabel('Shoot share (%)')
    dry.set_title('Recovery after 1,800 dry days')
    dry.set_ylabel('Active sites (%)')
    dry.set_ylim(0,101)
    for j,t in enumerate((75,150,300)):
        for i, size in enumerate(SIZES):
            sample = [r for r in records('competition',cycle=30,unit=size,support=t)
                      if r['habitat']=='mosaic']
            vals = [100*float(r['fast'])/(float(r['fast'])+float(r['saver'])) for r in sample]
            pos = i+(j-1)*.16
            color = ('#7473ab','#264c76','#ab4381')[j]
            mosaic.vlines(pos,min(vals),max(vals),color=color)
            mosaic.scatter(pos,np.median(vals),color=color,label=f'{t} g/m²' if i==0 else None)
    mosaic.set_title('Mosaic after 30 cycles')
    mosaic.set_ylabel('Fast shoot share (%)')
    for ax in axes:
        ax.set_xticks(x,['5','10','20'])
        ax.set_xlim(-.5,2.5)
        ax.set_xlabel('Bud mass (mg)')
        ax.spines[['top','right']].set_visible(False)
        ax.grid(axis='y',alpha=.2)
    wet.legend(loc='upper center',bbox_to_anchor=(1.05,-.24),ncol=2,frameon=False)
    mosaic.legend(loc='upper center',bbox_to_anchor=(.5,-.24),ncol=3,frameon=False,
                  fontsize=8,columnspacing=.5,handletextpad=.2)
    fig.tight_layout()
    fig.savefig(OUT/'bud_resolution.png',dpi=150,bbox_inches='tight')


if __name__ == '__main__':
    plot()

"""Seasonal plant competition and matched year-two uptake diagnostics."""
import csv
from matplotlib import pyplot as plt
import numpy as np
from .spatial_check import OUT


def plot():
    with (OUT/'seasonal_competition.csv').open() as f:
        mixed = [r for r in csv.DictReader(f) if r['community']=='mixed']
    with (OUT/'seasonal_recovery.csv').open() as f:
        diagnostic = [r for r in csv.DictReader(f) if r['branch']=='control']
    fig, axes = plt.subplots(1,3,figsize=(12,4.3))
    for ax, label, title in zip(axes, ('control','exclusion'),
                                ('Seasonal rain','Rain excluded in years 2–3')):
        if label=='exclusion':
            ax.axvspan(1,3,color='#f6e8d4')
        for name, color in [('fast','#c25221'),('saver','#087563')]:
            samples = [[float(r['shoots']) for r in mixed if r['strategy']==name
                        and r['branch'] in ('shared',label) and int(r['year'])==y
                        and r['season']==s] for y in range(1,7) for s in ('wet','dry')]
            x = [y+d for y in range(6) for d in (180/365,1)]
            ax.fill_between(x,np.min(samples,1),np.max(samples,1),color=color,alpha=.14)
            ax.plot(x,np.median(samples,axis=1),'-o',ms=4,color=color,label=name.capitalize())
        ax.set(title=title,ylim=(-4,135),xlabel='Elapsed years',xticks=range(1,7))
    axes[0].set_ylabel('Season-end shoots (g/m²)')
    axes[0].legend(frameon=False)
    ax = axes[2]
    names = ('fast','fast_deep_signal','fast_deep_uptake','fast_deep')
    series = [[float(r['peak']) for r in diagnostic if r['strategy']==n] for n in names]
    for values in zip(*series):
        ax.plot(range(4),values,'o-',lw=.8,ms=3,color='#486083',alpha=.5)
    ax.scatter(range(4),np.median(series,axis=1),marker='_',s=280,lw=3,color='#122d49',zorder=3)
    ax.set(title='Fast grower alone · year 2',ylabel='Wet-season peak (g/m²)',
           xlabel='Deep layer given more weight in')
    ax.set_xticks(range(4),['Neither','Wake-up\ncue','Uptake','Both'])
    for ax in axes:
        ax.spines[['top','right']].set_visible(False)
        ax.grid(axis='y',alpha=.2)
    fig.tight_layout()
    fig.savefig(OUT/'seasonal_competition.png',dpi=150)


if __name__ == '__main__':
    plot()

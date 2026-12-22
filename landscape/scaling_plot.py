"""Compare arrival order under fixed and biomass-supported storage."""
import csv
from matplotlib import pyplot as plt
import numpy as np
from .spatial_check import OUT


def plot():
    fig, axes = plt.subplots(2, 2, sharex=True, sharey=True, figsize=(9,6))
    for column, prefix in enumerate(('', 'scaled_')):
        with (OUT/(prefix+'introductions.csv')).open() as src:
            rows = list(csv.DictReader(src))
        for i, habitat in enumerate(('mosaic', 'seasonal')):
            ax = axes[i,column]
            for arrival, color, name in [('fast','#167260','Saver established first'),
                                         ('saver','#b95723','Fast established first')]:
                sample = [r for r in rows if r['arrival']==arrival and r['habitat']==habitat]
                values = np.array([[100*float(r['fast'])/(float(r['fast'])+float(r['saver']))
                                    for r in sample if int(r['cycle'])==c] for c in range(31)])
                ax.fill_between(range(31),values.min(1),values.max(1),color=color,alpha=.2)
                ax.plot(np.median(values,axis=1),color=color,label=name,lw=2)
            ax.set(ylim=(-4,104),xlim=(0,30))
            ax.grid(axis='y',alpha=.2)
            ax.spines[['top','right']].set_visible(False)
            if column==0:
                ax.set_ylabel(habitat.capitalize())
    axes[0,0].set_title('Fixed targets per population')
    axes[0,1].set_title('Targets scaled by shoot biomass')
    fig.supylabel('Fast share of shoot biomass (%)')
    fig.supxlabel('Cycles since introduction')
    fig.legend(*axes[0,0].get_legend_handles_labels(),loc='upper center',ncol=2,frameon=False)
    fig.tight_layout(rect=(0,0,1,.94))
    fig.savefig(OUT/'scaling.png',dpi=150)


if __name__ == '__main__':
    plot()

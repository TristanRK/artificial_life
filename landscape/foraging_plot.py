"""Matched daily intake and spatial co-occurrence in the crowded scenario."""
import csv
from matplotlib import pyplot as plt
import numpy as np
from .spatial_check import OUT


def plot():
    fig, axes = plt.subplots(1,3,figsize=(11,4.2))
    for j,file in enumerate(('foraging.csv','foraging_free.csv')):
        with (OUT/file).open() as src:
            rows = [r for r in csv.DictReader(src) if r['count']=='12']
        for policy,colour in [('stationary','#787966'),('random','#b45025'),('directed','#167265')]:
            if j and policy=='stationary':
                continue
            group = [r for r in rows if r['policy']==policy]
            for i,key in enumerate(('intake_kg','deficient','shared')):
                days = range(1,31)
                values = [np.mean([float(r[key]) for r in group if int(r['day'])==d])
                          for d in days]
                axes[i].plot(days,np.array(values)*(100/12 if i else 1),color=colour,
                             lw=1.5 if j else 2,linestyle='--' if j else '-',
                             label=policy.capitalize() if not j else '_')
    for ax,title in zip(axes,('Intake per animal (kg/day)','Energy shortfall (% of animals)',
                              'Sharing a cell (% of animals)')):
        ax.set(title=title,xlabel='Feeding day',xlim=(1,30))
        ax.spines[['top','right']].set_visible(False)
        ax.grid(axis='y',alpha=.2)
    axes[0].plot([],[],color='#444',linestyle='--',label='Free travel')
    fig.legend(*axes[0].get_legend_handles_labels(),loc='upper center',ncol=4,frameon=False)
    fig.tight_layout(rect=(0,0,1,.89))
    fig.savefig(OUT/'foraging.png',dpi=150)


if __name__=='__main__':
    plot()

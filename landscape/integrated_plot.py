"""Visualise the paired rain-exclusion and timing experiments."""
import csv
from matplotlib import pyplot as plt
import numpy as np
from .spatial_check import OUT


def plot():
    with (OUT/'integrated_trials.csv').open() as src:
        trials = list(csv.DictReader(src))
    with (OUT/'integrated_diagnostic.csv').open() as src:
        checks = list(csv.DictReader(src))
    fig,(ax,bx) = plt.subplots(1,2,figsize=(10,4.6),sharey=True)
    for label, title, color in [('control','Control','#14685b'),
                                ('exclusion','Rain excluded in years 2–3','#b04b24')]:
        peaks = np.array([[float(r['peak']) for r in trials if int(r['year'])==year
                           and r['treatment'] in ('shared',label)] for year in range(1,7)])
        ax.fill_between(range(1,7),peaks.min(1),peaks.max(1),color=color,alpha=.15)
        ax.plot(range(1,7),np.median(peaks,axis=1),marker='o',color=color,label=title)
    ax.legend(frameon=False,fontsize=9,loc='upper center',bbox_to_anchor=(.5,-.16),ncol=2)
    ax.set(title='Two failed wet seasons',xlabel='Model year',ylabel='Annual peak shoots (g/m², linear below 0.0001)')
    for seed in range(6):
        values = [float(r['peak']) for r in checks if int(r['seed'])==seed]
        bx.plot(range(3),values,marker='o',color='#355d92',alpha=.5)
    bx.set_xticks(range(3),['35 storms\n500 mm','180 daily doses\n500 mm','Daily surplus\n2,920 mm'])
    bx.set(title='Year 2 from the same starting states',xlabel='Rainfall schedule and annual total')
    bx.margins(x=.16)
    for chart in (ax,bx):
        chart.set_yscale('symlog',linthresh=1e-4)
        chart.set_ylim(-.000012,600)
        chart.grid(axis='y',alpha=.2)
        chart.spines[['top','right']].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT/'integrated.png',dpi=150)


if __name__ == '__main__':
    plot()

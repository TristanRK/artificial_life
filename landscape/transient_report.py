"""Summarise curve-level errors without pooling observations across locations."""
import csv
import numpy as np
from .transient import DATA, MODELS


def main():
    import matplotlib.pyplot as plt
    with DATA.with_name('transient_scores.csv').open() as f:
        scores = list(csv.DictReader(f))
    with DATA.with_name('transient_cycles.csv').open() as f:
        cycles = list(csv.DictReader(f))
    fig, axes = plt.subplots(1,3,figsize=(12,4.5))
    colors = ('#1c6b67','#b65329','#725597')
    labels = ('Two layers','Green–Ampt','Modified Kostiakov')
    for i,(model,color,label) in enumerate(zip(MODELS,colors,labels)):
        for ax,strategy in zip(axes[:2],('later','location')):
            values = [100*float(r['relative_rmse']) for r in scores
                      if r['model']==model and r['strategy']==strategy]
            ax.scatter(i+np.linspace(-.12,.12,len(values)),values,s=26,alpha=.6,color=color)
            ax.hlines(np.median(values),i-.28,i+.28,color=color,lw=3)
            ax.set_xticks([0,1,2],['Layers','G–A','M–K'])
            ax.set_yscale('log')
            ax.set_ylim(.5,2000)
            ax.set_yticks([1,10,100,1000],['1%','10%','100%','1,000%'])
        series = [float(r['second']) for r in cycles if r['model']==model
                  and r['minutes']=='1' and r['initial']=='0.15']
        axes[2].plot([1,24,72],series,'o-',color=color,label=label)
    axes[0].set_ylabel('RMSE / final measured depth')
    axes[2].set(xlabel='Dry gap (hours)',ylabel='Second storm entry (mm)',xticks=[1,24,72])
    for ax,title in zip(axes, ('Later readings','Unseen location','Synthetic repeat storms')):
        ax.set_title(title,loc='left')
        ax.spines[['top','right']].set_visible(False)
        ax.grid(axis='y',alpha=.2)
    fig.legend(*axes[2].get_legend_handles_labels(),loc='lower center',ncol=3,frameon=False)
    fig.tight_layout(rect=(0,.10,1,1))
    fig.savefig(DATA.with_name('transient.png'),dpi=150)


if __name__=='__main__':
    main()

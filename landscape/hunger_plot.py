"""Paired daily maintenance deficits across the 24 crowded trials."""
import csv
from collections import defaultdict

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from .spatial_check import OUT


def plot():
    deficits = defaultdict(lambda: defaultdict(float))
    with (OUT/'hunger.csv').open() as data:
        for row in csv.DictReader(data):
            if row['count']=='12':
                deficits[row['treatment']][row['weather'],row['seed']] += float(row['unmet_mj'])/30
    fig,axes = plt.subplots(1,2,figsize=(9,4.6),sharey=True,layout='constrained')
    for ax,rule in zip(axes,['directed','adaptive']):
        other = 'directed_buffer' if rule=='directed' else 'buffer'
        pairs = np.array([[deficits[rule][k],deficits[other][k]] for k in sorted(deficits[rule])])
        ax.plot([0,1],pairs.T,color='#607e96',alpha=.38,marker='.',lw=1)
        ax.plot([0,1],pairs.mean(axis=0),color='#a53110',marker='o',lw=3)
        for i,value in enumerate(pairs.mean(axis=0)):
            ax.text(i+(.06 if i else -.06),value,f'{value:.2f}',color='#a53110',
                    ha='left' if i else 'right',va='center',weight='bold')
        ax.set(xlim=(-.35,1.35),xticks=[0,1],xticklabels=['No buffer','0.05 MJ protected'],
               title=rule.title())
        ax.spines[['top','right']].set_visible(False)
    axes[0].set_ylabel('Unmet maintenance (MJ per animal per day)')
    fig.suptitle('12 grazers  ·  24 paired runs per policy  ·  means in red')
    fig.savefig(OUT/'hunger.png',dpi=160)
    plt.close(fig)


if __name__=='__main__':
    plot()

"""End-of-wet-season recovery inside the cleared 4 by 4 square."""
import csv
import numpy as np
from matplotlib import pyplot as plt
from .spatial_check import OUT


def plot():
    with (OUT/'recolonisation.csv').open() as f:
        rows = [r for r in csv.DictReader(f) if r['season']=='wet']
    fig,axes = plt.subplots(2,2,figsize=(10,6),sharex=True,sharey=True)
    for i,name in enumerate(('fast','saver')):
        for j,event in enumerate(('clear','combined')):
            ax = axes[i,j]
            if j:
                ax.axvspan(1.7,3.5,color='#f7ecdc')
            for treatment,color,marker,label in (
                    ('runners','#8659a2','o','Runners'),
                    ('seeds','#bc5426','s','Seeds'),
                    ('both','#077568','^','Both'),
                    ('stop','#264579','v','Both through year 4')):
                subset = [r for r in rows if r['event']==event and
                          r['strategy']==name and r['treatment']==treatment]
                values = [[int(r['active']) for r in subset if int(r['year'])==year]
                          for year in range(2,7)]
                ax.plot(range(2,7),np.mean(values,axis=1),marker=marker,color=color,
                        linestyle='--' if treatment=='stop' else '-',label=label)
            ax.set(xticks=range(2,7),yticks=(0,4,8,12,16),ylim=(-.6,16.6),xlim=(1.7,6.3))
            ax.spines[['top','right']].set_visible(False)
            ax.grid(axis='y',alpha=.2)
            if not i:
                ax.set_title(('Clearance','Clearance and two failed wet seasons')[j])
            if not j:
                ax.set_ylabel(name.capitalize()+' · active cells')
    fig.supxlabel('Model year at wet-season end')
    fig.legend(*axes[0,0].get_legend_handles_labels(),loc='upper center',ncol=4,frameon=False)
    fig.tight_layout(rect=(0,0,1,.93))
    fig.savefig(OUT/'recolonisation.png',dpi=150)


if __name__ == '__main__':
    plot()

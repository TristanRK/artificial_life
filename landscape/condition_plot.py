"""Show the timing of depletion and recovery in the central scenario."""
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from .spatial_check import OUT


def plot():
    with (OUT/'condition.csv').open() as data:
        rows = [r for r in csv.DictReader(data) if float(r['fraction'])==.1]
    fig, axes = plt.subplots(3,1,sharex=True,figsize=(8,6),layout='constrained')
    for ax,key,label in zip(axes,['reserve_mj','body_kg','unmet_mj'],
                            ['Short reserve (MJ)','Body mass (kg)','Unmet (MJ/day)']):
        ax.axvspan(0,30,color='#eee6d7')
        ax.set(ylabel=label,xlim=(0,190))
        for ration,color in zip([1.,.5,0.],['#20776a','#335ba5','#b44926']):
            series = [r for r in rows if float(r['ration'])==ration]
            ax.plot([int(r['day']) for r in series],[float(r[key]) for r in series],
                    label=f'{ration:.0%} maintenance',color=color,lw=2)
        ax.spines[['top','right']].set_visible(False)
    axes[0].legend(ncol=3,loc='lower right',fontsize=8)
    axes[-1].set_xlabel('Day')
    fig.suptitle('30 days on assigned rations (shaded), then 160 days with abundant food')
    fig.savefig(OUT/'condition.png',dpi=160)
    plt.close(fig)


if __name__=='__main__':
    plot()

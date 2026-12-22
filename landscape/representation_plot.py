"""Compare area means rather than cell counts at different resolutions."""
import csv
import numpy as np
from matplotlib import pyplot as plt
from .spatial_check import OUT
from .spatial_representation import WIDTHS


def plot():
    with (OUT/'representation.csv').open() as src:
        rows = list(csv.DictReader(src))
    fig, axes = plt.subplots(1,2,figsize=(10,4.7))
    for ax, phase, title in zip(axes, ('dry_recovery','strip'),
                               ('After drought and 180 days of recovery',
                                'During drought with a 25 cm wet strip')):
        for mode, name, color, marker in [('continuous','Continuous density','#235b91','o'),
                                         ('cell','Cell-bound buds','#ba5227','s'),
                                         ('territory','Fixed 50 cm territories','#08785e','^')]:
            groups = [[float(r['total']) for r in rows if r['phase']==phase and
                       r['mode']==mode and float(r['grid_m'])==width] for width in WIDTHS]
            x = np.arange(len(WIDTHS))
            ax.fill_between(x,np.min(groups,axis=1),np.max(groups,axis=1),color=color,alpha=.12)
            ax.plot(x,np.mean(groups,axis=1),label=name,color=color,marker=marker,
                    linestyle='--' if mode=='cell' else '-',linewidth=2)
        ax.set_xticks(x,['12.5','25','50','100'])
        ax.set_xlabel('Water cell width (cm)')
        ax.set_title(title,fontsize=11)
        ax.spines[['top','right']].set_visible(False)
        ax.grid(axis='y',alpha=.2)
    fig.supylabel('Mean shoot biomass (g/m²)')
    fig.legend(*axes[0].get_legend_handles_labels(),loc='upper center',ncol=3,frameon=False)
    fig.tight_layout(rect=(0,0,1,.90))
    fig.savefig(OUT/'representation.png',dpi=150)


if __name__ == '__main__':
    plot()

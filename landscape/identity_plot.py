"""Track the initially rare label through establishment and recovery."""
import csv
import numpy as np
from matplotlib import pyplot as plt
from .spatial_check import OUT
from .bud_resolution import SIZES


def plot():
    with (OUT/'population_identity.csv').open() as source:
        rows = [r for r in csv.DictReader(source) if float(r['start']) == .05]
    fig, axes = plt.subplots(1, 3, figsize=(11, 4))
    for mode, color, offset, name in [('pooled','#146f66',-.18,'Passive label'),
                                      ('separate','#b25125',.18,'Separate population')]:
        for i, phase in enumerate(('established','dry_1800','restored_1800')):
            values = []
            for unit in SIZES:
                sample = [r for r in rows if r['mode']==mode and r['phase']==phase
                          and float(r['unit'])==unit]
                if i == 2:
                    values.append(sum(float(r['share'])>0 for r in sample))
                else:
                    values.append(sum(int(r['tagged_buds']) for r in sample))
            bars = axes[i].bar(np.arange(3)+offset, values, width=.34, color=color, label=name)
            axes[i].bar_label(bars, padding=3, fontsize=9)
    for ax, title, ylabel in zip(axes, ('After establishment','After 1,800 dry days',
                                        'After 180 wet days'),
                                 ('Completed buds','Surviving buds','Landscapes with shoots (of 12)')):
        ax.set_title(title)
        ax.set_ylabel(ylabel)
        ax.set_xticks(range(3), ['5','10','20'])
        ax.set_xlabel('Bud mass (mg)')
        ax.spines[['right','top']].set_visible(False)
        ax.margins(y=.13)
    fig.legend(*axes[0].get_legend_handles_labels(),loc='upper center',ncol=2,frameon=False)
    fig.tight_layout(rect=(0,0,1,.89))
    fig.savefig(OUT/'population_identity.png',dpi=150)


if __name__ == '__main__':
    plot()

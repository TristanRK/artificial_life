"""Plot resident history effects from cycle-end censuses."""
import csv
import numpy as np
from matplotlib import pyplot as plt
from .spatial_check import OUT
from .rarity import HABITATS


def plot():
    with (OUT/'introductions.csv').open() as source:
        rows = list(csv.DictReader(source))
    fig, axes = plt.subplots(2, 2, figsize=(9, 6), sharex=True, sharey=True)
    for ax, habitat in zip(axes.flat, HABITATS):
        for arrival, color, name in [('fast', '#137668', 'Saver established first'),
                                     ('saver', '#b75521', 'Fast established first')]:
            series = [r for r in rows if r['habitat']==habitat and r['arrival']==arrival]
            cycles = sorted(set(int(r['cycle']) for r in series))
            values = np.array([[100*float(r['fast'])/(float(r['fast'])+float(r['saver']))
                                for r in series if int(r['cycle'])==c] for c in cycles])
            ax.fill_between(cycles, values.min(1), values.max(1), color=color, alpha=.2)
            ax.plot(cycles, np.median(values, axis=1), color=color, label=name, lw=2)
        ax.set_title('Uniform · mosaic water budget' if habitat=='uniform' else habitat.capitalize())
        ax.set(ylim=(-4,104), xlim=(0,30))
        ax.grid(axis='y', alpha=.2)
        ax.spines[['top','right']].set_visible(False)
    fig.supylabel('Fast share of shoot biomass (%)')
    fig.supxlabel('Cycles since introduction')
    fig.legend(*axes.flat[0].get_legend_handles_labels(), loc='upper center', ncol=2, frameon=False)
    fig.tight_layout(rect=(0,0,1,.94))
    fig.savefig(OUT/'introductions.png', dpi=150)


if __name__ == '__main__':
    plot()

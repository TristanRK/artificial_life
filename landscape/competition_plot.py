"""Render the competition census at the end of each wet period."""
import csv
import numpy as np
from matplotlib import pyplot as plt
from .spatial_check import OUT


def plot():
    with (OUT/'competition.csv').open() as source:
        rows = list(csv.DictReader(source))
    fig, axes = plt.subplots(2, 2, figsize=(9, 6), sharex=True, sharey=True)
    for ax, habitat in zip(axes.flat, ('wet', 'seasonal', 'mosaic', 'neutral')):
        for start, color, name in [('mixed_fast', '#117266', '5% fast'),
                                   ('equal', '#3851a3', '50% fast'),
                                   ('mixed_saver', '#b8551b', '95% fast')]:
            values = []
            for cycle in range(11):
                sample = [r for r in rows if r['habitat'] == habitat and
                          r['start'] == start and int(r['day']) == cycle*360]
                fast = np.array([float(r['fast']) for r in sample])
                saver = np.array([float(r['saver']) for r in sample])
                values.append(100*fast/(fast+saver))
            ax.fill_between(range(11), np.min(values, axis=1), np.max(values, axis=1),
                            color=color, alpha=.18)
            ax.plot(np.median(values, axis=1), color=color, label=name, lw=2)
        ax.set_title(habitat.capitalize() if habitat != 'neutral' else 'Wet · identical traits')
        ax.set(ylim=(-3, 103), xlim=(0, 10))
        ax.spines[['right', 'top']].set_visible(False)
        ax.grid(axis='y', alpha=.2)
    fig.supylabel('Fast population share of shoots (%)')
    fig.supxlabel('Completed 360-day cycles')
    fig.legend(*axes.flat[0].get_legend_handles_labels(), loc='upper center',
               ncol=3, frameon=False)
    fig.tight_layout(rect=(0, 0, 1, .94))
    fig.savefig(OUT/'competition.png', dpi=150)


if __name__ == '__main__':
    plot()

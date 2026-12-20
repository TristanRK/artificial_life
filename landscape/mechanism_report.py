"""Verify archived H04 controls and plot the H04b result."""
import csv
import numpy as np
from .mechanisms import OUT, TRIALS


def series():
    with OUT.open() as f:
        rows = list(csv.DictReader(f))
    with OUT.with_name('coexistence.csv').open() as f:
        old = {(r['trial'], int(r['seed']), int(r['year'])): r for r in csv.DictReader(f)}
    data = {}
    for trial in TRIALS:
        for group in ('shallow', 'deep'):
            values = np.zeros((5, 15))
            for r in rows:
                if r['trial'] == trial and r['group'] == group:
                    values[int(r['seed']), int(r['year'])-1] += float(r['living'])*int(r['cells'])/144
            if trial in ('baseline', 'equal'):
                key = 'mixed' if trial == 'baseline' else trial
                expected = [[float(old[key, s, y][group+'_mass']) for y in range(1, 16)]
                            for s in range(5)]
                np.testing.assert_allclose(values, expected, rtol=1e-12, atol=0)
            data[trial, group] = values
    return data


def main():
    import matplotlib.pyplot as plt
    data = series()
    years = np.arange(1, 16)
    fig, axes = plt.subplots(2, 2, figsize=(10, 6), sharex=True, sharey=True)
    titles = ['Both mechanisms differ (baseline)', 'Only uptake differs',
              'Only regrowth differs', 'Identical root weights']
    for ax, t, title in zip(axes.flat, TRIALS, titles):
        for group, color, style in [('deep', '#135e73', '-'), ('shallow', '#c34b16', '--')]:
            values = data[t, group]
            ax.fill_between(years, values.min(0), values.max(0), color=color, alpha=.12)
            ax.plot(years, np.median(values, axis=0), style, color=color, lw=2.3, label=group.title())
        ax.set_title(title, loc='left', fontsize=12)
        ax.set(ylim=(0, 50), xlim=(1, 15), xticks=[1, 5, 10, 15])
        ax.spines[['top', 'right']].set_visible(False)
        ax.grid(axis='y', alpha=.2)
    axes[0, 0].legend(frameon=False)
    fig.supylabel('Year-end living dry mass (g/m²)', fontsize=11)
    fig.supxlabel('Model year   ·   Lines show medians and shading spans five weather seeds', fontsize=11)
    fig.tight_layout()
    fig.savefig(OUT.with_suffix('.png'), dpi=150)


if __name__ == '__main__':
    main()

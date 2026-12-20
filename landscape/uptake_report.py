"""Verify H04b.2 controls and chart the new root-capacity sweep."""
import csv
import numpy as np
from .robustness import OUT
from .uptake import MODES


def load():
    with OUT.with_name('uptake.csv').open() as f:
        rows = list(csv.DictReader(f))
    lookup = {}
    for path in (OUT, OUT.with_name('followup.csv')):
        with path.open() as f:
            for r in csv.DictReader(f):
                lookup[r['name'], r['seed'], r['year']] = r
    series = {mode: np.full((3, 15, 3), np.nan) for mode in MODES}
    for r in rows:
        if (r['terrain'], r['size'], r['steps'], r['newcomer']) != ('0','12','1','none'):
            continue
        mode, seed, year = r['mode'], r['seed'], r['year']
        keys = ('shallow', 'deep', 'shared')
        values = [float(r[k]) for k in keys]
        series[mode][int(seed), int(year)-1] = values
        if mode in ('fixed', 'full'):
            control = lookup['baseline' if mode=='fixed' else 'extended_1.0', seed, year]
            np.testing.assert_allclose(values, [float(control[k]) for k in keys],
                                       rtol=1e-12, atol=0)
    if not all(np.isfinite(v).all() for v in series.values()):
        raise ValueError('Incomplete primary comparison')
    return series


def main():
    import matplotlib.pyplot as plt
    series = load()
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    x = np.arange(1, 16)
    labels = ['Fixed', 'Unrestricted', '12, fixed split', '6', '12', '24']
    colors = ['#49565c', '#805291', '#bc641a', '#cb413b', '#007e71', '#3477bb']
    for mode, label, colour in zip(MODES, labels, colors):
        values = series[mode]
        print(mode, np.median(values[:, -1], axis=0))
        for ax, i in zip(axes, (0, 1)):
            ax.plot(x, np.median(values[:, :, i], axis=0), color=colour, label=label,
                    linestyle='--' if mode in ('fixed','full','capped') else '-')
            ax.set(xlim=(1, 15), ylim=(0, 50), xticks=[1, 5, 10, 15])
            ax.spines[['top', 'right']].set_visible(False)
            ax.grid(axis='y', alpha=.2)
    for ax, title in zip(axes, ('Shallow-rooted group','Deep-rooted group')):
        ax.set_title(title, loc='left')
    fig.supylabel('Median living mass (g/m²)', fontsize=11)
    fig.supxlabel('Year   ·   Numbers indicate extraction ceilings at full cover (mm/day)', fontsize=10)
    fig.legend(*axes[0].get_legend_handles_labels(), loc='upper center', ncol=6, frameon=False)
    fig.tight_layout(rect=(0, 0, 1, .91))
    fig.savefig(OUT.with_name('uptake.png'), dpi=150)


if __name__ == '__main__':
    main()

"""Summarise H04b.2. Run python3 -m landscape.robustness_report."""
import csv
from itertools import chain
import numpy as np
from .robustness import OUT, suite, numerics, followup

TRACE = .01


def load():
    data = {}
    for path in (OUT, OUT.with_name('numerics.csv'), OUT.with_name('followup.csv')):
        with path.open() as f:
            for row in csv.DictReader(f):
                key = row.pop('name'), int(row.pop('seed'))
                data.setdefault(key, []).append({k: float(v) for k, v in row.items()})
    for case in chain(suite(), numerics(), followup()):
        rows = data[case.name, case.seed]
        if [r['year'] for r in rows] != list(range(1, case.years+1)):
            raise ValueError(f'Incomplete trial {case}')
    with OUT.with_name('coexistence.csv').open() as f:
        for old in csv.DictReader(f):
            seed = int(old['seed'])
            if old['trial'] == 'mixed' and seed < 3:
                row = data['baseline', seed][int(old['year'])-1]
                for group in ('shallow', 'deep'):
                    np.testing.assert_allclose(row[group], float(old[group+'_mass']),
                                               rtol=1e-12, atol=0)
    for seed in range(3):
        for short, long in [('half', 'extended_0.5'), ('full', 'extended_1.0')]:
            if data[short, seed] != data[long, seed][:10]:
                raise ValueError('Extended trial diverged')
    return data


def diagnostics(data):
    for (name, seed), rows in data.items():
        tail = rows[-5:]
        persists = [all(r[g] >= TRACE for r in tail) for g in ('shallow', 'deep')]
        status = ('both below persistence criterion', 'shallow only', 'deep only',
                  'both persist')[int(persists[0])+2*int(persists[1])]
        recovery = ''
        if name == 'drought':
            control = data['baseline', seed]
            recovery = next((i+1 for i in range(2, len(rows)-1)
                             if all(abs(rows[j]['wet_mean']-control[j]['wet_mean'])
                                    <= .1*control[j]['wet_mean'] for j in (i, i+1))), 'unobserved')
        result = dict(name=name, seed=seed, years=len(rows), final_five=status,
                      min_shared=min(r['shared'] for r in tail), recovery_year=recovery)
        for group in ('shallow', 'deep'):
            values = np.array([r[group] for r in rows])
            result[group+'_first_low'] = next((i+1 for i, x in enumerate(values)
                                              if x < TRACE), '')
            result[group+'_trend'] = np.polyfit(np.arange(5), values[-5:], 1)[0]
            result[group+'_amplitude'] = np.mean([r[group+'_peak']-r[group+'_min']
                                                   for r in tail])
        yield result


def plot(data):
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharex=True)
    for ax, key, title in zip(axes, ('shallow', 'shared'),
                              ('Shallow group · living mass (g/m²)', 'Cells with both groups (%)')):
        for name, label, colour in [('baseline', 'Fixed', '#a3401f'),
                                    ('extended_0.5', '50% redirected', '#116979'),
                                    ('extended_1.0', '100% redirected', '#65549c')]:
            series = np.array([[r[key] for r in data[name, s][:30]] for s in range(3)])
            if key == 'shared':
                series *= 100
            x = np.arange(1, 31)
            ax.fill_between(x, series.min(0), series.max(0), color=colour, alpha=.12)
            ax.plot(x, np.median(series, axis=0), color=colour, label=label, lw=2)
        ax.set_title(title, loc='left', fontsize=12)
        ax.set(xlim=(1, 30), ylim=(0, None), xticks=[1, 5, 10, 15, 20, 25, 30])
        ax.spines[['top', 'right']].set_visible(False)
        ax.grid(axis='y', alpha=.2)
    axes[0].legend(frameon=False, loc='upper right')
    fig.supxlabel('Year   ·   Median and range across three weather sequences', fontsize=11)
    fig.tight_layout()
    fig.savefig(OUT.with_suffix('.png'), dpi=150)


def main():
    data = load()
    rows = list(diagnostics(data))
    with OUT.with_name('indicators.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print(len(rows), 'runs,', sum(map(len, data.values())), 'years')
    plot(data)


if __name__ == '__main__':
    main()

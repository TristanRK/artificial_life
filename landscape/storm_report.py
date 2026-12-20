"""Generate H04b.5 comparison plots from storm_check outputs."""
import csv
import numpy as np
from .spatial_check import OUT


def read(name):
    with (OUT/name).open() as f:
        return list(csv.DictReader(f))


def main():
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    records = read('storm_seasons.csv')
    for hours, color in [(1,'#ac512d'), (12,'#006c69')]:
        event = read(f'storm_{hours}h.csv')
        time = np.array([0]+[int(r['second']) for r in event])/3600
        for ax, key in zip(axes, ('export', 'infiltration')):
            values = [0]+[float(r[key]) for r in event]
            ax.plot(time, values, label=f'{hours} h rain', color=color, lw=2)
            ax.set(xlim=(0, 16), xticks=[0,4,8,12,16], ylim=(0,20),
                   xlabel='Hours since rain began')
        medians = []
        for scale in (1,4,12):
            rows = [r for r in records if int(r['scale'])==scale
                    and int(r['year'])==3 and int(r['hours'])==hours]
            if len(rows)!=3:
                raise ValueError('Missing seasonal trials')
            medians.append(np.median([float(r['peak_shoots']) for r in rows]))
            print(hours, scale, 'peak', medians[-1], 'entry',
                  np.median([float(r['infiltration']) for r in rows]))
        axes[2].bar(np.arange(3)+(-.18 if hours==1 else .18), medians, width=.36, color=color)
    axes[2].set(xticks=[0,1,2], xticklabels=['1×','4×','12×'], xlabel='Soil entry rate multiplier')
    for ax, title in zip(axes, ('Cumulative runoff (mm)', 'Cumulative infiltration (mm)',
                                'Year 3 peak shoots (g/m²)')):
        ax.set_title(title, loc='left', fontsize=12)
        ax.spines[['top','right']].set_visible(False)
        ax.set_axisbelow(True)
        ax.grid(axis='y', alpha=.2)
    axes[0].legend(frameon=False, loc='center right')
    fig.tight_layout()
    fig.savefig(OUT/'storm.png',dpi=150)


if __name__ == '__main__':
    main()

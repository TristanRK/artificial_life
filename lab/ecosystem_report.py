"""Recreate the readiness comparison from the recorded trials."""
import csv
import numpy as np
from matplotlib import pyplot as plt
from landscape.spatial_check import OUT


def plot():
    with (OUT/'ecosystem_validation.csv').open() as source:
        records = list(csv.DictReader(source))
    fig, axes = plt.subplots(1, 3, figsize=(11, 4.1), sharey=True)
    for ax, n in zip(axes, (12, 24, 48)):
        for label, color, event in [('Control', '#234d75', 'intact'),
                                    ('Clearance and drought', '#bb4d22', 'combined')]:
            sample = [r for r in records if int(r['n']) == n and r['event'] == event
                      and r['strategy']=='saver' and r['season']=='wet']
            years = range(2, 7)
            values = np.array([[100*float(r['gap_active']) for r in sample
                                if int(r['year'])==year] for year in years])
            ax.fill_between(years, values.min(1), values.max(1), alpha=.15, color=color)
            ax.plot(years, np.median(values, axis=1), marker='o', color=color, label=label)
        ax.set(xticks=years, title=f'{n} × {n} grid', ylim=(-5,105))
        ax.spines[['top','right']].set_visible(False)
        ax.grid(axis='y', alpha=.2)
    axes[0].set_ylabel('Central area with saver shoots (%)')
    fig.supxlabel('Year at wet-season end · rain resumes in year 4')
    fig.legend(*axes[0].get_legend_handles_labels(), loc='upper center', ncol=2, frameon=False)
    fig.tight_layout(rect=(0,0,1,.90))
    fig.savefig(OUT/'ecosystem_validation.png',dpi=150)


if __name__=='__main__':
    plot()

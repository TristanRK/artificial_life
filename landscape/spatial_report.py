"""Generate the H04b.4 routing comparison after spatial_check."""
import csv
import numpy as np
from .spatial_check import OUT


def main():
    import matplotlib.pyplot as plt
    with (OUT/'sheet_events.csv').open() as f:
        events = list(csv.DictReader(f))
    with (OUT/'sheet_seasons.csv').open() as f:
        seasons = list(csv.DictReader(f))
    fig, (left,right) = plt.subplots(1,2,figsize=(10,4))
    for duration, color in [('60','#006c69'), ('300','#8d5194')]:
        rows = [r for r in events if r['seconds']==duration and r['mode']=='strict']
        left.plot([float(r['dx']) for r in rows], [float(r['mae']) for r in rows],
                  'o-', color=color, label=duration+' seconds')
    left.set(title='25 mm pulse · depth map error', ylabel='Mean absolute error (mm)',
             xticks=[8,4,2,1], xlim=(8.25,.75), ylim=(0,3))
    for mode, label, color in [('sheet','Sheet flow','#006c69'),('legacy','Original','#ac512d')]:
        values = np.array([[float(r['export']) for r in seasons
                            if r['mode']==mode and r['year']=='3' and float(r['dx'])==dx]
                           for dx in (8,4,2)])
        right.plot([8,4,2],np.median(values,axis=1),'o-',label=label,color=color)
        right.fill_between([8,4,2],values.min(axis=1),values.max(axis=1),color=color,alpha=.15)
    right.set(title='Three years · cumulative outlet flow', ylabel='Export (mm)',
              xticks=[8,4,2], xlim=(8.25,1.75), ylim=(0,None))
    for ax in (left,right):
        ax.set_xlabel('Cell width (m)')
        ax.legend(frameon=False)
        ax.spines[['top','right']].set_visible(False)
        ax.grid(axis='y',alpha=.2)
    fig.tight_layout()
    fig.savefig(OUT/'sheet.png',dpi=150)


if __name__ == '__main__':
    main()

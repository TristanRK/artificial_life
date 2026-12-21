"""Plot matched-site comparisons. Run after landscape.heterogeneity."""
import csv
import numpy as np
from .field_sites import OUT


def main():
    import matplotlib.pyplot as plt
    with (OUT/'site_summary.csv').open() as f:
        summary = list(csv.DictReader(f))
    with (OUT/'site_errors.csv').open() as f:
        errors = list(csv.DictReader(f))
    fig,(left,right) = plt.subplots(1,2,figsize=(11,4.6))
    matched = [r for r in summary if r['variant']=='matched']
    values = [float(matched[0]['base_factor'])]+[float(r['added_factor']) for r in matched]
    labels = ['Texture','+ density','+ carbon','+ both']
    left.barh(labels,values,color=['#82959a','#477587','#477587','#007f71'])
    left.invert_yaxis()
    left.set_xlim(0,2.8)
    for i,v in enumerate(values):
        left.text(v+.04,i,f'{v:.2f}×',va='center')
    left.set_xlabel('Typical multiplicative error · lower is better')
    left.set_title('Same 278 tests, 17 locations',loc='left')
    rows = [r for r in errors if r['variant']=='primary' and r['feature']=='density+carbon']
    delta = sorted(float(r['added_log'])-float(r['base_log']) for r in rows)
    right.bar(np.arange(len(delta)),delta,color=['#007f71' if v<0 else '#bb542f' for v in delta])
    right.axhline(0,color='#364848',lw=.9)
    right.set_xticks([])
    right.set_xlabel('One bar per held-out location')
    right.set_ylabel('Change in mean absolute log error')
    right.set_title('Adding both helped 11 locations and hurt 6',loc='left')
    for ax in (left,right):
        ax.spines[['right','top']].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT/'sites.png',dpi=150)


if __name__=='__main__':
    main()

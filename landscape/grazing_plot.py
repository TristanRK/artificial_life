"""Visualise fixed-cell trials at the reference stubble setting."""
import csv
from matplotlib import pyplot as plt
import numpy as np
from .spatial_check import OUT


def plot():
    fig, axes = plt.subplots(1,3,figsize=(11,4))
    for i,(filename,key,title) in enumerate([
            ('landscape','shoots','Local shoots (g/m²)'),
            ('intake','intake_kg','Intake (kg dry matter/day)'),
            ('intake','reserve_mj','Energy buffer (MJ)')]):
        with (OUT/('grazer_'+filename+'.csv')).open() as source:
            rows = [r for r in csv.DictReader(source) if int(r['residual'])==10
                    and r.get('name','0')=='0']
        ax = axes[i]
        for size,label,color in [('0','Ungrazed','#397354'),('1','One grazer','#2e5987'),
                                 ('4','Four grazers','#bd552b')]:
            if i and size=='0':
                continue
            days = range(1,31 if i==0 else 9)
            values = np.array([[float(r[key]) for r in rows if r['count']==size
                                and int(r['day'])==120+d] for d in days])
            ax.fill_between(days,values.min(1),values.max(1),color=color,alpha=.14)
            ax.plot(days,np.median(values,axis=1),color=color,label=label,lw=2)
        ax.set(title=title,xlabel='Feeding day')
        ax.spines[['top','right']].set_visible(False)
        ax.grid(axis='y',alpha=.2)
    fig.legend(*axes[0].get_legend_handles_labels(),loc='upper center',ncol=3,frameon=False)
    fig.tight_layout(rect=(0,0,1,.9))
    fig.savefig(OUT/'grazing.png',dpi=150)


if __name__=='__main__':
    plot()

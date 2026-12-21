"""Verify H04b.5 controls and plot field and simulation comparisons."""
import csv
import numpy as np
from .soil_fit import MINUTES, OBSERVED, TRAIN, fit, empirical
from .spatial_check import OUT


def main():
    import matplotlib.pyplot as plt
    with (OUT/'soil_seasons.csv').open() as f:
        trials = list(csv.DictReader(f))
    with (OUT/'storm_seasons.csv').open() as f:
        prior = {(r['seed'],r['hours'],r['year']): r for r in csv.DictReader(f)
                 if r['scale']=='1'}
    for row in trials:
        if row['mode']=='baseline':
            ref = prior.pop((row['seed'],row['hours'],row['year']))
            for key in ('export','uptake','peak_shoots'):
                np.testing.assert_allclose(float(row[key]),float(ref[key]),rtol=1e-12,atol=0)
    if prior:
        raise ValueError('Missing control')
    fig,(left,right) = plt.subplots(1,2,figsize=(11,4.3))
    _,pred = fit()
    t = MINUTES/60
    left.axvspan(8,25,color='#eee8dd')
    left.text(9,3,'Held out',color='#665b4f')
    left.scatter(t,OBSERVED,color='#213a3d',s=20,label='FAO measurements',zorder=4)
    left.plot(t,pred[:,1],color='#bb542f',label='Fitted silt scenario')
    left.plot(t,empirical()[-1],color='#037a70',label='Empirical fit',linestyle='--')
    left.set(xlabel='Hours under ponding',ylabel='Cumulative entry (mm)',xlim=(0,25),ylim=(0,75))
    left.set_title('Field test · fit through hour 8',loc='left')
    modes = ['baseline','texture','lower','combined']
    for h,color,offset in [('1','#bb542f',-.18),('12','#037a70',.18)]:
        values = np.array([[float(r['peak_shoots']) for r in trials if r['mode']==mode
                            and r['year']=='3' and r['hours']==h] for mode in modes])
        x = np.arange(4)+offset
        right.bar(x,np.median(values,axis=1),width=.35,color=color,label=h+' h storms')
        right.vlines(x,values.min(axis=1),values.max(axis=1),color='#20353a',linewidth=1.5)
    right.set(xticks=np.arange(4),xticklabels=['Original','Texture','Lower K','+ Cover'],ylim=(0,None),
              ylabel='Peak living shoots (g/m²)')
    right.set_title('Year 3 · median and range across seeds',loc='left')
    for ax in (left,right):
        ax.spines[['top','right']].set_visible(False)
        ax.legend(loc='upper left',frameon=False,fontsize=9)
    fig.tight_layout()
    fig.savefig(OUT/'soil.png',dpi=160)


if __name__ == '__main__':
    main()

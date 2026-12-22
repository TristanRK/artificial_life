"""Plot repeated drought, renewal and patch expansion."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from .field_weather import OUT, read


def plot():
    rows = read('hybrid_cycles.csv')
    fig,(a,b,c) = plt.subplots(1,3,figsize=(12,4.2),layout='constrained')
    x = range(1,13)
    def series(mode,schedule,key):
        return [float(r[key]) for r in rows if r['schedule']==schedule and r['mode']==mode]
    for mode,name,color in [('current','Current','#273f57'),('matched','Hybrid, matched cutoff','#c96c2b'),
                            ('fixed','Hybrid, 0.01 g cutoff','#008276')]:
        a.plot(x,[100*v for v in series(mode,'long','extinct')],label=name,color=color,marker='.')
    a.set_title('56 dry days per cycle')
    a.set_ylabel('Extinct patches (%)')
    for key,name,color in [('formed','Completed buds','#008276'),('recruits','New shoots','#c96c2b'),
                           ('dead','Buds lost','#273f57')]:
        b.plot(x,series('fixed','regular',key),label=name,color=color,marker='.')
    b.set_title('28 dry days · fixed area')
    b.set_ylabel('Mean events per patch')
    for schedule,name,color in [('wet','Wet','#273f57'),('variable','Variable drought','#008276'),
                                ('regular','28 dry days','#c96c2b')]:
        c.plot(x,series('expand',schedule,'area'),label=name,color=color,marker='.')
    c.set_title('Expanding patches')
    c.set_ylabel('Mean footprint (m²)')
    for ax in (a,b,c):
        ax.set_xlabel('Cycle ending with 28 wet days')
        ax.spines[['top','right']].set_visible(False)
        ax.set_xticks([1,3,6,9,12])
        ax.grid(axis='y',alpha=.2)
        ax.legend(frameon=False,fontsize=8)
    fig.savefig(OUT/'hybrid_cycle.png',dpi=150)


if __name__=='__main__':
    plot()

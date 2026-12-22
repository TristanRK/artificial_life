"""Restoration geometry and sampled first active path."""
from statistics import median
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from .corridor_trials import masks, intervention, SHAPE
from .field_weather import OUT,read


def plot():
    data = read('corridor_restore.csv')
    pools,strip = masks(3)
    fig,axes = plt.subplots(3,2,figsize=(10,5.8),width_ratios=[1,2],layout='constrained')
    for i,(name,title) in enumerate([('line','Continuous strip'),('stones','Stepping stones'),
                                     ('edges','Refuge edges')]):
        ax,chart = axes[i]
        water = intervention(pools,strip,name)
        ax.imshow((water+pools).reshape(SHAPE),interpolation='nearest',
                  cmap=matplotlib.colors.ListedColormap(['#f1e6d7','#159576','#243e5b']))
        ax.set_title(title,fontsize=10)
        ax.axis('off')
        chart.axvspan(900,1300,color='#e5eef4')
        for j,(mode,color) in enumerate([('viable','#243e5b'),('adaptive','#159576')]):
            points = [int(r['first']) for r in data if r['shape']==name and r['mode']==mode]
            chart.scatter(points,[j+(k-2.5)*.075 for k in range(len(points))],s=18,color=color)
            mid = median(points)
            chart.plot([mid,mid],[j-.28,j+.28],lw=2,color=color)
            chart.text(170,j,str(int(mid)),ha='right',va='center',color=color,
                       bbox=dict(facecolor='white',edgecolor='none',pad=1))
        chart.set_xlim(0,1300)
        chart.set_ylim(1.5,-.5)
        chart.set_yticks([0,1],['Fixed weights','Adaptive weights'])
        chart.set_xticks([0,300,600,900,1200])
        chart.spines[['top','right','left']].set_visible(False)
        chart.grid(axis='x',alpha=.2)
        if not i:
            chart.set_title('First active path  /  six trials and median',fontsize=10)
    axes[-1,1].set_xlabel('Days since intervention · full watering from day 901')
    fig.suptitle('Equal water budgets across three corridor layouts')
    fig.savefig(OUT/'corridor_resilience.png',dpi=150)


if __name__=='__main__':
    plot()

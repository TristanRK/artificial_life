"""Weekly signed storage contributions and individual probe histories."""
from datetime import date
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as dates
from .field_weather import read, OUT


def plot():
    days = read('deficit_daily.csv')
    weeks = [w for w in read('deficit_weekly.csv') if w['mode']=='baseline']
    fig,axes = plt.subplots(4,1,figsize=(10,9),layout='constrained',sharex=True)
    ax = axes[0]
    starts = [date.fromisoformat(w['start']) for w in weeks]
    bottom = [0.]*len(weeks)
    for key,label,color in [('deep_uptake','Roots','#334760'),('up','Upward','#e59542'),
                            ('drainage','Drainage','#985379'),('down','Downward','#16887b')]:
        values = [float(w[key])*(1 if key=='down' else -1) for w in weeks]
        ax.bar(starts,values,bottom=0 if key=='down' else bottom,width=5,align='edge',
               label=label,color=color)
        bottom = [x+y for x,y in zip(bottom,values)]
    ax.axhline(0,color='black',lw=.6)
    ax.set_title('Stillwater 2020   /   Weekly contributions to deep storage, baseline')
    ax.set_ylabel('Water (mm)')
    ax.legend(ncol=2,loc='lower right',frameon=False)
    for ax,depth in zip(axes[1:],('20','50','100')):
        for mode,label,color in [('baseline','Baseline','#be622a'),('no_deep','Deep uptake off','#16887b')]:
            group = [d for d in days if d['mode']==mode]
            times = [date.fromisoformat(d['date']) for d in group]
            ax.plot(times,[100*float(d['sim'+depth]) for d in group],label=label,color=color)
        ax.plot(times,[100*float(d['obs'+depth] or 'nan') for d in group],
                label='Probe',color='#22334c',lw=1.8)
        ax.set_ylabel(depth+' cm  (%)')
        ax.set_ylim(18,55)
        ax.axhline(23,ls=':',color='#888888')
    axes[1].legend(ncol=3,loc='upper right',frameon=False)
    for ax in axes:
        ax.spines[['top','right']].set_visible(False)
        ax.grid(axis='y',alpha=.15)
    axes[-1].xaxis.set_major_formatter(dates.DateFormatter('%b %d'))
    fig.savefig(OUT/'deficit.png',dpi=140)


if __name__=='__main__':
    plot()

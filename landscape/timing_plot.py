"""Plot water, restart timing and paired shallow persistence."""
from statistics import mean
import matplotlib.pyplot as plt
from .recruit_report import read
from .spatial_check import OUT


def plot():
    trace = read('regrowth_trace.csv')
    summary = read('regrowth_summary.csv')
    fig,axes = plt.subplots(2,2,figsize=(12,8))
    fig.subplots_adjust(left=.085,right=.96,top=.80,bottom=.19,hspace=.48,wspace=.25)
    fig.text(.07,.935,'When does shallow regrowth spend the reserves?',size=19,
             weight='bold',color='#173c31')
    fig.text(.07,.888,'Water and reserve panels show silt-strip means in year one. Occupancy covers all six valleys at year end.')
    left, right = axes[:,0], axes[:,1]
    for ax in (left[0],left[1],right[0]):
        ax.axvspan(180,365,color='#f7eddb')
        ax.set_xlim(0,365)
        ax.set_xticks([1,90,180,270,365])
        ax.set_xlabel('Day of year')
    for ax in axes.flat:
        ax.spines[['top','right']].set_visible(False)
        ax.grid(axis='y',alpha=.2)
    for i,(case,roots,label,color) in enumerate([
            ('native','1','Uptake on','#146957'),('native','0','Uptake off','#b55819'),
            ('swap','1','Uptake on · permissive replay','#5850aa'),
            ('swap','0','Uptake off · restrictive replay','#a83568')]):
        rows = [r for r in trace if r['year']=='1' and r['case']==case and r['roots']==roots]
        days = list(range(5,366,5))
        def series(name):
            return [mean(float(r[name]) for r in rows if int(r['day'])==d) for d in days]
        if i<2:
            for ax,k in zip(left,('upper','lower')):
                ax.plot(days,series(k),color=color,label=label)
        right[0].plot(days,series('reserve'),'--' if i>=2 else '-',color=color,label=label)
        counts = [int(r['occupied']) for r in summary if r['case']==case and
                  r['roots']==roots and r['area']=='all' and r['day']=='365']
        right[1].plot(range(1,6),counts,'--' if i>=2 else '-',color=color,marker='o',label=label)
    for ax,title in zip(axes.flat,('Upper soil water · mm','Shallow reserves · g/m²',
                                    'Lower soil water · mm','Occupied shallow cells · out of 864')):
        ax.set_title(title,loc='left',weight='bold')
    left[0].legend(frameon=False,fontsize=9)
    right[1].legend(loc="upper center",bbox_to_anchor=(.5,-.28),ncol=2,frameon=False,fontsize=8)
    right[1].set_xticks(range(1,6))
    right[1].set_xlabel('Year')
    fig.text(.07,.015,'Uptake refers to deep roots. Dashed lines use the opposite moisture schedule for shallow regrowth. Beige marks the dry season.',fontsize=10)
    fig.savefig(OUT/'regrowth.png',dpi=150)
    plt.close(fig)


if __name__=='__main__':
    plot()

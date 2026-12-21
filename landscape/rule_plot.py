"""Compare year-end shallow occupancy under fixed timing and water rules."""
import matplotlib.pyplot as plt
from .regrowth_rules import WINDOWS, RULES
from .recruit_report import read
from .spatial_check import OUT


def plot():
    rows = [r for r in read('rule_summary.csv') if r['day']=='365' and r['area']=='all']
    fig,axes = plt.subplots(1,4,figsize=(14,5.6),sharey=True)
    fig.subplots_adjust(left=.06,right=.98,top=.72,bottom=.30,wspace=.17)
    fig.text(.055,.91,'When should shallow plants spend their reserves?',fontsize=19,
             weight='bold',color='#183c34')
    fig.text(.055,.84,'Year-end occupancy across six valleys per climate   /   864 cells   /   No seed arrivals')
    for i,(ax,climate,title) in enumerate(zip(axes,['standard','standard','wetter','longer'],
            ['Fixed windows','500 mm · 180 days','750 mm · 180 days','500 mm · 300 days'])):
        names = ['Early 30','Middle 30','Late 30','Spaced 10'] if not i else [
                 'Current','Current × 5 days','Access','Access × 5 days']
        palette = ['#705e39','#404b7e','#218480','#bd4280'] if not i else [
                   '#535f63','#c15c23','#097765','#6b49aa']
        for j,(k,name) in enumerate(zip(WINDOWS if not i else RULES,names)):
            values = {int(r['year']):int(r['occupied']) for r in rows
                      if r['climate']==climate and r['case']==k}
            ax.plot(range(1,6),[values[y] for y in range(1,6)],label=name,
                    color=palette[j],marker='os^x'[j],ls=['-','--','-.',':'][j],lw=2)
        ax.set_xticks(range(1,6))
        ax.set_ylim(-25,890)
        ax.set_title(title,loc='left',weight='bold')
        ax.spines[['top','right']].set_visible(False)
        ax.grid(axis='y',alpha=.2)
        ax.set_xlabel('Year')
        if i<2:
            ax.legend(loc='upper left',bbox_to_anchor=(-.04,-.25),ncol=2 if not i else 4,
                      frameon=False,fontsize=9)
    axes[0].set_ylabel('Occupied shallow cells')
    fig.text(.055,.035,'Fixed windows use the 500 mm, 180-day climate. The last three panels compare immediate and five-consecutive-day rules.')
    fig.savefig(OUT/'rules.png',dpi=150)
    plt.close(fig)


if __name__=='__main__':
    plot()

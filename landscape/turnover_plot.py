"""Compare standing shoots and cumulative allocation in Stillwater."""
from datetime import date
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as dates
from .field_weather import read, OUT


def plot():
    daily = read('turnover_daily.csv')
    fig,axes = plt.subplots(2,2,figsize=(11,7),layout='constrained',sharey='row')
    for j,year in enumerate(('2020','2024')):
        ax = axes[0,j]
        for case,color,label in [('baseline','#24374a','Baseline'),
                                 ('stress_half','#bd642b','Half stress loss'),
                                 ('capacity_double','#158174','Double capacity')]:
            rows = [r for r in daily if r['case']==case and r['date'].startswith(year)]
            ax.plot([date.fromisoformat(r['date']) for r in rows],
                    [float(r['shoots']) for r in rows],label=label,color=color,lw=2)
        ax.xaxis.set_major_formatter(dates.DateFormatter('%b %d'))
        ax.xaxis.set_major_locator(dates.MonthLocator())
        ax.set_title('Stillwater '+year+('  /  shorter replay' if j else ''))
        ax.set_ylim(0,350)
        if j:
            ax.legend(frameon=False,loc='upper right')
        ax = axes[1,j]
        for i,window in enumerate(('to_peak','after_peak')):
            r = next(r for r in read('turnover_windows.csv') if
                     (r['year'],r['case'],r['window'])==(year,'baseline',window))
            ax.bar(i,float(r['new_shoot'])+float(r['restart']),color='#158174',label='Shoot additions' if not i else None)
            ax.bar(i,-float(r['routine']),color='#a65836',label='Routine loss' if not i else None)
            ax.bar(i,-float(r['stress']),bottom=-float(r['routine']),color='#eaab61',
                   label='Stress loss' if not i else None)
            ax.scatter(i,float(r['gain']),color='#24374a',s=45,zorder=3,label='Net change' if not i else None)
        ax.axhline(0,color='#333',lw=.7)
        ax.set_xticks([0,1],['Through peak','After peak'])
        if j:
            ax.legend(frameon=False,loc='upper right',fontsize=8)
    axes[0,0].set_ylabel('Standing shoots (g/m²)')
    axes[1,0].set_ylabel('Baseline shoot budget (g/m²)')
    for ax in axes.flat:
        ax.spines[['top','right']].set_visible(False)
        ax.grid(axis='y',alpha=.16)
        ax.set_axisbelow(True)
    fig.savefig(OUT/'turnover.png',dpi=150)


if __name__=='__main__':
    plot()

"""Plot Hatfield treatment means and model scenario medians."""
import matplotlib.pyplot as plt
from .recruit_report import read
from .spatial_check import OUT


def plot():
    rows = read('hatfield_comparison.csv')
    fig,axes = plt.subplots(2,2,figsize=(10,7),sharex=True,sharey="col")
    fig.subplots_adjust(top=.77,bottom=.17,hspace=.35,left=.1,right=.96)
    fig.text(.07,.92,'How closely do simulated harvests match Hatfield?',weight='bold',size=18,color='#183d32')
    fig.text(.07,.86,'Grass dry matter in g/m²   /   Field treatment means and model scenario medians')
    for ax,(year,season) in zip(axes.flat,[(y,s) for y in ('2016','2017') for s in ('spring','summer')]):
        for rule,name,color,style in [('native','Current rule','#1a795f','o-'),('access','Access rule','#af551e','x--')]:
            sub = [r for r in rows if r['year']==year and r['season']==season and r['rule']==rule]
            x = [int(r['cut']) for r in sub]
            if rule=='native':
                se = {('2016','spring'):8.2,('2016','summer'):25.43,
                      ('2017','spring'):5.77,('2017','summer'):14.73}
                ax.errorbar(x,[float(r['field']) for r in sub],yerr=se[year,season],
                            fmt='s-',capsize=3,color='#28324e',lw=2,label='Field ± 1 SE')
            ax.plot(x,[float(r['simulated']) for r in sub],style,color=color,label=name)
        ax.set_title(f'{year}/{int(year)-1999} · {season}',loc='left',weight='bold')
        ax.spines[['right','top']].set_visible(False)
        ax.grid(axis='y',alpha=.2)
        ax.set_xticks(x)
        ax.tick_params(labelleft=True)
        ax.set_ylim(0,90 if season=="spring" else 260)
    for ax in axes[1]:
        ax.set_xlabel('Rainfall reduction (%)')
    fig.legend(*axes[0,0].get_legend_handles_labels(),loc='lower center',ncol=3,frameon=False)
    fig.savefig(OUT/'hatfield.png',dpi=150)
    plt.close(fig)


if __name__=='__main__':
    plot()

"""Compare stress timing under matched supply schedules."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from .field_weather import read, OUT


def plot():
    rows = read('drought_daily.csv')
    fig,axes = plt.subplots(1,3,figsize=(12,4.6),layout='constrained',sharey=True)
    for ax,key,title in zip(axes,('14','split','56'),('14 dry days','7 dry, 7 wet, 7 dry','56 dry days')):
        for mode,label,color in [('baseline','Immediate','#283954'),('half','Half rate','#a064a0'),
                                 ('threshold','Delayed loss','#168b81'),('buffer','Combined + reserves','#d27927')]:
            group = [r for r in rows if r['pattern']==key and r['mode']==mode][13:]
            ax.plot([int(r['day'])-14 for r in group],[float(r['shoot']) for r in group],
                    lw=2,color=color,label=label)
        for i,r in enumerate(group):
            if int(r['dry']):
                ax.axvspan(i-1,i,color='#f7ebd8',lw=0,zorder=-1)
        ax.axhline(float(group[0]['shoot']),ls=':',color='#636363')
        ax.set_title(title)
        ax.set_xlabel('Days since stress began')
        ax.spines[['top','right']].set_visible(False)
        ax.set_ylim(0,160)
    axes[0].set_ylabel('Shoots (g/m²)')
    axes[2].legend(frameon=False,loc='upper left')
    fig.suptitle('Drought and recovery  /  shaded days have restricted water supply')
    fig.savefig(OUT/'stress_recovery.png',dpi=150)


if __name__=='__main__':
    plot()

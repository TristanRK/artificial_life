"""Draw observed and reconstructed environmental histories."""
from datetime import date
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as dates
from .field_weather import OUT, read
from .hatfield import RAIN


def plot():
    fig, axes = plt.subplots(3, 1, figsize=(10, 9), layout='constrained')
    ax = axes[0]
    weather = read('hatfield_weather.csv')
    months = [f'{y+(m<9)}-{m:02}' for y in RAIN for m in (9,10,11,12,1,2)]
    totals = [sum(float(r['rain_mm']) for r in weather if r['date'].startswith(m)) for m in months]
    ax.bar([i-.2 for i in range(12)], sum(RAIN.values(),()), .4, color='#23364a',label='Field figure (approx.)')
    ax.bar([i+.2 for i in range(12)], totals,.4,color='#299b91',label='NASA POWER')
    ax.set_xticks(range(12),[date.fromisoformat(m+'-01').strftime("%b ’%y") for m in months])
    ax.axvline(5.5,color='#999999',ls=':')
    ax.set_ylabel('Rainfall (mm)')
    ax.set_title('Hatfield   /   Spring and summer rainfall',loc='left')
    ax.legend(frameon=False,loc='upper right')
    rows = read('stillwater_replay.csv')
    for ax, layer, depth in zip(axes[1:],('upper','lower'),('0–20','20–100')):
        for i,(name,color) in enumerate(zip(('Loamy sand','Silt','Silty clay'),('#ca692f','#218f87','#8060ac'))):
            part = [r for r in rows if r['layer']==layer and r['soil']==str(i) and r['mode']=='weather']
            days = [date.fromisoformat(r['date']) for r in part]
            ax.plot(days,[100*float(r['simulated']) for r in part],label=name,color=color)
        ax.plot(days,[100*float(r['observed'] or 'nan') for r in part],label='Probe estimate',color='#23364a',lw=2)
        ax.set_title(f'Stillwater   /   {depth} cm with daily reference demand, 2022',loc='left')
        ax.xaxis.set_major_formatter(dates.DateFormatter('%b %d'))
        ax.set_ylabel('Water by volume (%)')
        ax.set_ylim(0,55)
    axes[1].legend(frameon=False,ncol=4,loc='upper right')
    for ax in axes:
        ax.spines[['top','right']].set_visible(False)
        ax.set_axisbelow(True)
        ax.grid(axis='y',alpha=.18)
    fig.savefig(OUT/'environment.png',dpi=160)


if __name__=='__main__':
    plot()

"""Render the full holdout and delayed-start replay separately."""
from datetime import date
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as dates
from .field_weather import read, OUT
from .field_replay import layers


def plot():
    fig,axes = plt.subplots(2,2,figsize=(11,6),sharey=True,layout='constrained')
    for j,(file,year,first) in enumerate((('validation',2020,0),('short',2024,33))):
        rows = read(file+'_trace.csv')
        initial = layers(read(f'stillwater_{year}.csv')[first])
        for i,layer in enumerate(('upper','lower')):
            ax = axes[i,j]
            ax.axhline(initial[i]*100,color='#80878d',ls=':',label='Initial value')
            for model,color in [('free','#cf7029'),('restricted','#147e85')]:
                group = [r for r in rows if r['layer']==layer and r['boundary']==model]
                days = [date.fromisoformat(r['date']) for r in group]
                ax.plot(days,[100*float(r['predicted']) for r in group],color=color,label=model.title())
            ax.plot(days,[100*float(r['observed'] or 'nan') for r in group],color='#172946',label='Probes')
            if not i:
                ax.set_title(('2020  /  Full evaluation','2024  /  Delayed start')[j])
            if not j:
                ax.set_ylabel(('0–20 cm','20–100 cm')[i]+' water (%)')
            ax.set_ylim(0,55)
            ax.xaxis.set_major_locator(dates.MonthLocator())
            ax.xaxis.set_major_formatter(dates.DateFormatter('%b'))
            ax.spines[['top','right']].set_visible(False)
            ax.grid(axis='y',alpha=.2)
    axes[1,0].legend(ncol=2,frameon=False,loc='lower left')
    fig.savefig(OUT/'site_validation.png',dpi=140)


if __name__=='__main__':
    plot()

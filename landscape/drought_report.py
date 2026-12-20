"""Audit complete L02 trajectories before making tables and plots."""
from pathlib import Path
from statistics import median
import csv
import numpy as np
from .drought import OUT, ARMS, HORIZON

DOC = Path('docs/landscape/drought')


def recovery(error):
    """First start and last-window status for 30 days within 10 percent."""
    windows = np.lib.stride_tricks.sliding_window_view(error,30)
    within = np.max(windows,axis=1)<=.1
    return int(within.argmax()) if within.any() else None, int(within[-1])


def write(name, rows):
    with (DOC/f'{name}.csv').open('w') as file:
        writer = csv.DictWriter(file,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def audit(data):
    if len(data)!=len(ARMS)*(HORIZON+1):
        raise ValueError('Incomplete trial')
    if not all(np.isfinite(data[key]).all() for key in data.dtype.names):
        raise ValueError('Nonfinite observations')
    if any(abs(data[key]).max()>1e-7 for key in ('water_residual','plant_residual')):
        raise ArithmeticError('Balance error')
    np.testing.assert_allclose(data['ratio'],data['mean']/data['control'])
    controls = np.full(HORIZON+61,np.nan)
    for d,pulse in ARMS:
        a = data[(data['dry']==d)&(data['pulse']==pulse)]
        np.testing.assert_array_equal(a['day'],np.arange(HORIZON+1))
        ref = controls[d:d+HORIZON+1]
        overlap = np.isfinite(ref)
        np.testing.assert_array_equal(a['control'][overlap],ref[overlap])
        ref[:] = a['control']
        yield d,pulse,a


def main():
    rows,groups,summary,pairs = [],{},[],[]
    pilot = np.genfromtxt(DOC.parent/'results/recovery.csv',names=True,delimiter=',')
    for seed in range(10):
        data = np.genfromtxt(OUT/f'seed-{seed}.csv',names=True,delimiter=',')
        np.testing.assert_equal(data['seed'],seed)
        for d,pulse,a in audit(data):
            if seed==0 and not pulse and d in (7,30,60):
                control = pilot[(pilot['duration']==d)&(pilot['t']>=d)]
                for key in ('ratio','map_error'):
                    np.testing.assert_allclose(a[key][:len(control)],control[key],atol=1e-12,rtol=0)
            mean,end_mean = recovery(abs(a['ratio']-1))
            spatial,end_map = recovery(a['map_error'])
            row = dict(seed=seed,dry=d,pulse=int(pulse),initial_sd=a['sd'][0],
                       initial_soil=a['soil'][0],initial_ratio=a['ratio'][0],
                       min_ratio=a['ratio'].min(),low_day=a['ratio'].argmin(),
                       mean_day=mean,map_day=spatial,mean_end=end_mean,map_end=end_map,
                       year1=a['ratio'][365],year2=a['ratio'][730],year3=a['ratio'][-1],
                       final_map_error=a['map_error'][-1],
                       max_water_error=max(abs(a['water_residual'])),
                       max_plant_error=max(abs(a['plant_residual'])))
            groups.setdefault((d,pulse),[]).append(row)
            rows.append(row)
    for (d,pulse),block in groups.items():
        agg = dict(dry=d,pulse=int(pulse),median_sd=median(r['initial_sd'] for r in block),
                   median_soil=median(r['initial_soil'] for r in block))
        for key in ('mean','map'):
            days = [r[key+'_day'] for r in block if r[key+'_day'] is not None]
            for year in (1,2,3):
                agg[f'{key}_by_{year}']=sum(t+29<=365*year for t in days)
            agg[key+'_median_among_recovered']=median(days) if days else None
            agg[key+'_end']=sum(r[key+'_end'] for r in block)
        for key in ('min_ratio','low_day','year1','year2','year3','final_map_error'):
            agg[key]=median(r[key] for r in block)
        summary.append(agg)
        if pulse:
            for r,base in zip(block,groups[d,False]):
                np.testing.assert_equal(r['seed'],base['seed'])
                np.testing.assert_equal(r['initial_ratio'],base['initial_ratio'])
                delta = None
                if None not in (r['mean_day'],base['mean_day']):
                    delta = r['mean_day']-base['mean_day']
                pairs.append(dict(seed=r['seed'],dry=d,day_shift=delta,
                                  change_year1=r['year1']-base['year1'],
                                  change_year3=r['year3']-base['year3'],
                                  change_map_error=r['final_map_error']-base['final_map_error']))
    write('by_seed',rows)
    write('summary',summary)
    write('pulse',pairs)
    plot(summary,rows)


def plot(summary,rows):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    base = [r for r in summary if not r['pulse']]
    fig,axes = plt.subplots(2,1,figsize=(10,7),layout='constrained')
    colors = ['#155f49','#c7632b','#286897']
    x = np.arange(len(base))
    for j,year in enumerate((1,2,3)):
        axes[0].bar(x+(j-1)*.24,[r[f'mean_by_{year}'] for r in base],
                    width=.23,color=colors[j],label=f'By year {year}')
    axes[0].set(ylabel='Seeds recovered (of 10)',ylim=(0,12))
    axes[0].legend(ncol=3,loc='upper right',frameon=False)
    for j,key in enumerate(('mean','map')):
        for i,b in enumerate(base):
            days = [r[key+'_day'] for r in rows if r['dry']==b['dry'] and not r['pulse']
                    and r[key+'_day'] is not None]
            if days:
                axes[1].scatter(i+(j-.5)*.24+np.linspace(-.04,.04,len(days)),days,
                                s=22,alpha=.6,color=colors[j])
        axes[1].scatter([],[],color=colors[j],label=['Mean biomass','Cellwise map'][j])
    axes[1].legend(frameon=False)
    axes[1].set(ylabel='Days after rainfall returned',xlabel='Consecutive days without rainfall')
    for ax in axes:
        ax.set_xticks(x,[str(r['dry']) for r in base])
        ax.set_xlim(-.6,len(base)-.4)
        ax.grid(axis='y',alpha=.15)
        ax.spines[['top','right']].set_visible(False)
    axes[0].set_title('Mean biomass within 10% of the paired control for 30 days',loc='left')
    axes[1].set_title('First qualifying window · only observed recoveries are plotted',loc='left')
    fig.savefig(DOC/'recovery.png',dpi=150)
    plt.close(fig)


if __name__=='__main__':
    main()

"""Create compact result tables and figures from completed Phase 2A runs."""
import csv
import json
from pathlib import Path
from statistics import median
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from .resilience import OUT
from .persistence import ROOT, ARMS

DOC = Path('docs/landscape/results')
GREEN, RUST, BLUE = '#17644c', '#b64f24', '#286897'


def write(name,rows):
    with (DOC/f'{name}.csv').open('w') as file:
        w = csv.DictWriter(file,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def recovery_time(errors):
    """First start of 30 consecutive days within 10%, indexed from rain restoration."""
    for t in range(len(errors)-29):
        if np.max(errors[t:t+30])<=.1:
            return t
    return None


def resilience():
    data = {}
    for name in ('recovery','histories','cycle'):
        path = OUT/f'{name}.csv'
        (DOC/path.name).write_text(path.read_text())
        data[name] = np.genfromtxt(path,delimiter=',',names=True,dtype=None,encoding='utf8')
    fig,axes = plt.subplots(2,2,figsize=(12,8),layout='constrained')
    rows = []
    for duration,color in zip((7,30,60),(GREEN,BLUE,RUST)):
        a = data['recovery']
        a = a[a['duration']==duration]
        assert np.array_equal(a['t'],np.arange(426))
        a = a[duration:duration+366]
        rows.append(dict(days_dry=duration,at_return=a['ratio'][0],
                         minimum_ratio=a['ratio'].min(),
                         time_to_min_ratio=int(a['ratio'].argmin()),
                         days_to_mean=recovery_time(abs(a['ratio']-1)),
                         days_to_map=recovery_time(a['map_error']),
                         final_ratio=a['ratio'][-1],final_map_error=a['map_error'][-1]))
        axes[0,0].plot(a['ratio']*100,color=color,label=f'{duration} dry days')
        axes[0,1].plot(a['map_error']*100,color=color)
    write('recovery_summary',rows)
    axes[0,0].legend(frameon=False)
    axes[0,0].axhspan(90,110,color=GREEN,alpha=.08)
    axes[0,1].axhspan(0,10,color=GREEN,alpha=.08)
    for ax,title in zip(axes[0],['Mean biomass (% of control)','Cellwise discrepancy (% of control mean)']):
        ax.set(title=title,xlabel='Days since rain returned',xlim=(0,365))
    rows = []
    for ax,hold in zip(axes[1],(250,750)):
        a = data['cycle']
        for direction,color,marker in [('up',BLUE,'o'),('down',RUST,'s')]:
            subset = a[(a['direction']==direction)&(a['hold']==hold)]
            x = np.unique(subset['rain'])
            y = []
            for r in x:
                block = subset[subset['rain']==r]
                assert len(block)==3
                y.append(median(block['sd']))
                rows.append(dict(hold=hold,direction=direction,rain=r,sd=y[-1],
                                 max_abs_drift=max(abs(block['drift']))))
            ax.plot(x,y,marker=marker,color=color,label='Increasing' if direction=='up' else 'Decreasing')
        ax.set(title=f'Spatial SD (g/m²) · {hold} days per level',xlabel='Rainfall (mm/day)')
        ax.legend(frameon=False)
    write('cycle_summary',rows)
    for ax in axes.flat:
        ax.grid(axis='y',alpha=.2)
        ax.spines[['top','right']].set_visible(False)
    fig.suptitle('Drought recovery on 400 m plots   /   Rainfall cycles on 50 m plots',fontsize=16)
    fig.savefig(DOC/'resilience.png',dpi=150)
    plt.close(fig)
    rows = []
    a = data['histories']
    for r in (.85,1.1,1.3):
        for origin in (1.1,1.6):
            block = a[(a['origin']==origin)&(a['rain']==r)]
            end = block[block['t']==2000]
            assert len(end)==3
            rows.append(dict(rain=r,origin=origin,mean=median(end['mean']),sd=median(end['sd']),
                             min_sd=min(end['sd']),max_sd=max(end['sd']),
                             max_sd_drift=max(abs(end['sd']-block[block['t']==1700]['sd']))))
    write('history_summary',rows)


def histories():
    path = OUT/'domain_check.csv'
    (DOC/path.name).write_text(path.read_text())
    data = np.genfromtxt(path, delimiter=',', names=True)
    fig,axes = plt.subplots(1,3,figsize=(12,4),layout='constrained')
    for ax,r,color in zip(axes,(1.1,1.6),(GREEN,BLUE)):
        p = np.load(OUT/f'history-{r}.npy')
        a = data[data['origin']==r]
        np.testing.assert_allclose([p.mean(),p.std()],[a['mean'][-1],a['sd'][-1]])
        image = ax.imshow(p,cmap='YlGn',vmin=0,vmax=25)
        ax.set_title(f'Previously {r} mm/day')
        ax.axis('off')
        axes[2].plot(a['t'],a['sd'],color=color,label=f'From {r}')
    fig.colorbar(image,ax=axes[:2].tolist(),shrink=.75,label='Biomass (g/m²)')
    axes[2].set(xlabel='Days at 1.30 mm/day',ylabel='Spatial SD (g/m²)')
    axes[2].legend(frameon=False)
    fig.suptitle('Same rainfall for 2,000 days · 400 m squares · seed 0')
    fig.savefig(DOC/'history.png',dpi=150)
    plt.close(fig)


def persistence():
    rows,contrasts,snapshots = [],[],[]
    fig,axes = plt.subplots(2,5,figsize=(13,6),layout='constrained')
    for grid in ('base','half','fine','wide'):
        for seed in range(10 if grid=='base' else 1):
            results = {}
            for arm in ARMS:
                folder = ROOT/f'{grid}-{seed}-{arm}'
                a = json.loads((folder/'summary.json').read_text())
                results[arm] = a
                init = np.load(folder/'0.npy')
                if arm=='full':
                    reference = init
                np.testing.assert_array_equal(reference,init)
                pilot = a['metrics']['365']
                rows.append(dict(grid=grid,seed=seed,arm=arm,**pilot,
                                 late_sd=a['final_sd'] if grid=='base' else '',
                                 late_mean=a['final_mean'] if grid=='base' else '',
                                 **a['errors']))
                for t,values in a['metrics'].items():
                    snapshots.append(dict(grid=grid,seed=seed,arm=arm,day=t,**values))
                if grid=='base' and arm=='full':
                    ax = axes.flat[seed]
                    ax.imshow(np.load(folder/'3000.npy')[2],cmap='YlGn',vmin=0,vmax=26)
                    ax.set_title(f'Seed {seed}')
                    ax.axis('off')
            for period in (['365','late'] if grid=='base' else ['365']):
                full,fixed,local,neither = [a['metrics']['365']['sd'] if period=='365'
                    else a['final_sd'] for a in results.values()]
                contrasts.append(dict(grid=grid,seed=seed,period=period,vs_fixed=full-fixed,
                                      vs_local=full-local,vs_neither=full-neither,
                                      joint=full-fixed-local+neither))
    # Compare physical wavelengths rather than fixed bin IDs across domains.
    bands = []
    for grid in ('base','wide'):
        for seed in range(10 if grid=='base' else 1):
            p = np.load(ROOT/f'{grid}-{seed}-full'/'365.npy')[2]
            k = np.fft.fftfreq(len(p),d=2)
            freq = np.hypot(k[:,None],k).ravel()
            power = (abs(np.fft.fft2(p-p.mean()))**2).ravel()
            power[0] = 0
            power /= power.sum()
            order = freq.argsort()
            middle = np.searchsorted(power[order].cumsum(),.5)
            bands.append(dict(grid=grid,seed=seed,median_wavelength=1/freq[order[middle]],
                              fraction_40_60=power[(freq>=1/60)&(freq<=1/40)].sum()))
    write('wavelengths',bands)
    write('l01',rows)
    write('contrasts',contrasts)
    write('snapshots',snapshots)
    fig.suptitle('Day 3000 · Both mechanisms enabled · 400 m square · 0–26 g/m²')
    fig.savefig(DOC/'persistence.png',dpi=140)
    plt.close(fig)


if __name__=='__main__':
    DOC.mkdir(parents=True,exist_ok=True)
    resilience()
    histories()
    persistence()

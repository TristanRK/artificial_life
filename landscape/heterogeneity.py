"""Predict cumulative entry at fixed times. No observed depths in predictors."""
from collections import Counter
import csv
import numpy as np
from .field_sites import OUT, write

FEATURES = ('density','carbon','land','initial','saturation','ksat',
            'density+carbon','density+carbon+land')
CATEGORICAL = ('ring','texture','land')


def predict(train, test, features, target, penalty=.05):
    """Ridge regression of log depth, with equal total weight at each site."""
    rows = train+test
    n = len(train)
    counts = Counter(r['site'] for r in train)
    weights = np.array([1/(len(counts)*counts[r['site']]) for r in train])
    y = np.log([float(r[target]) for r in train])
    intercept = weights@y
    columns = []
    for key in features:
        if key in CATEGORICAL:
            levels = sorted(set(r[key] for r in train))
            block = np.array([[float(r[key]==v) for v in levels] for r in rows])
            block -= weights@block[:n]
            for j,r in enumerate(test,n):
                if r[key] not in levels:
                    block[j] = 0
            columns.extend(block.T)
        else:
            x = np.array([float(r[key]) for r in rows])
            if key=='ksat':
                x = np.log(x)
            x -= weights@x[:n]
            sd = np.sqrt(weights@x[:n]**2)
            if sd>1e-10:
                columns.append(x/sd)
    if not columns:
        return np.full(len(test),intercept)
    design = np.array(columns).T
    x = design[:n]
    beta = np.linalg.solve(x.T@(weights[:,None]*x)+penalty*np.eye(x.shape[1]),
                           x.T@(weights*(y-intercept)))
    return intercept+design[n:]@beta


def compare(rows, feature, variant, target='mm60', group='site', penalty=.05):
    base = ['texture']
    if feature=='texture':
        base = []
    keys = feature.split('+')
    eligible = [r for r in rows if r[target] and all(r[k] for k in keys)]
    if len(set(r[group] for r in eligible))<2:
        return []
    result = []
    for held in sorted(set(r[group] for r in eligible)):
        train = [r for r in eligible if r[group]!=held]
        test = [r for r in eligible if r[group]==held]
        actual = np.log([float(r[target]) for r in test])
        errors = [abs(predict(train,test,f,target,penalty)-actual)
                  for f in (base,base+keys)]
        for site in sorted(set(r['site'] for r in test)):
            mask = [r['site']==site for r in test]
            a,b = (e[mask].mean() for e in errors)
            result.append(dict(variant=variant, feature=feature, site=site, held=held,
                               tests=sum(mask), base_log=a, added_log=b))
    return result


def summarise(results):
    for v, f in dict.fromkeys((r['variant'],r['feature']) for r in results):
        data = [r for r in results if (r['variant'],r['feature'])==(v,f)]
        a,b = [np.mean([r[k] for r in data]) for k in ('base_log','added_log')]
        yield dict(variant=v, feature=f, sites=len(data), tests=sum(r['tests'] for r in data),
                   improved=sum(r['added_log']<r['base_log'] for r in data),
                   base_factor=np.exp(a), added_factor=np.exp(b), log_error_change_pct=100*(b/a-1))


def main():
    with (OUT/'ring_sites.csv').open() as f:
        rows = list(csv.DictReader(f))
    double = [r for r in rows if r['ring']=='1']
    results = []
    for f in ('texture',*FEATURES):
        for variant,options in [('primary',{}),('30min',dict(target='mm30')),
                                ('country',dict(group='country')),('weak',dict(penalty=.01)),
                                ('strong',dict(penalty=.2))]:
            results.extend(compare(double,f,variant,**options))
        results.extend(compare([r for r in double if r['mm60']],f,'matched30',target='mm30'))
        results.extend(compare([r for r in double if r['code'] not in ('216','1516')],f,'unique'))
        results.extend(compare([r for r in double if r['site']!='15'],f,'omit_15'))
        if 'carbon' in f:
            transformed = [dict(r, carbon=str(np.log1p(float(r['carbon']))))
                           for r in double if r['carbon']]
            results.extend(compare(transformed,f,'log_carbon'))
        if f in ('density','carbon','density+carbon'):
            results.extend(compare([r for r in double if r['density'] and r['carbon']],f,'matched'))
        results.extend(compare([r for r in double if r['site']!='68'],f,'omit_CA'))
    results.extend(compare(rows,'ring','pooled'))
    write('site_errors.csv',results)
    write('site_summary.csv',list(summarise(results)))


if __name__=='__main__':
    main()

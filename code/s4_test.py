"""The test written before the download: did the rivers that stopped drying stay wet in 2016-2025?"""
import numpy as np, pandas as pd
CUT = .005 / .0283168                                              # GSIM is rounded to 0.01 m3/s: its zero is anything under 0.005
G = pd.read_csv('data/groups.csv', dtype={'usgs': str}).set_index('usgs'); R = {}; Y = []
for s in G.index:
    try: d = pd.read_csv(f'data/daily/{s}.csv')
    except (FileNotFoundError, pd.errors.EmptyDataError): continue
    if d.empty: continue
    d['value'] = pd.to_numeric(d.value, errors='coerce'); d = d.dropna(subset=['value'])
    d = d.groupby('time').value.max()                              # two sensors on a day: keep the larger flow
    y = d.groupby(d.index.str[:4]).agg(['size', 'min', 'median']); y = y[y['size'] >= 330]
    if len(y): R[s] = (len(y), (y['min'] < CUT).sum(), (y['min'] < CUT).mean(), y['min'].median(), y['median'].median()); Y.append(y.assign(usgs=s))
R = pd.DataFrame(R, index=['years', 'zero_years', 'new', 'typical_min_cfs', 'typical_flow_cfs']).T; G = G.join(R); pd.concat(Y).to_csv('data/new_years.csv')
T = G[G.years >= 7].copy(); T['cell'] = (T.lat // 2).astype(int).astype(str) + '_' + (T.lon // 2).astype(int).astype(str)
cells = T.cell.unique(); by = {k: v for k, v in T.groupby('cell')}
def ratio(t, g, b): t = t[t.group == g]; return t.new.mean() / t[b].mean()
def ci(f):
    rg = np.random.default_rng(1); return f(T), np.percentile([f(pd.concat([by[k] for k in rg.choice(cells, len(cells))])) for _ in range(1000)], [2.5, 97.5])
with open('results/test.txt', 'w') as out:
    def say(*a): print(*a); print(*a, file=out)
    say('gauges with 7 or more new years:', T.group.value_counts().to_dict())
    for g, b in (('stopped', 'before'), ('started', 'middle')):
        t = T[T.group == g]
        say(f'\n{g}: {len(t)} gauges. Years with zero: {t.before.mean():.3f} (1970-94), {t.middle.mean():.3f} (1995-2015), {t.new.mean():.3f} (2016-25). No zero at all in 2016-25: {(t.new == 0).sum()}')
        for name, f in (('ratio', lambda x: ratio(x, g, b)), ('ratio of the "both" group', lambda x: ratio(x, 'both', b)), ('ratio / ratio', lambda x: ratio(x, g, b) / ratio(x, 'both', b))):
            v, (l, h) = ci(f); say(f'  {name}: {v:.3f} [{l:.3f}; {h:.3f}]')
    say('\nSame share of zero years in 1970-94 (stopped and both):')
    for lo, hi in ((.1, .2), (.2, .4), (.4, 1.01)):
        for g in ('stopped', 'both'):
            t = T[(T.group == g) & (T.before >= lo) & (T.before < hi)]; say(f'  {lo}-{hi} {g}: {len(t)} gauges, {t.before.mean():.3f} -> {t.new.mean():.3f}; no zero at all {(t.new == 0).mean():.2f}')
    t = T[T.group == 'stopped']; say('\nstopped: lowest typical yearly minimum (ft3/s)', t.typical_min_cfs.min(), '; median', t.typical_min_cfs.median())
c = ['gauge', 'river', 'lat', 'lon', 'group', 'before', 'middle', 'years', 'zero_years', 'typical_min_cfs', 'typical_flow_cfs']
G.reset_index()[['usgs'] + c].round(3).to_csv('results/gauges.csv', index=False)

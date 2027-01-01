"""Groups, fixed with data up to 2015 only. Also the shared-calendar test for chance."""
import io, zipfile
import numpy as np, pandas as pd
Y0, N, C = 1970, 46, 25                                            # 1970-2015, split at 1995
d = pd.read_parquet('data/years.parquet').dropna(subset=['min', 'median']); d = d[d.year.between(Y0, Y0 + N - 1)]
info = d.groupby('gauge')[['country', 'lat', 'lon']].first()
ix = {g: i for i, g in enumerate(info.index)}
M = np.full((len(info), N), -1, 'i1'); M[[ix[g] for g in d.gauge], d.year.values - Y0] = (d['min'] <= .0005).values

def split(M):
    a, b = M[:, :C], M[:, C:]
    ok = ((a >= 0).sum(1) >= 12) & ((b >= 0).sum(1) >= 12)
    return ok, (a == 1).sum(1), (b == 1).sum(1), (a >= 0).sum(1), (b >= 0).sum(1)
ok, p, q, na, nb = split(M)
us = (info.country == 'US').values

with open('results/chance_shared.txt', 'w') as f:
    runs = [split(np.roll(M, k, 1)) for k in range(N)]
    for name, m in [('world', np.ones(len(info), bool))] + [(c, (info.country == c).values) for c in ('US', 'CA', 'ZA', 'ES', 'AU', 'BR', 'GB', 'FR', 'DE')]:
        v = np.array([((o & (x == 0) & (y >= 3) & m).sum(), (o & (y == 0) & (x >= 3) & m).sum()) for o, x, y, _, _ in runs])
        e = v[:, 1] - v[:, 0]; med = np.median(e)
        print(f'{name}: started {v[0,0]}, stopped {v[0,1]}; share of calendar shifts with a difference as large: {(abs(e - med) >= abs(e[0] - med)).mean():.2f}', file=f)

g = np.where(ok & (q == 0) & (p >= 3), 'stopped', np.where(ok & (p == 0) & (q >= 3), 'started', np.where(ok & (p >= 1) & (q >= 1) & (p + q >= 3), 'both', '')))
info['group'] = g; info['before'] = p / np.maximum(na, 1); info['middle'] = q / np.maximum(nb, 1)
info = info[us & (g != '')]
z = zipfile.ZipFile('data/GSIM_metadata.zip')
m = pd.read_csv(io.BytesIO(z.read('GSIM_metadata/GSIM_catalog/GSIM_metadata.csv')), encoding='latin1', dtype=str, low_memory=False).set_index('gsim.no')
n = m['reference.no'].reindex(info.index).str.strip(); info['usgs'] = n.where(n.str.len() >= 8, n.str.zfill(8)); info['river'] = m.river.reindex(info.index)
info.to_csv('data/groups_all.csv')                                 # all US gauges, for s5
both = info[info.group == 'both'].sample(300, random_state=1)       # a random 300 of the large group
pd.concat([info[info.group != 'both'], both]).to_csv('data/groups.csv')
print(info.group.value_counts())

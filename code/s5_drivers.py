"""What goes with it? Exploratory, done after seeing the result. GAGES-II, all US gauges, groups up to 2015."""
import io, zipfile
import numpy as np, pandas as pd
z = zipfile.ZipFile('data/basinchar_and_report_sept_2011.zip'); y = zipfile.ZipFile(io.BytesIO(z.read('spreadsheets-in-csv-format.zip')))
def tab(n): return pd.read_csv(io.BytesIO(y.read(f'conterm_{n}.txt')), dtype={'STAID': str}, encoding='latin1').set_index('STAID')
P = tab('climate_ppt_annual'); yr = {int(''.join(k for k in c if k.isdigit())[:4]): c for c in P if 'PPT' in c.upper()}
A = pd.DataFrame(dict(rain=100 * (P[[c for a, c in yr.items() if a >= 1995]].mean(axis=1) / P[[c for a, c in yr.items() if 1970 <= a <= 1994]].mean(axis=1) - 1)))
A = A.join(tab('hydromod_dams')[['STOR_NID_2009']]).join(tab('hydromod_other')[['NPDES_MAJ_DENS']]).join(tab('lc06_basin')[['DEVNLCD06']]).join(tab('bound_qa')[['DRAIN_SQKM']])
D = pd.read_csv('data/groups_all.csv', dtype={'usgs': str}).join(A, on='usgs'); D = D[D.rain.notna()].reset_index(drop=True)
F = pd.DataFrame({'north of 43 N': D.lat >= 43, 'dams that hold 50,000 m3 per km2 or more': D.STOR_NID_2009 >= 50, 'large wastewater plant upstream': D.NPDES_MAJ_DENS > 0,
                  'urban land 20 % or more': D.DEVNLCD06 >= 20, 'rain up 5 % or more': D.rain >= 5})
x = np.column_stack([np.ones(len(D)), F.iloc[:, :4], D.rain / 5, np.log10(D.DRAIN_SQKM) - 2.8, (D.before - .4) / .2]).astype(float)
names = ['', *F.columns[:4], 'rain, each +5 %', 'basin 10 times larger', 'zeros in 20 % more of the years before']
cell = (D.lat // 2).astype(int).astype(str) + '_' + (D.lon // 2).astype(int).astype(str)
def fit(x, y):
    b = np.zeros(x.shape[1])
    for _ in range(30):
        p = 1 / (1 + np.exp(-x @ b)); b = b + np.linalg.solve((x * (p * (1 - p))[:, None]).T @ x + np.eye(len(b)) * 1e-3, x.T @ (y - p) - 1e-3 * b)
    return b
with open('results/drivers.txt', 'w') as out:
    print('Share of gauges (%)', file=out); print((100 * F.astype(float).groupby(D.group).mean()).round(0).T.assign(n='').to_string(), file=out); print(D.group.value_counts().to_dict(), file=out)
    k = D.group.isin(['stopped', 'both']).values; X, Y, c = x[k], (D.group[k] == 'stopped').values.astype(float), cell[k].values
    g = {v: np.flatnonzero(c == v) for v in np.unique(c)}; ks = list(g); rg = np.random.default_rng(1); B = fit(X, Y); R = []
    for _ in range(500): i = np.concatenate([g[ks[j]] for j in rg.integers(0, len(ks), len(ks))]); R.append(fit(X[i], Y[i]))
    l, h = np.exp(np.percentile(R, [2.5, 97.5], axis=0)); print('\nOdds of "stopped" against "both", all together (95 % range, 2-degree cells drawn again)', file=out)
    for n, v, a, b in list(zip(names, np.exp(B), l, h))[1:]: print(f'  {n}: x{v:.2f} [{a:.2f}; {b:.2f}]', file=out)
print(open('results/drivers.txt').read())

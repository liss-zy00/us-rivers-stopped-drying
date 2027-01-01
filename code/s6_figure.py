"""Share of gauges with a zero in each year, 1970-2025."""
import os, numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
B = os.environ.get('NEW', '.')
G = pd.read_csv('data/groups.csv', dtype={'usgs': str}); R = pd.read_csv(B + '/results/gauges.csv', dtype={'usgs': str}); keep = set(R[R.years >= 7].usgs); G = G[G.usgs.isin(keep)]
d = pd.read_parquet('data/years.parquet'); d = d[d.year.between(1970, 2015)]; d = d.merge(G[['gauge', 'usgs', 'group']], on='gauge'); d['z'] = d['min'] <= .0005
n = pd.read_csv(B + '/data/new_years.csv', dtype={'usgs': str}).rename(columns={'time': 'year'}); n = n.merge(G[['usgs', 'group']], on='usgs'); n['z'] = n['min'] < .005 / .0283168
a = pd.concat([d[['year', 'group', 'z']], n[['year', 'group', 'z']]]); s = 100 * a.groupby(['group', 'year']).z.mean().unstack(0)
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11}); f, x = plt.subplots(figsize=(9.5, 4.8), dpi=150)
x.axvspan(2015.5, 2025.7, color='#eef4fb', lw=0)
x.plot(s.index, s.both, color='#8a8984', lw=2); x.plot(s.index, s.stopped, color='#2a78d6', lw=2.4)
x.axvline(1994.5, color='#c3c2b7', lw=1, ls='--')
k = G.group.value_counts()
x.text(1971, 74, f'{k.both} rivers that had dry years on both sides of 1995', color='#52514e')
x.text(1970.6, 4, f'{k.stopped} rivers that stopped running dry', color='#1f5fa8', weight='bold')
x.text(1995.2, 96, 'picked for having\nno dry day in 1995-2015', color='#52514e', fontsize=9.5, va='top'); x.text(2016, 96, 'new years:\nthe test', color='#1f5fa8', fontsize=9.5, va='top')
x.set_ylim(0, 100); x.set_xlim(1969.5, 2025.7); x.set_ylabel('Rivers with at least one day\nunder 5 litres per second (%)'); x.grid(axis='y', color='#e8e7e1', lw=.8); x.set_axisbelow(True)
for c in ('top', 'right', 'left'): x.spines[c].set_visible(False)
x.tick_params(length=0); f.tight_layout(); f.savefig('figures/rivers.png')
print(s.loc[[1976, 1988, 2000, 2016, 2021, 2025]].round(0))

"""Same counts with separate code: plain Python on the daily files, no pandas."""
import csv, collections
g = {r['usgs']: r for r in csv.DictReader(open('data/groups.csv', encoding='utf8'))}; out = collections.defaultdict(list)
for s, r in g.items():
    days = {}
    try:
        for l in csv.DictReader(open(f'data/daily/{s}.csv', encoding='utf8')):
            if l['value'] not in ('', None): days[l['time']] = max(float(l['value']), days.get(l['time'], -1e9))
    except FileNotFoundError: continue
    yr = collections.defaultdict(list)
    for d, v in days.items(): yr[d[:4]].append(v)
    z = [min(v) < .005 / .0283168 for v in yr.values() if len(v) >= 330]
    if len(z) >= 7: out[r['group']].append(sum(z) / len(z))
for k, v in out.items(): print(k, len(v), 'gauges; years with zero', round(sum(v) / len(v), 3), '; none', sum(x == 0 for x in v))

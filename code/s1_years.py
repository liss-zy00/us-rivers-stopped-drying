"""Yearly minimum flow of every GSIM gauge. Reads data/GSIM_indices.zip, writes data/years.parquet."""
import re, zipfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd

def num(x):
    try: return float(x)
    except ValueError: return np.nan

def part(k):
    z = zipfile.ZipFile('data/GSIM_indices.zip'); out = []
    for n in [x for x in z.namelist() if x.endswith('.year')][k::3]:
        t = z.read(n).decode('utf8', 'replace')
        h = {m[0]: m[1].strip() for m in re.findall(r'# (\w+(?:\.\w+)?)\s*: (.*?)\s*: \[', t[:1500])}
        for l in t.split('\n'):
            if l[:1] in '12' and l[4:5] == '-':
                c = l.split(',')
                if int(l[:4]) >= 1970 and num(c[-1]) >= 330:      # 330 days or more
                    out.append((n[-15:-5], int(l[:4]), num(c[5]), num(c[13]), h.get('country'),
                                num(h.get('latitude', '')), num(h.get('longitude', ''))))
    return out

if __name__ == '__main__':
    with ProcessPoolExecutor(3) as p: d = sum(p.map(part, range(3)), [])
    pd.DataFrame(d, columns='gauge year min median country lat lon'.split()).to_parquet('data/years.parquet')

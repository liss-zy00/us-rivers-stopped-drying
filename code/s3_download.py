"""Daily flow 2016-2025 from the USGS water data API, one file per gauge. Run again until all are there."""
import os, urllib.parse as q, urllib.request as u
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
os.makedirs('data/daily', exist_ok=True)

def one(s):
    f = f'data/daily/{s}.csv'
    if os.path.exists(f): return True
    a = dict(f='csv', monitoring_location_id='USGS-' + s, parameter_code='00060', statistic_id='00003',
             time='2016-01-01/2025-12-31', limit=10000, skipGeometry='true', properties='time,value,time_series_id')
    try: x = u.urlopen('https://api.waterdata.usgs.gov/ogcapi/v0/collections/daily/items?' + q.urlencode(a), timeout=60).read()
    except Exception as e: print(s, e); return False            # the service stops you after about 150 an hour
    open(f + '.tmp', 'wb').write(x); os.replace(f + '.tmp', f); return True

L = pd.read_csv('data/groups.csv', dtype={'usgs': str}).usgs
with ThreadPoolExecutor(4) as ex: r = list(ex.map(one, L))
print(sum(r), 'of', len(r))

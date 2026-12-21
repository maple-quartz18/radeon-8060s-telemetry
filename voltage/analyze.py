"""Offline checks for the 1800 MHz sweeps and historical rail candidates."""
import csv
from statistics import mean


def read(name):
    with open(name+'.csv') as f:
        return [{k:float(v) for k,v in r.items() if k!='run'} for r in csv.DictReader(f)]


up, down, fans, rails = map(read, ('up','down','fans','rails'))
assert list(map(len,[up,down,fans,rails])) == [719,720,1020,60]
assert all(r['a34']==r['a38']==0 and abs(r['pm_mhz']-1800)<1 for r in up+down+fans)
for data in (up,down):
    for co in (0,-5,-10):
        group = [r for r in data if r['t']>=2.5 and r['co']==co]
        def endpoint(duty):
            return mean(r['raw'] for r in group if r['duty']==duty)
        print('up' if data is up else 'down',co,'100 minus idle',round(endpoint(100)-endpoint(0),7))
for i in range(5):
    group = [r for r in fans if r['phase']==i and r['t']>=36*i+24]
    print('phase',i,'rpm / GPU C / raw',*[round(mean(r[k] for r in group),7)
                                          for k in ('rpm','gpu_c','raw')])
for k in ('request','gfx','v0'):
    print(k,'relative MAE (%)',round(100*mean(abs(r[k]*r['i0']/r['p0']-1) for r in rails),5))

"""Offline reproduction. Run inside example/ with Python 3.9+."""
import csv
from pathlib import Path
from statistics import mean, median


def load(name, expected):
    with open(name + '.csv') as f:
        rows = [{k: float(v) for k, v in row.items()} for row in csv.DictReader(f)]
    assert len(rows) == expected
    return rows


for name in 'ABC':
    rows = load(name, 40)[1:]
    print(name, 'settled means A34 A38 54C', *(round(mean(r[k] for r in rows), 6)
                                             for k in ('a34', 'a38', 'raw54c')))
for name in ('off', 'on'):
    print(name, 'first A38', [load(name + str(i), 10)[0]['a38'] for i in range(3)])

series = {}
for name, start, end in [('low', 1400, 1900), ('high', 1900, 2900)]:
    grid = range(start, end + 1, 25)
    rows = load(name, len(grid)*32)
    assert all(r['busy'] == r['a34'] == r['a38'] == 0 for r in rows)
    print(name, 'max clock error', round(max(abs(r['pm558']-r['request']) for r in rows), 5))
    for x in grid:
        levels = []
        for phase, co in enumerate((0, -5, -10, 0)):
            group = [r['raw54c'] for r in rows if r['request'] == x and
                     r['phase'] == phase and r['co'] == co]
            assert len(group) == 8
            levels.append(mean(group))
        a, b, c, d = levels
        series[x] = (x, (a+d)/2, b, c)

series = list(series.values())
for j in (2, 3):
    print('high mean drop', -5*(j-1), round(mean(r[1]-r[j] for r in series if r[0]>=1900), 7))
fine = load('fine', 216)
assert all(r['busy'] == r['a34'] == r['a38'] == 0 for r in fine)
for co in (0, -5, -10):
    points = {}
    for row in fine:
        if row['co'] == co:
            points.setdefault(int(row['request']), []).append(row['raw54c'])
    lo = max(x for x in points if median(points[x]) <= .68005)
    hi = min(x for x in points if median(points[x]) > .68005)
    assert hi == lo+1 and len(points[lo]) == len(points[hi]) == 24
    print('CO', co, 'bracket MHz', lo, hi)

with open('combined.csv', 'w') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['MHz','CO0','CO-5','CO-10'])
    for r in series:
        w.writerow([round(v, 7) for v in r])
def plot(lo,hi,ymin,ymax,file):
 svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="620" font-family="sans-serif" fill="#172f46"><rect width="1100" height="620" fill="#f9fbff"/><text x="36" y="43" font-size="25" font-weight="bold">Radeon 8060S  /  GFXOFF disabled</text><text x="36" y="74" fill="#42627b">PM 0x54C · raw units   /   GPU idle   /   25 MHz steps</text>']
 X=lambda x:88+965*(x-lo)/(hi-lo)
 Y=lambda y:535-422*(y-ymin)/(ymax-ymin)
 for i in range(round((ymax-ymin)/.025)+1):
  y=ymin+i*.025
  svg.append(f'<path stroke="#dae5ed" d="M88 {Y(y)}h965"/><text x="28" y="{Y(y)+5}">{y:.3f}</text>')
 for x in range(lo,hi+1,100):
  svg.append(f'<text x="{X(x)}" y="565" text-anchor="middle">{x}</text>')
 for j,color in enumerate(['#1862bd','#d56413','#048376']):
  pts=' '.join(f'{X(r[0])},{Y(r[j+1])}' for r in series if r[0]>=lo)
  svg.append(f'<text x="{680+125*j}" y="55" fill="{color}" font-weight="bold">CO {j*-5}</text><polyline fill="none" stroke="{color}" stroke-width="3" points="{pts}"/>')
  for r in series:
   if r[0]>=lo:svg.append(f'<circle fill="{color}" cx="{X(r[0])}" cy="{Y(r[j+1])}" r="3"/>')
 svg.append('<text x="570" y="602" text-anchor="middle">GFX clock (MHz)</text></svg>')
 Path(file).write_text(''.join(svg))
plot(1400,2900,.675,1.05,'combined.svg')

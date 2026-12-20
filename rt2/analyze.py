"""Recompute the 118-word atlas, core ordering check and raw-field model."""
import csv
from math import sqrt
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent


def read(name):
    with (HERE / name).open() as f:
        return [{k: (v if k == "run" else float(v) if v else None)
                 for k, v in row.items()} for row in csv.DictReader(f)]


def center(xs):
    m = mean(xs)
    return [x - m for x in xs]


def correlation(x, y):
    return sum(a*b for a, b in zip(x, y)) / sqrt(sum(a*a for a in x)*sum(b*b for b in y))


fields = read("fields.csv")
assert len(fields) == 66 and fields[-1]["run"] == "rt2"
with (HERE / "tail66.csv").open("w") as f:
    writer = csv.writer(f, lineterminator="\n")
    writer.writerow(["offset", "min", "max", "rt2", "distinct", "match_54c"])
    for offset in range(0xE50, 0x1028, 4):
        key = hex(offset)
        z = [r[key] for r in fields]
        writer.writerow([key, min(z), max(z), z[-1], len(set(z)),
                         sum(r[key] == r["0x54c"] for r in fields)])

for run in ("multiwindow", "p0"):
    rows = [r for r in fields if r["run"] == run]
    assert len(rows) == 32
    cores = [center([r[f"c0_{i}"] for i in range(16)]) for r in rows]
    for off in (0xE90, 0xED0, 0xF10):
        values = [v for r in rows for v in center([r[hex(off+4*i)] for i in range(16)])]
        scores = [correlation(values, [v for row in cores for v in row[j:]+row[:j]])
                  for j in range(16)]
        print(run, hex(off), "aligned / best shifted", round(scores[0], 4), round(max(scores[1:]), 4))


def point(r):
    return r["0x558"], r["0x54c"], r["0xa34"]/100


train = [point(r) for r in fields if r["run"] in ("multiwindow", "rt2")]
assert len(train) == 33 and all(t == 0 for x, y, t in train)
mx, my = mean(x for x, y, t in train), mean(y for x, y, t in train)
slope = sum((x-mx)*(y-my) for x, y, t in train)/sum((x-mx)**2 for x, y, t in train)


def line(x):
    return my + slope*(x-mx)


print("L(600), L(2900)", round(line(600), 6), round(line(2900), 6))
windows = read("windows.csv")
for run in ("gfx-duty-partial", "gfx-duty-reverse-robust", "p0"):
    test = [point(r) for r in fields+windows if r["run"] == run and 1 <= r["0xa34"] <= 90]
    models = [lambda x,t: line(x), lambda x,t: line(x)*(1-t), lambda x,t: line(x)-line(600)*t]
    print(run, len(test), "MAE", *[round(mean(abs(y-model(x,t)) for x,y,t in test),6)
                                  for model in models])

for run in ("igpu-co-dose", "igpu-minus5-continuous"):
    rows = [r for r in windows if r["run"] == run and r["sample"] > 0]
    for co in sorted(set(r["co"] for r in rows)):
        z = [point(r) for r in rows if r["co"] == co]
        print(run, int(co), len(z), "residual", round(mean(y-line(x)+line(600)*t for x,y,t in z),6))

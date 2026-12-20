"""Rebuild the fabric points and GPU phase means from the published data."""
import csv
import json
from statistics import mean

with open("dpmclocks.json") as src, open("fclk.csv", "w", newline="") as out:
    d = json.load(src)
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["index", "fclk_mhz", "voltage_raw_q2", "table_mv"])
    for i in range(d["enabled_counts"]["fclk"]):
        v = d["FclkClocks_Voltage"][i]
        writer.writerow([i, d["FclkClocks_Freq"][i], v, v / 4])

groups = {}
with open("gfx-samples.csv") as src:
    for r in csv.DictReader(src):
        if int(r["sample"]) < (1 if r["run"] == "co" else 4):
            continue
        key = (r["run"], r["phase"], r["requested_duty_pct"], r["co_steps"])
        groups.setdefault(key, []).append(r)

with open("gfx-phases.csv", "w", newline="") as out:
    writer = csv.writer(out, lineterminator="\n")
    fields = ["gfx_avg_mhz", "gfx_avg_w", "pm_0x54c_raw"]
    writer.writerow(["run", "phase", "requested_duty_pct", "co_steps", "n", *fields])
    for key, rows in groups.items():
        writer.writerow([*key, len(rows), *(round(mean(float(r[k]) for r in rows), 6) for k in fields)])

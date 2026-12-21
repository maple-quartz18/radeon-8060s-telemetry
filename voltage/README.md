# Radeon 8060S · Voltage-related telemetry at 1800 MHz

**No independent GFX rail measurement was available.** All offsets below refer to PM table 0x64020C. The values are firmware observations, not calibrated voltages.

## Load and cooling

[Ascending](up.csv) and [descending](down.csv) runs contain 1,439 rows. We stopped the graphical session, disabled GFXOFF and requested 1800 MHz on the GZ302EA. Both gate fields stayed zero. Each 6-second window used 0, 25, 50, 75 or 100% requested duty. Peak-duty activity averaged about 91%. We discarded the first 2.5 seconds of each window for comparison.

| CO | Peak duty minus idle, ascending | Descending |
|---|---:|---:|
| 0 | +0.0019077 | +0.0010488 |
| −5 | +0.0006029 | +0.0015006 |
| −10 | 0.0000000 | 0.0000000 |

At −10 the field stayed near the 0.680 floor. Temperature and load changed together. Some low-load GFX power readings exceeded reported socket power, so we did not infer current from them.

The [fan experiment](fans.csv) contains 1,020 rows at CO 0 with 18 dispatches every 200 ms. Each fan target lasted 36 seconds. Across the five final 12-second windows, 0x54C rose from 0.723629 to 0.724432 even as the fans returned to 6500 RPM. The last window was still about 5°C warmer than the first. This does not isolate temperature compensation from drift.

In both datasets, t is elapsed seconds, raw is 0x54C, pm_mhz is 0x558, avg_mhz is filtered GFX clock, busy is percent, temperatures are °C and power is reported in watts. fan1 and fan2 are actual RPM. The load runs use phase-relative time and the fan run uses continuous time.

## Earlier firmware and rail evidence

The BIOS 311 candidate's 24-byte buffer copies its first float to FF78 and C108. An alternate 136-byte buffer supplies C108 from +4 and C124 from +0. Static pointer chains associate those with 0x54C and 0x558. A branch at 222C2 subtracts the C610 input (candidate 0x324) from the FF78 input. A separate path uses a 0.005-step encoding. This suggests distinct control inputs. Runtime branch selection and rail identities remain unverified.

[60 historical observations](rails.csv) retain the original field aliases. gfx = 0x54C, request = 0x320, v0 = 0x324, i0 = 0x328, p0 = 0x32C, v1 = 0x338 and v2 = 0x34C. These come from two earlier compute runs, excluding each phase's initial sample. The aliases are hypotheses. Mean absolute relative error of X × i0 versus p0 was 3.310% for request, 0.560% for gfx and 0.063% for v0. The firmware may derive power from the same inputs. A close fit cannot identify VOUT or prove a dedicated GPU rail.

Reproduce the [statistics](results.txt) offline with Python 3.9+:

    cd voltage
    python3 analyze.py | diff -u results.txt -

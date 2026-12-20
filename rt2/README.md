# Radeon 8060S · PM table 0x64020C

**The extra 472 bytes contain 118 aligned 32-bit words. We have not identified a calibrated GFX voltage sensor.** The strongest new predictor of raw field 0x54C is a combination of clock and a field already present in the shorter table.

## Scope and files

On this Z13, RSMU 0x06 returned version 0x64020C and size 0x1028 (4136 bytes). The custom rt2 driver retains the 3664-byte sysfs interface and adds a separate snapshot device. This is a different table from DPMCLOCKS.

[fields.csv](fields.csv) contains selected numeric fields from 66 full snapshots. The first 64 come from two earlier 32-sample runs on Linux 7.3.8 (multiwindow and p0). The final two are a legacy single capture and the first rt2 snapshot on Linux 7.4-rc7, SMU 10.100.2.0. Only one snapshot is from rt2. The rt2 source SHA-256 is b847cab3e649c6beefd9ac57d39cf5c33bd4a9d0a492d9a5cc36d1ff1979fa18.

[tail66.csv](tail66.csv) summarizes every aligned word interpreted as little-endian float32. This interpretation is exploratory. match_54c counts numerical equality, including coincident zeros. [gfx-field-check.csv](gfx-field-check.csv) pairs the two earlier runs (0 and 1) with asynchronous GPU Metrics v3.0 readings. [windows.csv](windows.csv) adds separate duty and Curve Optimizer experiments. Sample indices restart within each phase. No raw logs or complete memory images are included.

## CPU ordering check

For each sample, subtract the across-core mean from each 16-element vector and from the 16 C0 activity readings (GPU Metrics v3.0, byte 62). Pool the centered rows within each run and compare Pearson correlation at the original ordering with all 15 cyclic shifts of the C0 vector.

| Start | multiwindow aligned / best shift | p0 aligned / best shift |
|---|---:|---:|
| 0xE90 | 0.5194 / 0.3908 | 0.5683 / 0.2807 |
| 0xED0 | 0.6597 / 0.1617 | 0.9112 / 0.2796 |
| 0xF10 | 0.7752 / 0.3669 | 0.8165 / 0.3003 |

All three arrays plausibly follow CPU core order. Their exact meaning and units remain open. The 16 words at 0xE50 were near 128 in the earlier windows and zero in the rt2 capture. All 32 words at 0xF50–0xFCF were zero across the archive. Of the last 22 words, 0xFD0 reached 3.266 in rt2 despite staying below 0.65 in the earlier windows. A plausible numeric range alone cannot identify a rail.

## Does 0xA34 help explain 0x54C?

Use x = PM[0x558] in MHz, y = PM[0x54C] in raw units and t = PM[0xA34] / 100. At 600 MHz the earlier idle readings showed t near 1 and y near zero, while rt2 showed t = 0 and y = 0.68. Fit a line L to 32 multiwindow points and the rt2 point, all with t = 0. L(600) = 0.668920 and L(2900) = 1.036507.

Mean absolute error on other windows with 0.01 ≤ t ≤ 0.90:

| Window | n | L(x) | L(x) × (1−t) | L(x) − L(600) × t |
|---|---:|---:|---:|---:|
| duty partial | 28 | 0.269499 | 0.031560 | 0.005766 |
| duty reverse | 24 | 0.239066 | 0.038083 | 0.004942 |
| p0 | 9 | 0.185627 | 0.035716 | 0.009180 |

One possible explanation is time spent in a state contributing 600 MHz and zero to y. **0xA34 has no verified GFXOFF mapping.** This was a retrospective analysis on one device. The test windows were inspected before choosing the model. In the continuous CO run, dropping the first sample of each phase, the mean residual at −5 differed from 0 by −0.025688 raw units. Do not convert that difference to millivolts. Calibration still requires synchronized, independently identified GFX rail measurements.

## Reproduce offline

From the repository root with Python 3.9+:

    python3 rt2/analyze.py > check-results.txt
    diff -u rt2/results.txt check-results.txt
    git diff --exit-code -- rt2/tail66.csv

See [results.txt](results.txt) for all comparisons. Independent Radeon 8065S captures are welcome in [issue #1](https://github.com/maple-quartz18/radeon-8060s-telemetry/issues/1).

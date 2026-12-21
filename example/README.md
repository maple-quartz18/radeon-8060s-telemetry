# A sample submission from a Flow Z13

**Have a PRO 495?** [Reply to issue #1](https://github.com/maple-quartz18/radeon-8060s-telemetry/issues/1) with your model, kernel and SMC line. Even a partial report helps. Our [actual collector output](report.json) shows the full basic report. The collector reads locally and never posts on your behalf.

~~~text
ASUS ROG Flow Z13 GZ302EA · Ryzen AI Max+ 395 / Radeon 8060S
Linux 7.4.0-rc7-1-cachyos-rc · BIOS GZ302EA.311
SMC feature version: 0, program: 10, firmware version: 0x0a640200 (100.2.0)
GC 11.5.1 · MP1 14.0.1 · OD_RANGE 600–2900 MHz
~~~

Our [earlier DPMCLOCKS capture](../dpmclocks.json) independently documents where the driver gets the endpoints on this machine. Its 464 bytes are a different structure from the 3664-byte PM telemetry used below. The report alone cannot tell us which firmware or silicon choices determine an SKU's ceiling.

## What we learned from the 8060S

No one needs to repeat these experiments to contribute. The following records come from our Z13, with the graphical session stopped, the amdgpu driver loaded and the custom rt2 reader. The scripts published here only analyze saved measurements.

### GFXOFF control at 600 MHz

| File | Driver permission | 0xA34 | 0xA38 | 0x54C |
|---|---|---:|---:|---:|
| [A](A.csv) | Allowed | 100 | 0 | 0 |
| [B](B.csv) | Blocked | 0 | 0 | 0.680 |
| [C](C.csv) | Allowed again | 100 | 0 | 0 |

Each row averages the final 39 of 40 samples. We kept the transition samples in the files. In three additional 10-sample pairs (off0/on0 through off2/on2), the first 0xA38 reading was 0 on blocking and 1 on release. This supports interpreting 0xA34 as a residency percentage and 0xA38 as a windowed entry count. Independent hardware counters were unavailable, so a coupled power state remains possible.

### Clock sweep with GFXOFF blocked

![Raw 0x54C versus GFX clock for three CO settings](combined.svg)

[61-point curve](combined.csv) · [Low range](low.csv) · [High range](high.csv) · [Boundary checks](fine.csv)

At 2900 MHz, 0x54C averaged 1.01171, 0.98650 and 0.96197 at CO 0, −5 and −10. These are **raw values with no calibrated voltage unit**. GPU activity was zero. These observations do not establish loaded performance or stability.

The two grids covered 1400–1900 and 1900–2900 MHz in 25 MHz steps. Each used eight samples per point per pass, with CO 0 ascending, −5 descending, −10 ascending and 0 descending. We averaged both zero passes and kept the high-range sample at the shared endpoint. The 2900 MHz endpoint used the high preset, other points used manual equal limits. We checked frequency against PM 0x558 because the GPU Metrics average lags transitions.

In 216 additional observations, the first tested MHz with median 0x54C above 0.68005 was 1528, 1708 and 1858 respectively. Both sides of each 1 MHz bracket have 24 samples each. This operational threshold is specific to this experiment.

### Reproduce the summaries

From the repository root, run the following with Python 3.9+:

    cd example
    python3 analyze.py > /tmp/8060s-results.txt
    diff -u results.txt /tmp/8060s-results.txt
    git diff --exit-code -- combined.csv combined.svg

The 2380 numeric rows retain sampling order. Host timestamps, boot IDs and command logs are excluded. Frequencies are in MHz, temperature in °C, busy in percent and gfx_w in watts.

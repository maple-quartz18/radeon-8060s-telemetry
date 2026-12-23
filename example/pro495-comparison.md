# Z13 reference for PRO 495 comparisons

## PM table

On the Ryzen AI Max+ 395, both gfxco4 rt2 and the standalone halo_pm collector returned version `0x64020C` and 4136 bytes. Both included nonzero data past the 4096-byte boundary. The captures were taken around a driver swap. Use them to verify length and framing. Field equality requires captures with matched operating conditions. [Hardware validation](https://github.com/maple-quartz18/radeon-8060s-telemetry/issues/2#issuecomment-7940079887).

| Byte range (end exclusive) | 32-bit words | Identical words | Nonzero words, rt2 / halo_pm |
|---|---:|---:|---:|
| 0–3664 | 916 | 445 | 675 / 603 |
| 3664–4096 | 108 | 32 | 76 / 76 |
| 4096–4136 | 10 | 0 | 10 / 8 |

The counts compare raw four-byte words at the same offsets. They provide a reference for a future matched-condition comparison. The 3664-byte compatibility cutoff and 4096-byte read boundary describe the host interfaces. The firmware split remains a separate question.

The PRO 495 metadata reports `0x64020E` and 4168 bytes. A raw payload and independent evidence of the proposed boundary at `0xBB0` remain open. [Issue #2](https://github.com/maple-quartz18/radeon-8060s-telemetry/issues/2).

## DPMCLOCKS

The archived 395 export is 464 bytes. The little-endian 32-bit fields at `0x1C8` and `0x1CC` yield 600 and 2900 MHz. File SHA-256 is `083c7fca6d030aacf767bf2520cfb539c285c09a618f0ad36a0e76671dc77ba4`. The later Z13 hardware report recorded BIOS GZ302EA.311, SMU 100.2.0 and OD_RANGE 600–2900 MHz. Pair each future capture with metadata from its own boot. [Raw export](../dpmclocks.bin) · [Z13 report](report.json) · [Issue #3](https://github.com/maple-quartz18/radeon-8060s-telemetry/issues/3).

## Zero-offset idle sweep

The [61-point reference CSV](co0-idle-reference.csv) groups CO 0 samples from [1400–1900 MHz](low.csv) and [1900–2900 MHz](high.csv). Each point averages both sweep directions, with 16 observations per point. The high-range run supplies the shared 1900 MHz point. The CSV includes the firmware-reported clock, filtered GPU Metrics clock, temperature range, activity and raw gate fields alongside `0x54C`. GFXOFF was blocked and clocks were requested explicitly. The 2900 MHz endpoint used the driver high preset. The raw `0x54C` values have no calibrated voltage unit.

## Voltage-related telemetry at 1800 MHz

The Linux v7.4-rc7 SMU 14.0.0 backend routes the VDDGFX and VDDSOC sensor requests to metrics cases that return a literal zero. This explains the Z13's zero hwmon voltage reading on that path. For a 495 submission, record the kernel and sensor path so the voltage source can be checked against the implementation used on that host. [Linux SMU 14.0.0 source](https://github.com/torvalds/linux/blob/v7.4-rc7/drivers/gpu/drm/amd/pm/swsmu/smu14/smu_v14_0_0_ppt.c) · [Z13 live verification](../README.md#live-verification--2026-12-20).

These CO 0 rows are from controlled runs with GFXOFF disabled. The clock was requested at 1800 MHz. These conditions document a zero-offset reference with an explicit frequency request and GFXOFF override. The source of PM Table field `0x54C` still needs validation.

| Run | Requested duty | Samples | Reported GFX average (MHz) | Busy (%) | GPU °C | Mean raw `0x54C` |
|---|---:|---:|---:|---:|---:|---:|
| Ascending | 0% | 27 | 1798.74 | 0.00 | 43.63 | 0.722641 |
| Ascending | 100% | 27 | 1800.00 | 90.81 | 64.55 | 0.724549 |
| Descending | 0% | 28 | 1800.00 | 0.25 | 52.01 | 0.723203 |
| Descending | 100% | 27 | 1798.85 | 91.15 | 67.05 | 0.724252 |

Means use CO 0 samples at elapsed time ≥2.5 seconds in each window. Load and temperature changed together. For the 495 comparison, record actual clock, workload, GPU temperature, GFXOFF state or residency and the voltage source. [Ascending data](../voltage/up.csv) · [Descending data](../voltage/down.csv) · [Issue #4](https://github.com/maple-quartz18/radeon-8060s-telemetry/issues/4).

## Cross-vendor hardware reports

The GMKtec EVO-X2 provides a second 395 / 8060S reference. BIOS 1.05 reports SMU program 10, firmware `0x0A640200` (100.2.0), and an auto-mode `OD_RANGE` of 600–2900 MHz. Its VBIOS identifier `113-STRXLGEN-001` also appears on one Framework PRO 495 report. This comparison establishes overlap in the reported identifier. The firmware images and runtime inputs would still need comparison to explain the clock difference. The EVO-X2 raw DPMCLOCKS export is pending. [EVO-X2 report](https://github.com/maple-quartz18/radeon-8060s-telemetry/issues/1#issuecomment-7940904713) · [Framework report](https://github.com/maple-quartz18/radeon-8060s-telemetry/issues/1#issuecomment-7915538537).

On the EVO-X5 Pro 495, both hwmon voltage channels returned zero at idle and under load. Five samples per state reported a 3000 MHz time-filtered **target** in high mode. GFX power was 0 W at idle and 45–47 W during LLM inference, with busy at 95–100% under load. The report provides power and activity context. Actual GFX clock, voltage and GFXOFF state remain missing for a V/F comparison. The contributor also confirmed that this daily-use system is unavailable for an instrumented DPMCLOCKS export. Upstream Linux v7.0 returns a literal zero for both sensor queries, consistent with the contributor’s readings. [Linux v7.0 voltage cases](https://github.com/torvalds/linux/blob/v7.0/drivers/gpu/drm/amd/pm/swsmu/smu14/smu_v14_0_0_ppt.c#L344-L349). [EVO-X5 Pro report](https://github.com/maple-quartz18/radeon-8060s-telemetry/issues/4#issuecomment-7945474129).

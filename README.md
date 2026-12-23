# Radeon 8060S · Strix Halo telemetry

One ASUS ROG Flow Z13 GZ302EA with Ryzen AI Max+ 395. This archive contains a firmware-reported clock table, a decoder and multiple GPU telemetry datasets. It contains no firmware executable. All analysis runs offline.

**GFX voltage is unresolved.** The table exposes GPU frequency endpoints and a separate fabric frequency/voltage table. The GPU measurements below cannot establish a calibrated GFX voltage curve.

[MaxGfxClk generation across three SMU images](framework495/max-clock.md) · [1800 MHz load, cooling and rail experiments](voltage/README.md)

## Z13 Linux driver measurements

[UMA and Resizable BAR, SDMA page tables, 2 MiB fragments and compute queue placement](amdgpu/README.md) · [24 boot parameters and live readbacks](amdgpu/parameters.md)

[Apple M6 comparison · An 8.328125 MiB boot framebuffer carveout, with raw device-tree evidence and a macOS capture script](apple-m6/README.md)

## Radeon 8065S · Ryzen AI Max+ PRO 495 hardware reports

[Compare the PRO 495 firmware with Z13 BIOS 311](framework495/README.md) · [Reproducible offline results](framework495/results.json)

All three contributors reported SMC `0x00648100` (100.129.0) and a 600–3000 MHz `OD_RANGE`. Only @zzwong queried the PM table metadata directly.

| Contributor | System / BIOS | Linux | SMC | SCLK range | SMU interface (driver / firmware) | PM table version / size |
|---|---|---|---|---|---|---|
| [@sdwilsh](https://github.com/maple-quartz18/radeon-8060s-telemetry/issues/1#issuecomment-7901067242) | Two Framework Desktops / 03.00 | 7.3.8 | 100.129.0 | 600–3000 MHz | [6 / 6 on one system](https://github.com/maple-quartz18/radeon-8060s-telemetry/issues/1#issuecomment-7915538537) | Not reported |
| [@makoni](https://github.com/maple-quartz18/radeon-8060s-telemetry/issues/1#issuecomment-7904774149) | GMKtec EVO-X5 Pro / V1.01 | 7.0.0-48 | 100.129.0 | 600–3000 MHz | No mismatch logged, versions unknown | Not reported |
| [@zzwong](https://github.com/maple-quartz18/radeon-8060s-telemetry/issues/1#issuecomment-7922129955) | Model and BIOS not reported | 7.3.10 | 100.129.0 | 600–3000 MHz | 6 / 6 | **`0x64020E` / 4168 bytes** |

The Framework and GMKtec reports agree on GC 11.5.1, MP0/MP1 14.0.1 and PCI ID `1002:1586` revision `0xda`. The table compares advertised clock ranges. @makoni used the `high` performance level, which affected live clock readings. The Framework firmware package contains both 100.14.0 and 100.129.0. The source of the extra 100 MHz remains open.

### PM table · confirmed metadata, proposed layout

On a running PRO 495 in `auto` mode, @zzwong queried RSMU `0x06` and read all six response arguments. `ARG0 = 0x0064020E` confirms PM table version **`0x64020E`** and `ARG1 = 0x00001048` confirms a firmware-reported total of **4168 bytes**. `ARG2–5` were zero.

**The proposed 2992 + 1176 byte split remains unverified.** The two lengths add up to the reported total, but the query returned no segment boundaries. @zzwong did not map or transfer the table. A raw capture with evidence of the segment boundaries would help verify the layout.

## Radeon 8065S research tracker

[Strix Halo live telemetry tool](tool/amdgpu_top-strix-halo/README.md) links to the fixed source release and JSON capture commands.

| Issue | Verified so far | Radeon 8065S hardware data still needed |
|---|---|---|
| [#1 · Hardware reports](https://github.com/maple-quartz18/radeon-8060s-telemetry/issues/1) | Three contributors reported SMU 100.129.0 and a 600–3000 MHz advertised SCLK range | More stock reports with system model, BIOS, kernel, SMU version and performance level |
| [#2 · PM table layout](https://github.com/maple-quartz18/radeon-8060s-telemetry/issues/2) | A live RSMU query confirmed version `0x64020E` and a firmware-reported total of 4168 bytes | A complete raw 4168-byte snapshot and independent evidence for the proposed 2992 + 1176 byte split |
| [#3 · 3000 MHz MaxGfxClk](https://github.com/maple-quartz18/radeon-8060s-telemetry/issues/3) | Hardware reports establish the advertised range. Offline firmware analysis traces the export of `MaxGfxClk`. | Raw DPMCLOCKS to verify the exported value, plus paired hardware and firmware evidence to identify the input that sets it |
| [#4 · Voltage–frequency curves](https://github.com/maple-quartz18/radeon-8060s-telemetry/issues/4) | The 8060S baseline includes an idle frequency sweep and controlled load and cooling measurements. Its voltage telemetry still needs source validation. | Stock 8065S samples with documented voltage source, actual GFX frequency, load, temperature and GFXOFF state or residency |

[Z13 comparison baseline](example/pro495-comparison.md) · [PM table capture](pm_table/README.md) · [Raw DPMCLOCKS capture](#optional-raw-dpmclocks-for-kernel-developers) · [8060S voltage experiments](voltage/README.md)

## Looking for Radeon 8065S reports

[See a real Z13 submission and our 61-point curve](example/README.md) · [Share your PRO 495 firmware line in issue #1](https://github.com/maple-quartz18/radeon-8060s-telemetry/issues/1). A basic report needs no tuning or benchmarks.

![8060S idle frequency sweep](example/combined.svg)

## PM table research

[Capture a full Strix Halo PM table](pm_table/README.md) with the gfxco4 rt2 reader or the experimental Linux module. The collector accepts 4136 bytes on 395 and 4168 bytes on PRO 495. We are seeking the first verified 495 payload. The tool does not assume a segment split.

[118 additional words, CPU core ordering and the 0xA34 model](rt2/README.md) · [Reproducible results](rt2/results.txt). The model predicts an uncalibrated firmware field.

## Live verification · 2026-12-20

| Source | Observation |
|---|---|
| System | GZ302EA.311, Linux 7.4.0-rc7-1-cachyos-rc |
| IP discovery | GC 11.5.1, MP1 14.0.1 |
| amdgpu_firmware_info | SMC program 10, firmware 0x0a640200 (100.2.0) |
| ryzen_smu_drv/version | 10.100.2.0 |
| PM table | 0x64020c, 3664 bytes |
| pp_od_clk_voltage | OD_RANGE 600–2900 MHz, manual request 1200–2900 MHz |
| hwmon vddgfx | 0, unusable for voltage measurement |

## Community firmware reports

Two contributors to [Strix Halo HomeLab](https://github.com/kyuz0/strixhalo-homelab) documented firmware revisions on other systems. Their reports provide context for the Z13 measurements above.

- **FEVM FAEX1** — [@maxm86545](https://github.com/maxm86545) reports in [PR #17](https://github.com/kyuz0/strixhalo-homelab/pull/17/files) that BIOS 1.06 → 1.11 changed the platform firmware from StrixHaloPI 1.0.0.2b to GorgonHaloPI 1.0.0.0b and the SMU version from 100.7.0 to 100.14.0.
- **GMKtec EVO-X2** — [@coolduderules](https://github.com/coolduderules) reports in [PR #16](https://github.com/kyuz0/strixhalo-homelab/pull/16) that the November 2 build of BIOS 1.13 includes StrixHaloPI-FP11 1.0.0.2e and PMFW/SMC 10.100.16.0.

We have not independently verified these firmware images. Whether either update changes `MaxGfxClk` remains open. A [paired firmware and clock report](https://github.com/maple-quartz18/radeon-8060s-telemetry/issues/1) from the same machine before and after an update would help answer that question.

## Community thermal measurements

[Abé Wickham (@abewickham)](https://github.com/abewickham) contributed an EVO-X2 thermal repair report in [Strix Halo HomeLab PR #18](https://github.com/kyuz0/strixhalo-homelab/pull/18). The [Eva Symbiosis case study](https://github.com/abewickham/eva-symbiosis/blob/45cc9b753c8bada5a0ff32796816823ad8b340a8/research/case-studies/2026-12-15-evo-x2-thermal-repair/README.md) includes sanitized traces and a calculation checker.

On one Ryzen AI Max+ 395 system, peak APU Tctl during a short single-thread test fell from 82.0°C to 59.4°C after the APU and memory thermal interfaces were replaced. Throughput remained at 99.56% of the earlier result. Starting temperatures differed, and the inference runs also started at different fan speeds. These observations highlight why we need starting temperature, fan RPM and workload details when comparing 8060S telemetry across systems.

## DPMCLOCKS snapshot · 2026-12-13

[Raw 464 bytes](dpmclocks.bin) · [Decoded JSON](dpmclocks.json) · [Fabric points](fclk.csv)

Captured from the cached amdgpu clocks_table during a pp_dpm_fclk read under Linux 7.3.8-zen1-Z13 with a diagnostic amdgpu build. This earlier capture is separate from the live verification above. The cache was sampled once. Its contents need not reflect a later boot. SHA-256:

    083c7fca6d030aacf767bf2520cfb539c285c09a618f0ad36a0e76671dc77ba4

The little-endian words at 0x1c8 and 0x1cc encode MinGfxClk = 600 and MaxGfxClk = 2900 MHz. These endpoints agree with the later OD range. They do not identify the origin of the SKU limit inside the SMU.

The eight FCLK points pair FclkClocks_Freq and FclkClocks_Voltage by index. The Q2 scaling divides raw values by four to express mV. These are firmware table entries for the fabric. Do not use them as measured GPU rail voltages or pair the separate SocVoltage array with GFX clocks.

See the Linux [SMU interface layout](https://github.com/torvalds/linux/blob/v7.4-rc7/drivers/gpu/drm/amd/pm/swsmu/inc/pmfw_if/smu14_driver_if_v14_0_0.h#L148-L176) and [frequency initialization](https://github.com/torvalds/linux/blob/v7.4-rc7/drivers/gpu/drm/amd/pm/swsmu/smu14/smu_v14_0_0_ppt.c#L1614-L1626).

## GPU telemetry · 2026-12-13

[Samples](gfx-samples.csv) · [Phase means](gfx-phases.csv)

The two duty runs vary requested workload duty, which differs from measured utilization. The CO run uses successive offsets 0, −1, 0, −3, 0, −5, 0 under compute load. Blank cells denote unreported settings. CO is in steps. The summary excludes the first four samples per duty window and the first sample per CO phase. Temperature drift and small sample counts limit comparisons.

GPU Metrics v3.0 reports filtered GFX frequency (u16 at byte 174, MHz) and GFX power (u32 at byte 124, mW converted to W). PM table byte 0x54c is decoded as a little-endian float with unknown units and rail. Consecutive reads of the two interfaces are asynchronous. No conversion of this field to volts is justified. The PM table and DPMCLOCKS are different structures.

## Reproduce

Run with Python 3.9+ in the checkout. No hardware or privileges required.

    python3 decode.py dpmclocks.bin > check.json
    cmp check.json dpmclocks.json
    python3 summarize.py
    git diff --exit-code -- fclk.csv gfx-phases.csv

## License

MIT for the original code, documentation and measurement compilation. No claim of exclusive rights over hardware output or third-party materials.

## Contribute a Radeon 8065S capture

A stock Linux report is useful even if you cannot collect a raw table.
Review [collect.py](collect.py) before running it. Python 3.9+ and the standard library suffice.
The script reads local metadata and prints JSON. It does not upload files, change GPU settings or initiate an SMU command.

    python3 collect.py > report.json

If prompted, add the AMD card name, e.g. `--card card1`. Select the integrated Radeon 8065S.
If `smc` is null, debugfs may be restricted. To avoid running Python as root, use the DRM minor from
`cat /sys/class/drm/card1/dev` (for example 226:1 means minor 1) and share only the SMC line:

    sudo grep '^SMC feature version:' /sys/kernel/debug/dri/1/amdgpu_firmware_info

Replace 1 with your minor. If unavailable, a filtered line from the current boot is also useful:

    sudo journalctl -k -b -o cat | grep -i 'smu driver if version'

Review the report before sharing. Remove personal identifiers and unrelated devices.
Do not upload full logs, BIOS images, firmware binaries or memory dumps.

### Optional raw DPMCLOCKS for kernel developers

Standard clock-range sysfs files do not provide the complete table. If you already have a
device-specific binary export, supply the bytes, size, SHA-256, kernel and capture method.
A different layout is welcome. Do not pad or truncate it to 464 bytes.

[dpm14-log.patch](dpm14-log.patch) is an experimental diagnostic diff against Linux v7.4-rc7.
It targets only the MP1 14.0.1 initialization path and a 464-byte DpmClocks_t_v14_0_1.
It adds 29 kernel log lines containing the cached table, including reserved bytes.
Only use on a development kernel where you have independently confirmed that layout.
The patch was checked for applicability, not built or boot-tested here. A normal report needs no patch.

For a boot already instrumented with this patch, collect lines on that same machine and boot:

    sudo journalctl -k -b -o cat | grep DPM14RAW | python3 collect.py --from-log --binary capture.bin > capture.json
    sha256sum capture.bin
    python3 decode.py capture.bin

The parser selects the PCI address of the chosen GPU, accepts the first complete ordered snapshot
and refuses to overwrite a binary. The JSON includes the entire table as hex. Inspect reserved bytes
before publishing. If in doubt, share only the metadata. Run `python3 -B -m unittest test_capture`
to check the parser against the archived 8060S bytes formatted as diagnostic lines.

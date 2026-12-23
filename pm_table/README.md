# Strix Halo PM table capture

Collect one full PM telemetry snapshot on Linux x86-64. This is separate from DPMCLOCKS. The tool does not set clocks, voltage, fans or power limits. Live capture **does** send firmware mailbox commands and refresh the firmware's DRAM buffer.

| Processor | RSMU version | Raw bytes | Evidence |
|---|---|---:|---|
| Ryzen AI Max+ 395 / 8060S | `0x64020C` | 4136 | [Live Z13 capture with both gfxco4 rt2 and standalone halo_pm](https://github.com/maple-quartz18/radeon-8060s-telemetry/issues/2#issuecomment-7940079887), including data beyond byte 4096 |
| Ryzen AI Max+ PRO 495 / 8065S | `0x64020E` | 4168 | [Firmware metadata from @zzwong](https://github.com/maple-quartz18/radeon-8060s-telemetry/issues/1#issuecomment-7922129955), synthetic reader test only |

The standalone module is experimental. Z13 validation covered acquisition and framing. The first PRO 495 payload and independent evidence for the proposed 2992 + 1176 byte split are still needed. The collector checks the exact byte count and produces a SHA-256 digest for the returned payload. Segment boundaries and field meanings require separate evidence.

## Choose one backend

The [gfxco4 rt2 driver entry](../tools/ryzen_smu-gfxco4-rt2/README.md) links to the fixed Z13 source release.

**Existing gfxco4 rt2 on the 395:** use the existing `/dev/ryzen_smu_pm_snapshot` and binary `/sys/kernel/ryzen_smu_drv/pm_table_version`. Skip the build and module steps. The 3664-byte compatibility sysfs file cannot supply a full snapshot.

**Other systems:** the optional GPL-2.0-only module uses Linux's exported AMD SMN accessors on node 0. It accepts only AMD family 1Ah model 70h on x86-64. Check with `lscpu` (decimal family 26, model 112). Use matching kernel headers, a C compiler and make. Kernels without exported AMD SMN accessors, or requiring an unprovided module signature, are unsupported. No DKMS, boot changes or driver replacement are required.

Use an idle test system. **Do not load alongside ryzen_smu or other RSMU mailbox tools.** A module-local mutex cannot serialize with independent clients. Stop if a conflicting driver or client is present. Do not poll, run during a game, or run concurrently with tuning utilities. An unresponsive firmware mailbox can disrupt the desktop. The module stops further captures after a failed transaction. Investigate the kernel log before any further attempt.

From the repository root, review the code and build in a trusted checkout:

```sh
cd pm_table
make
# Only on an idle system with no other RSMU clients
test ! -d /sys/module/ryzen_smu && test ! -d /sys/kernel/ryzen_smu_drv && sudo insmod ./halo_pm.ko
```

## Capture once

From pm_table with Python 3.9+ (standard library), run as a user with device access. The standalone module requires CAP_SYS_RAWIO. Use a new output name each time.

```sh
sudo python3 -I -B capture.py --output idle.bin
# Only if you loaded the standalone module above
sudo rmmod halo_pm
```

The command prints JSON with version, byte count and SHA-256. Without --output it still captures once but prints only the summary. The raw file has mode 0600 and belongs to the invoking account (usually root). Existing files are never replaced. No network access or automatic uploads. Review binary data locally before sharing. A [reply to issue #1](https://github.com/maple-quartz18/radeon-8060s-telemetry/issues/1) with the JSON, CPU, model, BIOS, kernel, SMC version and workload is useful even without the binary. Please distinguish offline checks from live captures.

## Offline checks

```sh
python3 -B -m unittest -v
python3 -B capture.py --input example395.bin --version 0x64020C
python3 -B capture.py --input example495.bin --version 0x64020E
```

Supply your own headerless file. Offline version is a caller assertion. The reader checks the exact size, rejects constant data and computes a digest. It does not infer a version from length or decode fields.

## Interface and provenance

The protocol follows gfxco4 rt2 and the Strix Halo definitions in [amkillam/ryzen_smu](https://github.com/amkillam/ryzen_smu/blob/d2983668300dd2a598e5a7dc40e71ce0678cc270/smu.c). Each open of /dev/halo_pm queries 0x06, checks the version/length pair, reads the firmware address with 0x66, requests 0x65 with argument 3, and checks the address again before copying. Only 0xFD from 0x65 is retried, after 10 and 100 ms. The module rejects addresses overlapping system RAM. No physical address or arbitrary command is accepted from userspace.

Each descriptor holds one private copy. The standalone device prepends two little-endian u32 values (version, length). The Python reader strips that header. The rt2 device is headerless. Multiple reads on the same descriptor handle the 4 KiB boundary without combining separate refreshes. Userspace code follows the repository MIT license. The kernel module is GPL-2.0-only.

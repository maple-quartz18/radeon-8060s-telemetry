# Framework Desktop BIOS 3.00 and Flow Z13 BIOS 311

**The Framework package contains two SMU version families.** One matches the exact SMC version [@sdwilsh reported on two stock Framework Desktops](https://github.com/maple-quartz18/radeon-8060s-telemetry/issues/1#issuecomment-7901067242) with Ryzen AI Max+ PRO 495 / Radeon 8065S. Thanks for contributing these readings.

| Linux observations | Flow Z13 GZ302EA | Framework Desktop FRAMBMCP07 |
|---|---|---|
| BIOS | 311 | 03.00 |
| SMC program / version | 10 / 100.2.0 | 0 / 100.129.0 |
| Raw SMC word | 0x0A640200 | 0x00648100 |
| OD_RANGE | 600–2900 MHz | 600–3000 MHz |
| Raw DPMCLOCKS | [464 bytes](../dpmclocks.bin) | Still requested |

The Framework report includes a 2836 MHz reading under load on one machine. The 3000 MHz endpoint is a driver-reported limit, not a sustained measurement. The version match does not establish byte-for-byte identity with installed firmware.

## Offline comparison

[Machine-readable results and SHA-256 hashes](results.json) · [Python analysis](compare.py)

The Framework capsule contains matching primary and backup entries for both versions, each with a 384 KiB type 0x08 body and a 128 KiB type 0x12 body. The package supports the hypothesis of separate firmware lines. It does not establish a universal meaning for the high bit of the minor version or identify the hardware selection rule.

| Type 0x08 body | SMC word | RSMU 0x06 alternate branch | Branch when selector equals 2 | 0x65 transfer segments |
|---|---|---|---|---|
| ASUS 311 | 0x0A640200 | 0x64010C / 3548 B | 0x64020C / 4136 B | 2960 + 1176 B |
| Framework subtype 0 | 0x0A640E00 | 0x64010C / 3548 B | 0x64020C / 4136 B | 2960 + 1176 B |
| Framework subtype 2 | 0x00648100 | 0x64010E / 3580 B | 0x64020E / 4168 B | 2992 + 1176 B |

These are **PM telemetry** layouts. The second branch matches our Z13 runtime query. On the 495, [RSMU metadata](https://github.com/maple-quartz18/radeon-8060s-telemetry/issues/1#issuecomment-7922129955) confirms the 0x64020E version and 4168-byte total. The proposed segment lengths remain unverified. The firmware analysis predicts eight extra words in the first segment. This does not imply a uniform offset adjustment.

### Candidate field correspondence

The following pairs come from comparing neighboring pointer sequences and accumulator sources. They are research hypotheses, unsuitable as a validated decoder. The JSON lists the two pointer values for each selected offset.

| Candidate meaning | 0x64020C | 0x64020E |
|---|---|---|
| Rail 0 request / feedback | 0x320 / 0x324 | 0x33C / 0x340 |
| Rail 0 current / power | 0x328 / 0x32C | 0x344 / 0x348 |
| GFX voltage-related field, units unresolved | 0x54C | 0x56C |
| GFX clock | 0x558 | 0x578 |
| GFXOFF-related residency | 0xA34 | 0xA54 |

### What explains the extra 100 MHz?

The three bodies each contain three byte matches for float32 3000 and no aligned uint16 2900. Literal counts alone cannot identify a clock setting. Encoded values, runtime inputs and SKU-specific configuration remain possible. The next useful evidence is a native 495 DPMCLOCKS export showing MaxGfxClk and a trace of its producer. No cross-flashing inference follows from this comparison.

[Follow the MaxGfxClk initialization and export path](max-clock.md) across all three firmware versions.

## Reproduce locally

Download the [Framework PRO 400 series BIOS 3.00 EFI ZIP](https://downloads.frame.work/bios/Framework_Desktop_Ryzen_AI_MAX_400_BIOS_3.00_EFI.zip) from the [official release page](https://resources.frame.work/downloads/desktop/amd-ryzen-ai-max-400/) and the [ASUS GZ302EA BIOS 311 ZIP](https://dlcdnets.asus.com/pub/ASUS/GamingNB/Image/BIOS/122271/GZ302EAAS311.zip). Extract only GZ302EAAS.311 from the ASUS ZIP. Keep both inputs outside the checkout.

From the repository root with Python 3.9+:

    python3 framework495/compare.py /path/to/Framework_Desktop_Ryzen_AI_MAX_400_BIOS_3.00_EFI.zip /path/to/GZ302EAAS.311 > /tmp/halo-compare.json
    diff -u framework495/results.json /tmp/halo-compare.json

The script checks pinned SHA-256 digests of the Framework ZIP and ASUS capsule. It uses release-specific locations identified by static inspection and reads the Framework compressed entries in memory. It does not run vendor code, verify digital signatures, access hardware or write firmware files. Please share only reviewed observations in [issue #1](https://github.com/maple-quartz18/radeon-8060s-telemetry/issues/1).

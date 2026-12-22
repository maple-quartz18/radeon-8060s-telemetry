# Where MaxGfxClk comes from

The three SMU images use the same export instruction. Their initialization code accepts both a hardware field and a BIOS input. **Which input produced the extra 100 MHz on the PRO 495 remains unresolved.**

## From the table request to the write

The Linux [message definitions](https://github.com/torvalds/linux/blob/v7.4-rc7/drivers/gpu/drm/amd/pm/swsmu/inc/pmfw_if/smu_v14_0_0_ppsmc.h) and [table layout](https://github.com/torvalds/linux/blob/v7.4-rc7/drivers/gpu/drm/amd/pm/swsmu/inc/pmfw_if/smu14_driver_if_v14_0_0.h) identify TransferTableSmu2Dram as 0x0F and DPMCLOCKS as table 4. Firmware-local addresses below are hexadecimal.

The channel 0 handler at 1BA7C indexes 36-byte descriptors. Table 4's callback at 96A4 points to 4F1C8. It reads the maximum at 4F3A6. The conversion path uses a 1000.0 scale. Stores at 4F3A9 and 4F3BB fill offsets 456 and 460 respectively in a 464-byte table. This matches the [Z13 capture](../dpmclocks.json). We have no equivalent live 495 dump yet.

| Image | Initializer | Setter | Maximum slot | Alternate handler |
|---|---|---|---|---|
| Z13 100.2.0 | 2E808 | 20950 | 10018 | 2EDE8 |
| Framework 100.14.0 | 2E850 | 20970 | 10018 | 2EE30 |
| Framework 100.129.0 | 2EB00 | 20BA8 | 1005C | 2F0E4 |

The setter and exporter address the same zero-initialized float through different bases. For example, in 100.129.0, FFC8 + 94 = FF8C + D0 = 1005C. The alternate handler also calls the setter, so the initial value may change.

## Interpreting the initialization branches

The bit reader at 1C5C4 takes index 0x4CF9 and width 8. The scale 0.025 GHz gives a candidate H = 25 × N MHz. Table 0's import callback at 4F3E8 uses a 496-byte BIOS_IF buffer at 9730. The initializer reads a 16-bit candidate B at offset B8. Both sources have the same roles in the two Framework images.

The static interpretation is H when B is zero. With a nonzero B, the paths select B, min(B,H) or min(B,H+200) depending on platform conditions. The 200 MHz allowance is a conditional ceiling. It does not establish a 100 MHz uplift. Under the H-only hypothesis, 116 and 120 would give 2900 and 3000 MHz. Neither field value has been observed on hardware. The field's physical storage and the meaning of the firmware minor version's top bit remain unknown.

[Reproduce with the vendor packages](README.md#reproduce-locally). The clock_path records in [results.json](results.json) come from checking selected instructions, pointers and literals against the pinned images. The branch interpretation comes from offline Xtensa disassembly, not an execution trace. A conclusive comparison needs the runtime inputs, selected branch and final table on each machine.

## What a paired capture can distinguish

Use the raw DPMCLOCKS export to verify the final value. On the documented 464-byte layout, the little-endian word at offset `0x1CC` should be `b8 0b 00 00` for 3000 MHz. The archived Z13 export has `54 0b 00 00` there. Verify the layout before interpreting the offset.

| Runtime evidence | What it would establish under the static model |
|---|---|
| B is zero, N is 120 and the initializer's value survives to export | The 3000 MHz value came from the hardware input on that boot |
| B is 3000 and the selected path yields B | The BIOS input can account for the result. Record H and the selected path to see whether a ceiling also applied |
| H is 2800, B exceeds 3000 and the allowance branch is selected | The conditional H + 200 ceiling accounts for 3000 MHz |
| The alternate handler runs between initialization and export | Record its input and output before attributing the export value to the initializer |

These are hypothetical signatures. Include the firmware identity, raw N, raw BIOS_IF value B, selected path and final exported value from the same boot if those observations are available. A DPMCLOCKS-only submission still verifies the output. Compare against the [Z13 baseline](../example/pro495-comparison.md#dpmclocks).

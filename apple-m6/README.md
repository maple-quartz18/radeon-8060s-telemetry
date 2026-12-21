# What does Apple M6 reserve for the boot framebuffer?

**8.328125 MiB on one 16 GiB M6 Mac mini boot.** The Apple device tree exposes a region called `/vram`. Its address and length match a firmware carveout byte for byte. The name alone can be misleading if you are comparing this number with the UMA setting on a Strix Halo PC.

## Two records, one physical range

[Raw capture](sample.json) · Mac18,5 · T8152 · macOS 27.2.1 (26B131)

| Device-tree property | Raw bytes in hex |
| --- | --- |
| `/vram/reg` | `0080bbe4030100000040850000000000` |
| `carveout-memory-map/region-id-14` | `0080bbe4030100000040850000000000` |

Splitting the 16 bytes into two little-endian unsigned 64-bit integers gives a physical base of **0x103e4bb8000** and a length of **0x854000** (8,732,672 bytes). IORegistry also reports those values as `IODeviceMemory` address 1116234022912 and length 8732672. Count the range once.

## Why identify it as a boot framebuffer?

[Aurora Silicon’s m1n1 display code](https://github.com/aurora-silicon/m1n1/blob/da96901c6984df93e2d92e25ae261e5c292f4646/src/display.c#L163-L189) reads the first register range from `/vram` and checks its base against the boot video address. The [T8152 initialization path](https://github.com/aurora-silicon/m1n1/blob/da96901c6984df93e2d92e25ae261e5c292f4646/src/display.c#L622-L632) can reuse an existing firmware framebuffer directly. The [common mode-setting code](https://github.com/aurora-silicon/m1n1/blob/da96901c6984df93e2d92e25ae261e5c292f4646/src/display.c#L497-L516) can allocate a larger buffer if needed.

These source paths explain the interpretation of the device tree. We collected the sample from macOS. We did not run m1n1 on this boot or independently capture the boot video pointer.

## What this means for Strix Halo

[Linux AMDGPU documentation](https://docs.kernel.org/gpu/amdgpu/debugfs.html) describes APU VRAM as a carveout and GTT as GPU-accessible system memory. The AMD VRAM domain can hold buffers beyond the boot display. Comparing its entire capacity with this single Apple range would overstate the difference.

The measurement establishes a firmware reservation for this boot. It leaves three questions open.

- Does the size change across boots, display connections or resolutions?
- Which other regions serve the display controller, GPU firmware or graphics driver? This sample cannot establish a total GPU reservation or how long macOS retains this range.
- How much of a Z13 UMA allocation does the boot framebuffer actually need? This result alone gives no minimum safe BIOS UMA setting.

The macOS `iogpu.dynamic_lwm` setting governs a runtime wired-memory threshold. It does not supply either number decoded here.

## Reproduce on macOS

Run [capture.py](capture.py) with Python 3 from the repository root. No administrator privileges or third-party packages are needed.

```sh
python3 apple-m6/capture.py
```

The script looks for exact matches across region IDs. An empty match list leaves the mapping unresolved. For a manual check, inspect the two nodes locally.

```sh
ioreg -p IODeviceTree -r -n vram -l
ioreg -p IODeviceTree -r -n carveout-memory-map -l
```

For a useful comparison, capture two boots on the same Mac with different display connections. Record which display was attached at power-on and share only the selected JSON fields after review. Avoid posting a full IORegistry dump.

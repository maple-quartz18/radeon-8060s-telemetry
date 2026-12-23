# amdgpu_top for Strix Halo

Use the fixed source release [v0.11.5-strix-halo](https://github.com/maple-quartz18/amdgpu_top-strix-halo/releases/tag/v0.11.5-strix-halo), built from commit `339d37d` on upstream amdgpu_top v0.11.5. The public fork retains upstream history and licensing.

## Build and collect

With a Rust 2024 toolchain and the Linux build dependencies described in the pinned source, run:

```bash
git clone --branch v0.11.5-strix-halo https://github.com/maple-quartz18/amdgpu_top-strix-halo.git
cd amdgpu_top-strix-halo
cargo build --release --locked --no-default-features --features dynamic_loading_package
./target/release/amdgpu_top --json --gpu-metrics > gpu-metrics.json
./target/release/amdgpu_top --apu --no-pc --json -n 3 > live.jsonl
```

The `strix_halo` JSON object includes the 264-byte GPU Metrics v3.0 record,
independent GFX and APU power in mW, 16 CPU C0 percentages, UMA DRAM read
and write rates, frequency limits, and raw throttle counters with sample deltas.
RT2 can be enabled with `AMDGPU_TOP_RT2=1` where the snapshot device is
accessible. PM field `0x54C` remains an uncalibrated raw value.
[Usage and field details](https://github.com/maple-quartz18/amdgpu_top-strix-halo/blob/v0.11.5-strix-halo/STRIX-HALO.md).

Live collection was verified on a Z13 with Ryzen AI Max+ 395 / Radeon 8060S.
PRO 495 validation is pending. For the separate raw PM Table and DPMCLOCKS
workflows, use the [research tracker](../../README.md#radeon-8065s-research-tracker).

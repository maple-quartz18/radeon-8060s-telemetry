# Z13 · 24 AMDGPU parameters

Observed on the [documented boot](README.md). Each parameter occurred once. This is an experiment log, not a recommended boot preset. A matching value shows driver acceptance only.

| Parameter | Boot request | Module readback |
|---|---:|---:|
| `amdgpu.discovery` | 1 | 1 |
| `amdgpu.msi` | 1 | 1 |
| `amdgpu.dpm` | 1 | 1 |
| `amdgpu.aspm` | 1 | 1 |
| `amdgpu.bapm` | 1 | 1 |
| `amdgpu.exp_hw_support` | 1 | 1 |
| `amdgpu.lbpw` | 1 | 1 |
| `amdgpu.dc` | 1 | 1 |
| `amdgpu.freesync_video` | 1 | 1 |
| `amdgpu.sg_display` | 1 | 1 |
| `amdgpu.pcie_p2p` | Y | Y |
| `amdgpu.rebar` | 1 | 1 |
| `amdgpu.tmz` | 0 | 0 |
| `amdgpu.sched_jobs` | 64 | 64 |
| `amdgpu.compute_multipipe` | 1 | 1 |
| `amdgpu.async_gfx_ring` | 1 | 1 |
| `amdgpu.uni_mes` | 1 | 1 |
| `amdgpu.cwsr_enable` | 1 | 1 |
| `amdgpu.umsch_mm` | 1 | 1 |
| `amdgpu.user_queue` | 1 | 1 |
| `amdgpu.gpu_recovery` | 1 | 1 |
| `amdgpu.ptl` | 1 | 1 |
| `amdgpu.vm_update_mode` | 0 | 0 |
| `amdgpu.vm_fragment_size` | 9 | 9 |

PTL means Peak TOPS Limiter. The live parameter was 1, but the device did not expose ptl/ptl_enable. The [driver checks hardware support](https://github.com/torvalds/linux/blob/v7.4-rc7/drivers/gpu/drm/amd/amdgpu/amdgpu_psp.c#L2062-L2082) before publishing these attributes. No active limit was established. The next boot configuration was subsequently set to 2, which was **not running at capture time**.

PCI interrupt inspection confirmed MSI-X. The boot log showed Display Core on DCN 3.5.1, TMZ disabled and SMU initialization successful. Optional RAS, RAP and Secure Display TA firmware was unavailable. No conclusion about sustained stability follows from startup alone.

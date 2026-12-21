# Radeon 8060S · UMA, BAR visibility and GPU VM

ASUS ROG Flow Z13 GZ302EA · Ryzen AI Max+ 395 · 64 GiB LPDDR5X · GC 11.5.1 · CachyOS 7.4.0-rc7-1-cachyos-rc

[Raw readback](z13.json) · [Read-only collector](collect.py) · [24 boot parameters](parameters.md)

**All 512 MiB of reserved VRAM were CPU-visible.** The system also reported about 61.94 GiB of GTT capacity. These observations describe different resources. They do not mean that the machine has a 64 GiB PCI BAR or that GTT is additional physical memory.

## UMA compared with Resizable BAR

The first two columns are architectural examples. Only the last column is measured on this machine.

| Property | Discrete GPU, small BAR | Discrete GPU, large ReBAR | Z13 UMA |
|---|---|---|---|
| Physical memory | Separate VRAM and system RAM | Separate VRAM and system RAM | Shared LPDDR5X |
| CPU-visible VRAM | Often a 256 MiB window | Can cover all VRAM | 512 of 512 MiB reserved |
| CPU access to local GPU memory | PCIe | PCIe | On-package interconnect to shared memory |
| Copies | May be needed | May still be needed | Some can be avoided with suitable allocations |
| Bandwidth | Separate memory pools | Separate memory pools | CPU and GPU share memory bandwidth |

### PCI resources on this Z13

| BAR | Size | Type |
|---|---:|---|
| 0 | 512 MiB | 64-bit prefetchable memory |
| 2 | 2 MiB | 64-bit prefetchable memory |
| 4 | 256 B | I/O |
| 5 | 1 MiB | 32-bit non-prefetchable memory |

The active UMA index was 0. Both mem_info_vram_total and mem_info_vis_vram_total returned 536870912 bytes. The GTT reading was 66504335360 bytes. No Resizable BAR capability appeared in lspci and resource0_resize was absent. The [GMC 11 initialization path](https://github.com/torvalds/linux/blob/v7.4-rc7/drivers/gpu/drm/amd/amdgpu/gmc_v11_0.c#L687-L713) skips framebuffer BAR resizing on APUs. Setting rebar=1 did not demonstrate resizing.

## GPU page tables

| vm_update_mode | Graphics VM | Compute VM | Evidence |
|---:|---|---|---|
| -1 | SDMA | CPU | Expected on this fully visible x86-64 system under the automatic policy |
| 0 | SDMA | SDMA | Both observed below |
| 1 | CPU | SDMA | Driver logic |
| 2 | SDMA | CPU | Driver logic |
| 3 | CPU | CPU | Driver logic |

A DRM render-node open followed by KFD VM acquisition produced these dynamic-debug messages in the same test process. Device and process identifiers have been removed. This verified backend selection without submitting a workload. A Vulkan compute queue does not by itself imply conversion to a KFD compute VM.

~~~text
amdgpu_vm_init: VM update mode is SDMA
amdgpu_vm_make_compute: VM update mode is SDMA
vm size is 262144 GB, 4 levels, block size is 9-bit, fragment size is 9-bit
~~~

The configured fragment granularity is 4096 × 2⁹ = 2 MiB. Individual mappings still depend on alignment and contiguity. The 256 TiB virtual address space does not represent allocated RAM. See [VM initialization](https://github.com/torvalds/linux/blob/v7.4-rc7/drivers/gpu/drm/amd/amdgpu/amdgpu_vm.c#L2663-L2784) and [automatic selection](https://github.com/torvalds/linux/blob/v7.4-rc7/drivers/gpu/drm/amd/amdgpu/amdgpu_vm.c#L2967-L2983).

## Compute queue distribution

| compute_multipipe | Allocation policy |
|---:|---|
| -1 | Automatic. GC newer than 9.0.0 selects spreading on this path. |
| 0 | Fill consecutive slots within a pipe before using another. |
| 1 | Spread queues across pipes. Observed on this boot. |

| MEC 1 pipe | Queue 0 ring | Queue 1 ring |
|---:|---|---|
| 0 | comp_1.0.0 | comp_1.0.1 |
| 1 | comp_1.1.0 | comp_1.1.1 |
| 2 | comp_1.2.0 | comp_1.2.1 |
| 3 | comp_1.3.0 | comp_1.3.1 |

The kernel logged “forcing compute pipe policy 1”. The [queue allocation code](https://github.com/torvalds/linux/blob/v7.4-rc7/drivers/gpu/drm/amd/amdgpu/amdgpu_gfx.c#L154-L242) predicts the same policy under auto. These are queue slots, not compute units. There was no controlled comparison of crash rates or game performance.

## Reproduce the readback

Run `python3 amdgpu/collect.py card1` from the repository root, substituting the appropriate AMD DRM card. The script reads selected sysfs files and only the listed module options from the running command line. It does not collect identifiers such as boot UUIDs, change settings or enable tracing. BAR sizes and dynamic-debug observations above were recorded separately. Use `lspci -vv` for the GPU's PCI resources. Review output before sharing.

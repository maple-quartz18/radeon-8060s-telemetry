"""Read-only, allowlisted AMDGPU checks. No command line or full logs exported."""
import json
import platform
import sys
from pathlib import Path

PARAMS = """discovery msi dpm aspm bapm exp_hw_support lbpw dc freesync_video sg_display pcie_p2p rebar tmz sched_jobs compute_multipipe async_gfx_ring uni_mes cwsr_enable umsch_mm user_queue gpu_recovery ptl vm_update_mode vm_fragment_size""".split()
card = sys.argv[1] if len(sys.argv)>1 else "card1"
device = Path("/sys/class/drm") / card / "device"
if (device / "vendor").read_text().strip() != "0x1002":
    raise SystemExit("Select an AMD DRM card")
args = Path("/proc/cmdline").read_text().split()
report = {"kernel": platform.release(), "parameters": {}}
for key in PARAMS:
    path = Path("/sys/module/amdgpu/parameters") / key
    prefix = "amdgpu." + key + "="
    report["parameters"][key] = {
        "requested": [a[len(prefix):] for a in args if a.startswith(prefix)],
        "readback": path.read_text().strip() if path.exists() else None,
    }
for key in ["device", "revision", "uma/carveout", "uma/carveout_options",
            "mem_info_vram_total", "mem_info_vis_vram_total", "mem_info_gtt_total"]:
    path = device / key
    report[key] = path.read_text().strip() if path.exists() else None
report["ptl_node"] = (device / "ptl/ptl_enable").exists()
report["bar0_resize_node"] = (device / "resource0_resize").exists()
print(json.dumps(report, indent=2))

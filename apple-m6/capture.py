"""Read only selected Apple device-tree properties. Requires macOS and Python 3."""
import json
import plistlib
import struct
import subprocess


def read(*cmd):
    return subprocess.check_output(cmd).decode().strip()


def node(name):
    items = plistlib.loads(subprocess.check_output(
        ["ioreg", "-a", "-p", "IODeviceTree", "-r", "-n", name, "-d", "1"]))
    if len(items) != 1:
        raise ValueError(f"Expected exactly one {name} node")
    return items[0]


def decode(reg, regions):
    base, size = struct.unpack("<QQ", reg)
    return {
        "vram_reg_hex": reg.hex(),
        "base": hex(base),
        "bytes": size,
        "MiB": size / 2**20,
        "matching_carveouts": {
            k: v.hex() for k, v in regions.items()
            if k.startswith("region-id-") and v == reg
        },
    }


if __name__ == "__main__":
    result = {k: read("sysctl", "-n", k) for k in
              ("hw.model", "machdep.cpu.brand_string", "hw.memsize")}
    result["macOS_build"] = read("sw_vers", "-buildVersion")
    result.update(decode(node("vram")["reg"], node("carveout-memory-map")))
    print(json.dumps(result, indent=2))

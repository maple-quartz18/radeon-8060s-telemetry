#!/usr/bin/env python3
"""Read AMD GPU metadata and optionally recover an annotated DPMCLOCKS dump."""
import argparse
import hashlib
import json
import platform
import re
import struct
import sys
from pathlib import Path

DRM = Path("/sys/class/drm")


def read(path):
    try:
        return path.read_text(errors="replace").strip()
    except OSError:
        return ""


def discover():
    return {c.name: c / "device" for c in DRM.glob("card*")
            if re.fullmatch(r"card\d+", c.name)
            and read(c / "device/vendor") == "0x1002"}


def extract(lines, bdf):
    """Accept one complete, ordered, device-specific 14.0.1 snapshot."""
    pattern = re.compile(r"amdgpu " + re.escape(bdf) +
                         r": .*?DPM14RAW (\d+) ([0-9a-fA-F]{32})$")
    data = bytearray()
    for line in lines:
        match = pattern.search(line.strip())
        if not match:
            continue
        offset = int(match[1])
        if offset == 0:
            data.clear()
        if offset != len(data):
            data.clear()
            continue
        data.extend(bytes.fromhex(match[2]))
        if len(data) == 464:
            return bytes(data)
    raise ValueError("No complete DPM14RAW capture for this GPU; check the diagnostic kernel and boot.")


def snapshot(card, dev):
    bdf = dev.resolve().name
    minor = read(dev.parent / "dev").split(":")[-1]
    firmware = Path("/sys/kernel/debug/dri") / minor / "amdgpu_firmware_info"
    lines = read(firmware).splitlines() if minor.isdigit() else []
    smc = next((s for s in lines if s.startswith("SMC feature version:")), None)
    cpu = re.search(r"AMD RYZEN AI MAX\+? (?:PRO )?\d+ w/ Radeon \d+S",
                    read(Path("/proc/cpuinfo")), re.I)
    report = dict(kernel=platform.release(), cpu=cpu[0] if cpu else None,
                  card=card, pci_id=read(dev / "device"), revision=read(dev / "revision"),
                  smc=smc, bios=read(Path("/sys/class/dmi/id/bios_version")))
    for ip in ("GC", "MP1"):
        base = dev / "ip_discovery/die/0" / ip / "0"
        values = [read(base / key) for key in ("major", "minor", "revision")]
        report[ip] = ".".join(values) if all(values) else None
    od = read(dev / "pp_od_clk_voltage")
    report["od_range"] = next((s.strip() for s in od.splitlines()
                               if s.strip().startswith("SCLK:")), None)
    return report, bdf


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--card", help="DRM card name, e.g. card1")
    parser.add_argument("--from-log", action="store_true", help="parse diagnostic kernel lines from stdin")
    parser.add_argument("--binary", type=Path, help="optional new output file for --from-log")
    args = parser.parse_args()
    cards = discover()
    if args.binary and not args.from_log:
        parser.error("--binary requires --from-log")
    name = args.card or (next(iter(cards)) if len(cards) == 1 else None)
    if name not in cards:
        parser.error("Choose --card from: " + ", ".join(cards) if cards else "No AMD DRM card found")
    report, bdf = snapshot(name, cards[name])
    if args.from_log:
        try:
            data = extract(sys.stdin, bdf)
        except ValueError as exc:
            parser.error(str(exc))
        low, high = struct.unpack_from("<II", data, 456)
        if not 0 < low <= high <= 10000:
            parser.error("Unexpected GFX range; verify the table layout")
        report["dpmclocks"] = dict(size=len(data), sha256=hashlib.sha256(data).hexdigest(),
                                   min_mhz=low, max_mhz=high, hex=data.hex())
        if args.binary:
            with args.binary.open("xb") as out:
                out.write(data)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

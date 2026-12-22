#!/usr/bin/env python3
"""Collect one Strix Halo PM table or validate an existing raw file."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import struct
import sys
import tempfile

SIZES = {0x64020C: 4136, 0x64020E: 4168}
HALO = Path('/dev/halo_pm')
RT2 = Path('/dev/ryzen_smu_pm_snapshot')


def read_exact(stream, size):
    data = bytearray()
    while len(data) < size:
        chunk = stream.read(size - len(data))
        if not chunk:
            raise ValueError(f'short read: {len(data)} of {size} bytes')
        data.extend(chunk)
    return bytes(data)


def read_table(stream, version=None):
    if version is None:
        version, size = struct.unpack('<II', read_exact(stream, 8))
        if SIZES.get(version) != size:
            raise ValueError(f'unsupported header: {version:#x}, {size} bytes')
    if version not in SIZES:
        raise ValueError(f'unsupported table version {version:#x}')
    data = read_exact(stream, SIZES[version])
    if stream.read(1):
        raise ValueError('unexpected trailing data')
    if len(set(data)) == 1:
        raise ValueError('constant payload, capture rejected')
    return version, data


def live():
    if HALO.exists() and (RT2.exists() or Path('/sys/module/ryzen_smu').exists()
                          or Path('/sys/kernel/ryzen_smu_drv').exists()):
        raise ValueError('conflicting mailbox drivers; do not use both')
    if RT2.exists():
        meta = Path('/sys/kernel/ryzen_smu_drv/pm_table_version').read_bytes()
        if meta != struct.pack('<I', 0x64020C):
            raise ValueError('expected gfxco4 rt2 version 0x64020C')
        with RT2.open('rb', buffering=0) as f:
            return 'rt2', *read_table(f, 0x64020C)
    if not HALO.exists():
        raise ValueError('no snapshot device; see pm_table/README.md')
    with HALO.open('rb', buffering=0) as f:
        return 'halo_pm', *read_table(f)


def report(source, version, data):
    return dict(schema=1, source=source, version=f'0x{version:06X}',
                bytes=len(data), sha256=hashlib.sha256(data).hexdigest(),
                segment_lengths=None)


def save(path, data):
    # Publish only a complete file, never replace an existing path or symlink.
    with tempfile.NamedTemporaryFile(dir=path.parent) as tmp:
        tmp.write(data)
        tmp.flush()
        os.fsync(tmp.fileno())
        os.link(tmp.name, path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, help='offline raw .bin (requires --version)')
    parser.add_argument('--version', type=lambda s: int(s, 0), help='e.g. 0x64020E')
    parser.add_argument('--output', type=Path, help='new headerless binary, mode 0600')
    args = parser.parse_args()
    if bool(args.input) != (args.version is not None):
        parser.error('--input and --version must be supplied together')
    try:
        if args.input:
            with args.input.open('rb') as f:
                version, data = read_table(f, args.version)
            source = 'offline-user-version'
        else:
            source, version, data = live()
        if args.output:
            save(args.output, data)
        print(json.dumps(report(source, version, data), indent=2))
    except (OSError, ValueError) as err:
        parser.exit(1, f'capture failed: {err}\n')


if __name__ == '__main__':
    main()

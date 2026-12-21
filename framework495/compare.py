"""Inspect two pinned vendor releases offline. Print metadata only."""
import argparse
import hashlib
import json
import struct
import zipfile
import zlib
from pathlib import Path

FW = "a0b9000cbc1ff0fba05327904207c5ecfdf13a44d1bdce515930c055278c2959"
ASUS = "689da825bbf8d4fab9b24d119e59301bfcecf1e7e7c2f1c913e3eda081c6d388"


def digest(b):
    return hashlib.sha256(b).hexdigest()


def check(ok):
    if not ok:
        raise ValueError("Unexpected release or firmware layout")


def word(b, i):
    return struct.unpack_from("<I", b, i)[0]


def literal(b, pc):
    # Xtensa L32R, backward PC-relative literal pool
    check(b[pc] & 15 == 1)
    disp = struct.unpack_from("<H", b, pc + 1)[0] - 65536
    return word(b, ((pc + 3) & ~3) + disp * 4)


def clock_path(b):
    """Check selected Xtensa instructions in the three pinned images."""
    init, setter = {0x0a640200: (0x2e808, 0x20950),
                    0x0a640e00: (0x2e850, 0x20970),
                    0x00648100: (0x2eb00, 0x20ba8)}[word(b, 0)]

    def call8(pc):
        ins = int.from_bytes(b[pc:pc+3], "little", signed=True)
        check(ins & 63 == 37)
        return ((pc+4) & ~3) + (ins >> 6)*4

    check(word(b, 0x6130 + 15*8) == 0x1ba7c)
    check(word(b, 0x95c0 + 4*36 + 84) == 0x4f1c8)
    check(word(b, 0x95c0 + 80) == 0x4f3e8 and literal(b, 0x4f3ed) == 0x9730)
    check(literal(b, init+3) == 0x4cf9 and b[init+6:init+8] == bytes.fromhex("0c8b"))
    check(call8(init+8) == 0x1c5c4 and literal(b, init+14) == 0x3ccccccd)
    check(literal(b, init+22) == 0x9730 and literal(b, init+25) == 0x3a83126f)
    check(b[init+31:init+34] == bytes.fromhex("92135c"))
    check(call8(init+0xf2) == setter)
    check(b[setter+8:setter+10] == bytes.fromhex("2342"))
    dst = literal(b, init+0xec) + 4*b[setter+10]
    check(b[0x4f3a6:0x4f3a8] == bytes.fromhex("0305"))
    src = literal(b, 0x4f361) + 4*b[0x4f3a8]
    check(dst == src and word(b, src) == 0)
    check(literal(b, 0x4f394) == 0x408f4000)
    check(b[0x4f3bb:0x4f3c1] == bytes.fromhex("a26173c2a1d0"))
    return dict(initializer=hex(init), setter=hex(setter), max_slot=hex(src),
                alternate_handler=hex(word(b, 0x6658)), export_pc="0x4f1c8",
                max_store_pc="0x4f3bb", max_offset=460, table_bytes=464)


def analyze(b, table, pointers, acc, sources, count_pc, size_pc, tail_pc):
    query = word(b, table + 6 * 8)
    transfer = word(b, table + 0x65 * 8)
    options = []
    for delta in (9, 18):
        size = literal(b, query + delta)
        version = literal(b, query + delta + 3)
        options.append(dict(version=hex(version), size=size))
    first = literal(b, size_pc)
    check(b[count_pc:count_pc+2] == bytes.fromhex("d2a2"))
    check((512 + b[count_pc+2]) * 4 == first)
    check(b[tail_pc:tail_pc+3] == bytes.fromhex("a2a498"))
    check(first + 0x498 == options[1]["size"])
    offsets = ([0x33c, 0x340, 0x344, 0x348, 0x56c, 0x578, 0xa54]
               if table == 0x6740 else [0x320, 0x324, 0x328, 0x32c, 0x54c, 0x558, 0xa34])
    mapping = {}
    for off in offsets:
        slot = word(b, pointers + off)
        check(0 <= slot - acc < 0x488)
        mapping[hex(off)] = [hex(slot), hex(word(b, sources + slot - acc))]
    return dict(version=f"0x{word(b, 0):08x}", sha256=digest(b), query_pc=hex(query),
                transfer_pc=hex(transfer), pm_candidates=options,
                clock_path=clock_path(b), segments=[first, 0x498], candidate_pointers=mapping,
                aligned_u16_2900=sum(x == 2900 for x, in struct.iter_unpack("<H", b)),
                float32_3000=b.count(struct.pack("<f", 3000)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("framework_zip", type=Path)
    parser.add_argument("asus_capsule", type=Path)
    args = parser.parse_args()
    old = args.asus_capsule.read_bytes()
    check(digest(old) == ASUS and digest(args.framework_zip.read_bytes()) == FW)
    with zipfile.ZipFile(args.framework_zip) as archive:
        cap = archive.read("Framework_Desktop_Ryzen_AI_MAX_400_capsule_signed_3.00.cap")
    base = 0x2ffb6c
    check(cap[base:base+4] == b"$PL2" and word(cap, base+8) == 60)
    blobs, entries = {}, {}
    for i in range(60):
        tag, size, address = struct.unpack_from("<IIQ", cap, base+16+i*16)
        if tag not in (8, 0x208, 0x12, 0x212):
            continue
        check(address >> 62 == 2)
        start = base + (address & ((1 << 62) - 1))
        h = cap[start:start+size]
        check(h[16:20] == b"$PS1" and h == cap[start+0x600000:start+0x600000+size])
        body = zlib.decompress(h[256:])
        check(len(body) == word(h, 0x50) and body[:4] == h[96:100])
        blobs[tag] = body
        entries[hex(tag)] = dict(offset=hex(start), size=len(body),
                                 version=f"0x{word(body, 0):08x}", sha256=digest(body))
    result = dict(capsule_sha256=digest(cap), entries=entries,
                  z13=analyze(old[0x3b2600:0x412600], 0x6730, 0xb1d0, 0x184e0, 0xad40, 0x514d3, 0x517c0, 0x517f8),
                  framework_0=analyze(blobs[8], 0x6730, 0xb1d0, 0x18560, 0xad40, 0x514eb, 0x517d8, 0x51810),
                  framework_2=analyze(blobs[0x208], 0x6740, 0xb1e0, 0x18660, 0xad30, 0x514e1, 0x517d0, 0x51808))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

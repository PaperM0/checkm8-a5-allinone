#!/usr/bin/env python3
"""Build a single all-in-one picom8 image (S5L8940 / 8942 / 8945) from the
three official per-SoC UF2 files.

    python3 make_picom8_allinone.py upstream/ picom8-allinone.uf2

`upstream/` must contain 8940.uf2, 8942.uf2 and 8945.uf2 (from
LukeZGD/Legacy-iOS-Kit-Keys checkm8-pico.zip).

What the three official images share / differ in
------------------------------------------------
* Code is identical.  The firmware already reads the CPID from the DFU
  serial string and branches to a per-SoC setup routine:
      cpid == 8942 -> config 0x82E0, record 0x8738
      cpid == 8945 -> config 0x8338, record 0x8758
      cpid == 8940 -> config 0x8288, record 0x8718
* Each official UF2 only has the data of *its* SoC filled in.  The three
  images differ in 152 bytes total:
      - 88-byte config blocks      (0x8288 / 0x82E0 / 0x8338)
      - 32-byte record blocks      (0x8718 / 0x8738 / 0x8758)
      - 4 words inside the shared payload copied from 0x8390
        (file offsets 0x84B0, 0x85F8, 0x85FC, 0x8600)
* The payload block is shared by all branches (every branch copies 0x2C0
  bytes from 0x8390), so a single image cannot hold three different copies.
  Two tiny wrappers (see wrappers.s / wrappers.bin, appended at 0x1000A000)
  replace the 8942 / 8945 branches' memcpy call: they copy as before and
  then patch the four SoC-specific words in the copied buffer.
"""
import struct
import sys
from pathlib import Path

UF2_MAGIC0 = 0x0A324655
UF2_MAGIC1 = 0x9E5D5157
UF2_END = 0x0AB16F30

# file offsets inside the firmware image (image is linked at 0x10000000)
CFG_8940, CFG_8942, CFG_8945 = 0x8288, 0x82E0, 0x8338
REC_8940, REC_8942, REC_8945 = 0x8718, 0x8738, 0x8758
WRAPPER_ADDR = 0xA000          # file offset == 0x1000A000 - 0x10000000
MARKER_ADDR = 0xA0C0
MARKER = b"picom8 all-in-one v1.1 (A5 8940/8942/8945) - merged by PaperMo (Github@PaperM0)\x00"

BL_8942 = 0xE1C               # bl memcpy in the 8942 branch (0x10000E1C)
BL_8945 = 0xEFC               # bl memcpy in the 8945 branch (0x10000EFC)
WRAP_8942 = 0x1000A000        # wrap8942 (from wrappers.bin / wrappers.s)
WRAP_8945 = 0x1000A054        # wrap8945


def uf2_to_bin(path: Path) -> bytes:
    raw = path.read_bytes()
    out = bytearray()
    for off in range(0, len(raw), 512):
        blk = raw[off:off + 512]
        if len(blk) < 512:
            break
        m0, m1 = struct.unpack_from("<II", blk, 0)
        if m0 != UF2_MAGIC0 or m1 != UF2_MAGIC1:
            raise ValueError(f"{path}: not a UF2 block at {off:#x}")
        size = struct.unpack_from("<I", blk, 16)[0]
        out += blk[32:32 + size]
    return bytes(out)


def bin_to_uf2(data: bytes, template: Path, out: Path) -> None:
    hdr = template.read_bytes()[:32]
    flags, fam = struct.unpack_from("<I", hdr, 8)[0], struct.unpack_from("<I", hdr, 28)[0]
    n = (len(data) + 255) // 256
    buf = bytearray()
    for i in range(n):
        chunk = data[i * 256:(i + 1) * 256].ljust(256, b"\xff")
        h = bytearray(hdr)
        struct.pack_into("<IIIIII", h, 8, flags, 0x10000000 + i * 256, 256, i, n, fam)
        buf += h + chunk + b"\x00" * (476 - 256) + struct.pack("<I", UF2_END)
    out.write_bytes(buf)


def patch_bl(buf: bytearray, at: int, target: int) -> None:
    """Patch a Thumb-2 BL instruction at file offset `at` to jump to `target`."""
    off = target - (at + 4 + 0x10000000)
    s = (off >> 24) & 1
    i1 = (off >> 23) & 1
    i2 = (off >> 22) & 1
    j1 = (~(i1 ^ s)) & 1
    j2 = (~(i2 ^ s)) & 1
    imm10 = (off >> 12) & 0x3FF
    imm11 = (off >> 1) & 0x7FF
    hw1 = 0xF000 | (s << 10) | imm10
    hw2 = 0xD000 | (j1 << 13) | (j2 << 11) | imm11
    struct.pack_into("<HH", buf, at, hw1, hw2)


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    up = Path(sys.argv[1])
    out = Path(sys.argv[2])
    b = {n: bytearray(uf2_to_bin(up / f"{n}.uf2")) for n in ("8940", "8942", "8945")}
    base = bytearray(b["8940"])

    # per-SoC config + record blocks
    base[CFG_8942:CFG_8942 + 0x58] = b["8942"][CFG_8942:CFG_8942 + 0x58]
    base[CFG_8945:CFG_8945 + 0x58] = b["8945"][CFG_8945:CFG_8945 + 0x58]
    base[REC_8942:REC_8942 + 0x20] = b["8942"][REC_8942:REC_8942 + 0x20]
    base[REC_8945:REC_8945 + 0x20] = b["8945"][REC_8945:REC_8945 + 0x20]

    # wrappers + redirect the 8942/8945 payload copies to them
    wrappers = (Path(__file__).with_name("wrappers.bin")).read_bytes()
    if len(base) < WRAPPER_ADDR + len(wrappers):
        base.extend(b"\xff" * (WRAPPER_ADDR + len(wrappers) - len(base)))
    base[WRAPPER_ADDR:WRAPPER_ADDR + len(wrappers)] = wrappers
    patch_bl(base, BL_8942, WRAP_8942)
    patch_bl(base, BL_8945, WRAP_8945)

    # marker string (does not affect behaviour; visible with strings)
    if len(base) < MARKER_ADDR + len(MARKER):
        base.extend(b"\xff" * (MARKER_ADDR + len(MARKER) - len(base)))
    base[MARKER_ADDR:MARKER_ADDR + len(MARKER)] = MARKER

    bin_to_uf2(bytes(base), up / "8940.uf2", out)
    print(f"wrote {out} ({out.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

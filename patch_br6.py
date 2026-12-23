#!/usr/bin/env python3
"""Make an AODELAN BR-6 (camera version, firmware 1.10) take photos instead of video on Fujifilm.

Usage: python3 patch_br6.py BR6_PC_UPDATA_V1d10.bin [output.bin]
"""
import hashlib
import pathlib
import sys

OFFICIAL_SHA256 = "c44cb0337f5763f2df46f1f2842f77d957ae9663a69fe9d2cd0694c324819766"
BUTTON = 0x878B  # top byte of: ori s0, s0, 0x40


def checksum_ok(fw):
    header = fw[0x200:0x210]
    return (sum(fw[0x8000:0x74000]) & 0xFFFF == int.from_bytes(header[7:9], "big")
            and sum(header[:15]) & 0xFF == header[15])


def patch(original):
    if hashlib.sha256(original).hexdigest() != OFFICIAL_SHA256:
        raise ValueError("this is not the official BR-6 camera firmware 1.10; nothing was written")
    fw = bytearray(original)
    fw[BUTTON] = 0x03  # 0x40 (video) becomes 0x30 (full shutter press)
    fw[0x207:0x209] = (sum(fw[0x8000:0x74000]) & 0xFFFF).to_bytes(2, "big")
    fw[0x20F] = sum(fw[0x200:0x20F]) & 0xFF
    if not checksum_ok(fw) or sum(a != b for a, b in zip(original, fw)) != 3:
        raise ValueError("self-check failed; nothing was written")
    return bytes(fw)


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    source = pathlib.Path(sys.argv[1])
    target = pathlib.Path(sys.argv[2]) if len(sys.argv) == 3 else source.with_name("BR6_V1.10_PHOTO.bin")
    if target.exists():
        sys.exit(f"Error: {target} already exists; not overwriting it")
    try:
        target.write_bytes(patch(source.read_bytes()))
    except (OSError, ValueError) as error:
        sys.exit(f"Error: {error}")
    print(f"Wrote {target}")


if __name__ == "__main__":
    main()

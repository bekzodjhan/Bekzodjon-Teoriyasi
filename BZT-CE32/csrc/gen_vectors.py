#!/usr/bin/env python3
"""Generate encoder test vectors from the normative Python implementation.

stdout: "<format> <hex bits of the binary64 input> <8 hex digits expected code>"
"""
import pathlib
import random
import struct
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from bzt_ce32 import FORMATS                       # noqa: E402

rng = random.Random(20)


def values(n=4000):
    out = []
    for _ in range(n):
        kind = rng.randrange(6)
        if kind == 0:
            out.append(rng.uniform(-1, 1))
        elif kind == 1:
            out.append(rng.uniform(-200, 200))
        elif kind == 2:
            out.append(rng.uniform(1, 128))
        elif kind == 3:
            out.append(rng.uniform(1, 128) + rng.choice([1e-7, 1e-5, 1e-3, 0.1, 0.3]))
        elif kind == 4:
            out.append(rng.uniform(-1e-6, 1e-6))
        else:
            out.append(rng.choice([1.0, 0.5, 2.0, 128.0, 64.0, 32.0, 1e-7, 1e7, 0.0]))
    out += [0.5, 1.0, 1.0 + 1e-7, 12.999999, 127.999999, 128.0, 1e-30, 1e30, -1.0, -127.5]
    return out


def main() -> None:
    vals = values()
    for name in ("a21", "a21_fix", "a22", "a23"):
        fmt = FORMATS[name]
        for v in vals:
            code = fmt.encode_frac(v)
            bits = struct.unpack("<Q", struct.pack("<d", v))[0]
            print(f"{name} {bits:016x} {code:08x}")


if __name__ == "__main__":
    main()

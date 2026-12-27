"""Position+velocity: velocity-predicted coding against SZ3 and independent BZT-P."""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from bztp.bench import datasets, sz3                   # noqa: E402
from bztp.codec import encode                          # noqa: E402
from bztp.vpredict import decode_pair, encode_pair     # noqa: E402


def main():
    sets = [(n, c) for n, c in datasets() if "X" in c]
    for tol in (1e-2, 1e-4, 1e-6):
        tot = np.zeros(4)
        print(f"\ntol={tol:g}\n| set | SZ3 | BZT-P | velocity | gain over best |\n|---|---|---|---|---|")
        for name, ch in sets:
            size = np.zeros(3)
            raw = sum(v.nbytes for v in ch.values())
            for ax in "XYZ":
                p, v = ch[ax], ch["V" + ax]
                for x in (p, v):
                    size[0] += sz3(x, tol * np.ptp(x))[0]
                own = len(encode(p, tol)) + len(encode(v, tol))
                size[1] += own
                best = own
                for scale in (1.0, 0.25, 0.0625):
                    blob = encode_pair(p, v, tol, scale)
                    pd, vd = decode_pair(blob)
                    assert np.abs(pd - p).max() <= tol * np.ptp(p)
                    assert np.abs(vd - v).max() <= tol * np.ptp(v)
                    best = min(best, len(blob))
                size[2] += best
            gain = 1 - size[2] / min(size[0], size[1])
            print(f"| {name} | " + " | ".join(f"{raw / s:.1f}" for s in size) + f" | {gain:+.1%} |")
            tot += [*size, raw]
        print("| ALL | " + " | ".join(f"{tot[3] / s:.2f}" for s in tot[:3])
              + f" | {1 - tot[2] / min(tot[0], tot[1]):+.1%} |")


if __name__ == "__main__":
    main()

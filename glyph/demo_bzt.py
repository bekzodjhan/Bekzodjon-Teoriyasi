"""YGÖABT + BZT-30 birgalikda: son → belgi → bit → son.

    python3 demo_bzt.py
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hpc"))

import bzt_reference as ref  # noqa: E402
import ygoabt as y  # noqa: E402


def main() -> int:
    samples = [10_000_000_000, 10_123_456_789, 10_999_999_999]
    print(f"{'son':>15} {'halqa+nur':>10} {'offset':>10} {'1 belgi':>8} {'qaytdi':>7}")
    for n in samples:
        sp = y.spec(n)
        text = y.spec_text(sp)
        offset = ref.encode_number(n)
        single = ref.pack30([offset])
        back = ref.decode_offset(ref.unpack30(single, 1)[0])
        assert y.to_number(y.parse_text(text)) == n
        assert back == n
        shape = f"{len(sp.rings())}+{len(sp.rays())}"
        print(f"{n:>15} {shape:>10} {offset:>10} {len(single):>6} B "
              f"{'OK' if back == n else 'X':>7}")

    import random
    rnd = random.Random(5)
    batch = [ref.encode_number(10_000_000_000 + rnd.randrange(1_000_000_000))
             for _ in range(1000)]
    blob = ref.pack30(batch)
    print(f"\n1000 ta son: {len(blob)} bayt = {len(blob) / 1000:.2f} bayt/son "
          f"(matn: 11.00 bayt/son, {11 / (len(blob) / 1000):.2f}x)")
    print("belgi matni:", y.spec_text(y.spec(samples[1])))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

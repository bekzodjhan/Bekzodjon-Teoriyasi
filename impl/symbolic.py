"""Bekzodjon raqamlari: uzun sonni «A+1» ko'rinishida nomlash.

G'oya: sonlar tasodifiy emas — ular ko'pincha bir nechta «langar» (anchor)
atrofida to'planadi. Langarni bir marta saqlaymiz, har bir sonni esa
(langar, siljish) juftligi bilan yozamiz.

    A = 1 000 000 000 000 000
    A + 1        -> 1 000 000 000 000 001
    A + 500      -> 1 000 000 000 000 500

Bu — nomlash emas, **lug'at + siljish** kodlash. Nomlash hisoblashni
qulaylashtiradi: kichik siljishlar ustida amal bajariladi.
"""
from __future__ import annotations

import bisect
import math
import random
import time
from collections import Counter

import bcodec as bc


def zigzag(x: int) -> int:
    return (x << 1) ^ (x >> 63)


def unzigzag(z: int) -> int:
    return (z >> 1) ^ -(z & 1)


def anchor_name(i: int) -> str:
    """0 -> A, 1 -> B, … 25 -> Z, 26 -> A1, 27 -> B1 …"""
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    return letters[i % 26] + ("" if i < 26 else str(i // 26))


class AnchorTable:
    """Langarlar jadvali: sonlarni «A+siljish» ko'rinishida yozish uchun."""

    def __init__(self, anchors):
        self.anchors = sorted(set(anchors))
        if not self.anchors:
            self.anchors = [0]

    # ── o'rganish ───────────────────────────────────────────────────────
    @classmethod
    def learn(cls, values, k: int = 64, shift: int | None = None):
        """Eng ko'p uchraydigan yuqori qismlarni langar qilib olish."""
        if not values:
            return cls([0])
        if shift is None:
            # eng katta shift: shunda «klasterlar» soni k dan oshmaydi
            shift = 0
            for cand in range(0, 64):
                if len({v >> cand for v in values}) <= 4 * k:
                    shift = cand
                    break
            else:
                shift = 32
        counts = Counter(v >> shift for v in values)
        anchors = [p << shift for p, _ in counts.most_common(k)]
        return cls(anchors)

    # ── kodlash ─────────────────────────────────────────────────────────
    def nearest(self, n: int) -> tuple[int, int]:
        i = bisect.bisect_left(self.anchors, n)
        best = None
        for j in (i - 1, i, i + 1):
            if 0 <= j < len(self.anchors):
                d = n - self.anchors[j]
                if best is None or abs(d) < abs(best[1]):
                    best = (j, d)
        return best

    def encode(self, values) -> bytes:
        out = bytearray()
        out += bc.varint(len(self.anchors))
        for a in self.anchors:
            out += bc.varint(a)
        out += bc.varint(len(values))
        for n in values:
            idx, delta = self.nearest(n)
            out += bc.varint(idx)
            out += bc.varint(zigzag(delta))
        return bytes(out)

    def decode(self, blob: bytes) -> list[int]:
        count, pos = bc.read_varint(blob, 0)
        anchors = []
        for _ in range(count):
            a, pos = bc.read_varint(blob, pos)
            anchors.append(a)
        total, pos = bc.read_varint(blob, pos)
        out = []
        for _ in range(total):
            idx, pos = bc.read_varint(blob, pos)
            z, pos = bc.read_varint(blob, pos)
            out.append(anchors[idx] + unzigzag(z))
        return out

    # ── ko'rinish ───────────────────────────────────────────────────────
    def render(self, n: int) -> str:
        idx, delta = self.nearest(n)
        name = anchor_name(idx)
        if delta == 0:
            return name
        return f"{name}{'+' if delta > 0 else '-'}{abs(delta)}"

    def explain(self) -> str:
        return ", ".join(f"{anchor_name(i)} = {a:,}" for i, a in enumerate(self.anchors))


# ── o'lchov ─────────────────────────────────────────────────────────────
def bench(title, values, table):
    t0 = time.perf_counter()
    blob = table.encode(values)
    enc = time.perf_counter() - t0
    t0 = time.perf_counter()
    back = table.decode(blob)
    dec = time.perf_counter() - t0
    assert back == values, "round-trip buzildi"
    text = sum(len(str(v)) for v in values)
    packed = len(bc.encode_bits(values))
    n = len(values)
    print(f"\n{title}  ({n:,} yozuv)")
    print(f"  matn        : {text / n:6.2f} bayt/yozuv")
    print(f"  bit-pack    : {packed / n:6.2f} bayt/yozuv")
    print(f"  B-yozuv     : {len(blob) / n:6.2f} bayt/yozuv  "
          f"({text / len(blob):.2f}x matnga, {packed / len(blob):.2f}x bit-packka)")
    print(f"  tezlik      : {n / enc / 1000:.0f}k/s yozish, {n / dec / 1000:.0f}k/s o'qish")


rnd = random.Random(31)

# 1. Langar atrofida to'plangan 16 xonali sonlar
base = 1_000_000_000_000_000
clustered = [base + rnd.randrange(0, 1000) for _ in range(100_000)]
table = AnchorTable.learn(clustered, k=16)
print("Langarlar:", table.explain())
bench("1) 10^15 atrofida to'plangan sonlar", clustered, table)

# 2. Bir nechta langar (real tizim: davrlar, seriyalar)
multi = []
for anchor in (10**15, 10**15 + 10**12, 2 * 10**15):
    multi += [anchor + rnd.randrange(0, 5000) for _ in range(30_000)]
table2 = AnchorTable.learn(multi, k=16)
bench("2) Uch langar atrofida", multi, table2)

# 3. Tasodifiy 16 xonali — B-yozuv yutmaydi (halol holat)
uniform = [rnd.randrange(10**15, 10**16) for _ in range(50_000)]
table3 = AnchorTable.learn(uniform, k=16)
bench("3) Tasodifiy 16 xonali (yutmaydi)", uniform, table3)

# 4. Ko'rinish namunalari
print("\n4) KO'RINISH: 1000.0000.0000.0000 atrofida")
demo_table = AnchorTable([1_000_000_000_000_000, 1_000_000_000_000_500])
for n in (1_000_000_000_000_000, 1_000_000_000_000_001,
          1_000_000_000_000_500, 1_000_000_000_000_499):
    print(f"   {n:,}  ->  {demo_table.render(n)}")

# 5. Kichik siljishlarda hisoblash
print("\n5) HISOBLASH: katta sonlar yig'indisi vs siljishlar yig'indisi")
pairs = [table.nearest(v) for v in clustered]
deltas = [d for _, d in pairs]
counts = Counter(i for i, _ in pairs)
anchors = table.anchors

t0 = time.perf_counter()
for _ in range(200):
    big_sum = sum(clustered)
t1 = time.perf_counter()
for _ in range(200):
    small_sum = sum(deltas) + sum(anchors[i] * c for i, c in counts.items())
t2 = time.perf_counter()

print(f"   katta sonlar (16 xona) : {t1 - t0:.3f} s")
print(f"   siljishlar (kichik)    : {t2 - t1:.3f} s")
print(f"   tezlashish             : {(t1 - t0) / (t2 - t1):.2f}x")
print(f"   natija teng            : {small_sum == big_sum}")

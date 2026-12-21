"""Bekzodjon sanoq tizimi (BST): nomlangan sonlar.

Yangi ko'rinish: sonni «langar + ko'paytma + siljish» ifodasi sifatida yozish.

    A            = 1 000 000 000 000 000
    A+1          = 1 000 000 000 000 001
    B-3          = 1 000 000 000 000 497
    A·1000+7     = 1 000 000 000 000 000 007

Grammatika:
    ifoda  := had (('+' | '-') had)*
    had    := nom ('·' son)?  |  son
    nom    := A..Z, A1..Z1, …
"""
from __future__ import annotations

import bisect
import random
import re
import time
from collections import Counter

import bcodec as bc

_LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def name_of(i: int) -> str:
    return _LETTERS[i % 26] + ("" if i < 26 else str(i // 26))


def zigzag(x: int) -> int:
    return (x << 1) ^ (x >> 63)


def unzigzag(z: int) -> int:
    return (z >> 1) ^ -(z & 1)


class Notation:
    def __init__(self, anchors):
        self.anchors = sorted(set(anchors)) or [0]
        self.names = {name_of(i): a for i, a in enumerate(self.anchors)}

    # ── o'rganish ───────────────────────────────────────────────────────
    @classmethod
    def learn(cls, values, k: int = 16):
        if not values:
            return cls([0])
        shift = 0
        for cand in range(0, 64):
            if len({v >> cand for v in values}) <= 4 * k:
                shift = cand
                break
        counts = Counter(v >> shift for v in values)
        return cls([p << shift for p, _ in counts.most_common(k)])

    # ── o'qish ──────────────────────────────────────────────────────────
    def value(self, token: str) -> int:
        token = token.strip()
        if token in self.names:
            return self.names[token]
        if token.isdigit():
            return int(token)
        raise ValueError(f"noma'lum nom: {token!r}")

    def parse(self, expr: str) -> int:
        expr = expr.replace(" ", "").replace("·", "*")
        if not expr:
            raise ValueError("bo'sh ifoda")
        total = 0
        for sign, part in re.findall(r"([+-]?)([^+-]+)", expr):
            if "*" in part:
                left, right = part.split("*", 1)
                term = self.value(left) * int(right)
            else:
                term = self.value(part)
            total += -term if sign == "-" else term
        return total

    # ── yozish ──────────────────────────────────────────────────────────
    def candidates(self, n: int):
        yield str(n)
        for i, a in enumerate(self.anchors):
            name = name_of(i)
            d = n - a
            if d == 0:
                yield name
                continue
            yield f"{name}{'+' if d > 0 else '-'}{abs(d)}"
            for k in (2, 3, 4, 5, 10, 100, 1000, 10**6):
                if d % k == 0:
                    q = d // k
                    yield f"{name}*{k}{'+' if q > 0 else '-'}{abs(q)}" if q else f"{name}*{k}"

    def write(self, n: int) -> str:
        return min(self.candidates(n), key=len)

    def token(self, n: int) -> str:
        """Eng qisqa matnli ko'rinish (base62), ifoda emas."""
        return bc.to_symbol(n)

    def explain(self) -> str:
        return ", ".join(f"{name_of(i)} = {a:,}" for i, a in enumerate(self.anchors))

    # ── binar kod ───────────────────────────────────────────────────────
    def nearest(self, n: int) -> tuple[int, int]:
        i = bisect.bisect_left(self.anchors, n)
        best = (0, n - self.anchors[0])
        for j in (i - 1, i, i + 1):
            if 0 <= j < len(self.anchors):
                d = n - self.anchors[j]
                if abs(d) < abs(best[1]):
                    best = (j, d)
        return best

    def _record(self, n: int) -> bytes:
        best = b"\x00" + bc.varint(n)
        i, d = self.nearest(n)
        rec = bc.varint(1 + 2 * i) + bc.varint(zigzag(d))
        if len(rec) < len(best):
            best = rec
        for k in (2, 10, 100, 1000):
            if d and d % k == 0:
                rec = bc.varint(2 + 2 * i) + bc.varint(k) + bc.varint(zigzag(d // k))
                if len(rec) < len(best):
                    best = rec
        return best

    def encode(self, values) -> bytes:
        out = bytearray()
        out += bc.varint(len(self.anchors))
        for a in self.anchors:
            out += bc.varint(a)
        out += bc.varint(len(values))
        for n in values:
            out += self._record(n)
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
            tag, pos = bc.read_varint(blob, pos)
            if tag == 0:
                n, pos = bc.read_varint(blob, pos)
            elif tag & 1:
                idx = (tag - 1) // 2
                z, pos = bc.read_varint(blob, pos)
                n = anchors[idx] + unzigzag(z)
            else:
                idx = (tag - 2) // 2
                k, pos = bc.read_varint(blob, pos)
                q, pos = bc.read_varint(blob, pos)
                n = anchors[idx] + k * unzigzag(q)
            out.append(n)
        return out


def bench(title, values, notation):
    t0 = time.perf_counter()
    blob = notation.encode(values)
    enc = time.perf_counter() - t0
    t0 = time.perf_counter()
    back = notation.decode(blob)
    dec = time.perf_counter() - t0
    assert back == values, "round-trip buzildi"
    n = len(values)
    text = sum(len(str(v)) for v in values)
    packed = len(bc.encode_bits(values))
    print(f"\n{title}  ({n:,} yozuv)")
    print(f"  matn     : {text / n:6.2f} bayt/yozuv")
    print(f"  bit-pack : {packed / n:6.2f} bayt/yozuv")
    print(f"  BST      : {len(blob) / n:6.2f} bayt/yozuv  "
          f"({text / len(blob):.2f}x matnga, {packed / len(blob):.2f}x bit-packka)")
    print(f"  tezlik   : {n / enc / 1000:.0f}k/s yozish, {n / dec / 1000:.0f}k/s o'qish")


rnd = random.Random(41)

cluster = [10**15 + rnd.randrange(0, 1000) for _ in range(100_000)]
nt = Notation.learn(cluster, k=16)
print("Langarlar:", nt.explain())
bench("1) 10^15 atrofida (100k)", cluster, nt)

multi = []
for a in (10**15, 10**15 + 10**12, 2 * 10**15):
    multi += [a + rnd.randrange(0, 5000) for _ in range(30_000)]
nt2 = Notation.learn(multi, k=16)
bench("2) Uch langar (90k)", multi, nt2)

print("\n3) YANGI KO'RINISH (namunalar)")
demo = Notation([10**15, 10**15 + 500, 10**18])
for n in (10**15, 10**15 + 1, 10**15 + 500, 10**15 + 497,
          10**15 * 1000 + 7, 10**18 + 3):
    expr = demo.write(n)
    print(f"   {n:>22,}  ->  {expr:<14} (o'qish: {demo.parse(expr) == n}, "
          f"base62: {len(demo.token(n))} belgi)")

print("\n4) ENG QISQA KO'RINISH TANLOVI")
n = 10**15 + 1
for c in sorted(set(demo.candidates(n)), key=len)[:5]:
    print(f"   {c:<18} {len(c)} belgi")

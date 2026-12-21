"""M-model: o'rganiladigan ehtimollik modeli + arifmetik kodlash.

G'oya: kod uzunligi `−log₂ P(simvol)` bo'lsin. Model ma'lumotni ko'rgani
sari `P` ni aniqlashtiradi va kod entropiyaga yaqinlashadi.

Bu — "kompyuterni algoritmga o'rgatish" ning ishlaydigan ko'rinishi:
model o'rgatiladi, kod esa o'rgangan model bilan yoziladi.
"""
from __future__ import annotations

import math
import random
from collections import Counter

import bcodec as bc

TOP = 1 << 32
HALF = TOP >> 1
Q1 = HALF >> 1
Q3 = Q1 * 3


# ── bit oqimi ───────────────────────────────────────────────────────────
class BitWriter:
    def __init__(self):
        self.out = bytearray()
        self.acc = 0
        self.n = 0

    def bit(self, b):
        self.acc = (self.acc << 1) | b
        self.n += 1
        if self.n == 8:
            self.out.append(self.acc)
            self.acc = 0
            self.n = 0

    def bits(self, value, count):
        for i in range(count - 1, -1, -1):
            self.bit((value >> i) & 1)

    def finish(self):
        if self.n:
            self.out.append(self.acc << (8 - self.n))
        return bytes(self.out)


class BitReader:
    def __init__(self, blob):
        self.blob = blob
        self.pos = 0
        self.bit = 0

    def read(self):
        if self.pos >= len(self.blob):
            return 0
        b = (self.blob[self.pos] >> (7 - self.bit)) & 1
        self.bit += 1
        if self.bit == 8:
            self.bit = 0
            self.pos += 1
        return b

    def read_bits(self, count):
        v = 0
        for _ in range(count):
            v = (v << 1) | self.read()
        return v


# ── moslashuvchan model ─────────────────────────────────────────────────
class AdaptiveModel:
    """Order-0 moslashuvchan model: har bir simvol chastotasi o'sib boradi."""

    def __init__(self, size: int = 256, inc: int = 1, max_total: int = 1 << 15):
        self.size = size
        self.freq = [1] * size
        self.total = size
        self.inc = inc
        self.max_total = max_total

    def bounds(self, sym: int) -> tuple[int, int, int]:
        lo = sum(self.freq[:sym])
        return lo, lo + self.freq[sym], self.total

    def find(self, cum: int) -> int:
        acc = 0
        for sym, f in enumerate(self.freq):
            if acc + f > cum:
                return sym
            acc += f
        return self.size - 1

    def update(self, sym: int) -> None:
        self.freq[sym] += self.inc
        self.total += self.inc
        if self.total >= self.max_total:
            self.freq = [max(1, f >> 1) for f in self.freq]
            self.total = sum(self.freq)


# ── arifmetik koder ─────────────────────────────────────────────────────
def encode(symbols, model: AdaptiveModel) -> bytes:
    low, high, pending = 0, TOP - 1, 0
    w = BitWriter()
    for sym in symbols:
        cl, ch, total = model.bounds(sym)
        rng = high - low + 1
        high = low + (rng * ch) // total - 1
        low = low + (rng * cl) // total
        while True:
            if high < HALF:
                w.bit(0)
                w.bits((1 << pending) - 1, pending)
                pending = 0
            elif low >= HALF:
                w.bit(1)
                w.bits(0, pending)
                pending = 0
                low -= HALF
                high -= HALF
            elif low >= Q1 and high < Q3:
                pending += 1
                low -= Q1
                high -= Q1
            else:
                break
            low <<= 1
            high = (high << 1) | 1
        model.update(sym)
    pending += 1
    if low < Q1:
        w.bit(0)
        w.bits((1 << pending) - 1, pending)
    else:
        w.bit(1)
        w.bits(0, pending)
    return w.finish()


def decode(blob: bytes, model: AdaptiveModel, count: int) -> list[int]:
    r = BitReader(blob)
    low, high = 0, TOP - 1
    value = r.read_bits(32)
    out = []
    for _ in range(count):
        rng = high - low + 1
        cum = ((value - low + 1) * model.total - 1) // rng
        sym = model.find(cum)
        cl, ch, total = model.bounds(sym)
        high = low + (rng * ch) // total - 1
        low = low + (rng * cl) // total
        while True:
            if high < HALF:
                pass
            elif low >= HALF:
                low -= HALF
                high -= HALF
                value -= HALF
            elif low >= Q1 and high < Q3:
                low -= Q1
                high -= Q1
                value -= Q1
            else:
                break
            low <<= 1
            high = (high << 1) | 1
            value = (value << 1) | r.read()
        out.append(sym)
        model.update(sym)
    return out


# ── o'lchov ─────────────────────────────────────────────────────────────
def entropy(data) -> float:
    n = len(data)
    c = Counter(data)
    return -sum((v / n) * math.log2(v / n) for v in c.values()) * n / 8


def demo(title, symbols, size, raw_bytes_per_symbol):
    model = AdaptiveModel(size=size)
    blob = encode(symbols, model)
    back = decode(blob, AdaptiveModel(size=size), len(symbols))
    assert back == list(symbols), "round-trip buzildi"
    h = entropy(symbols)
    print(f"\n{title}  ({len(symbols):,} simvol)")
    print(f"  model hajmi      : {len(blob):,} bayt "
          f"({len(blob) / len(symbols):.3f} bayt/simvol, "
          f"{len(blob) * 8 / len(symbols):.2f} bit)")
    print(f"  entropiya        : {h:,.0f} bayt ({h * 8 / len(symbols):.2f} bit)")
    print(f"  xom (fixed)      : {len(symbols) * raw_bytes_per_symbol:,} bayt")
    print(f"  model tejash     : {len(symbols) * raw_bytes_per_symbol / len(blob):.2f}x")


rnd = random.Random(21)

# 1. kuchli og'ish: 90% nol
skewed = [0] * 45_000 + [rnd.randrange(1, 256) for _ in range(5_000)]
demo("1) Og'ishgan baytlar (90% nol)", skewed, 256, 1)

# 2. tekis tasodifiy baytlar — model yutmaydi
uniform = [rnd.randrange(256) for _ in range(20_000)]
demo("2) Tekis tasodifiy baytlar", uniform, 256, 1)

# 3. Zipf taqsimoti (real dunyo: shahar, tovar, ID)
zipf = [min(999, int(rnd.paretovariate(1.2)) - 1) for _ in range(20_000)]
demo("3) Zipf taqsimoti (1000 simvol)", zipf, 1000, 2)

# 4. 14 xonali sonlar: matn oqimi
numbers = [rnd.randrange(10**13) for _ in range(10_000)]
text = list("\n".join(map(str, numbers)).encode())
demo("4) 14 xonali sonlar (matn oqimi)", text, 256, 1)

# 5. Narxlar: matn oqimi
prices = [f"{rnd.randrange(8000, 10000) / 100:.2f}" for _ in range(10_000)]
price_text = list("\n".join(prices).encode())
demo("5) Narxlar 80.00..99.99 (matn oqimi)", price_text, 256, 1)

print("\n6) Xulosa: model qachon yutadi?")
print("   - taqsimot og'ishgan bo'lsa (Zipf, 90% nol) — model yutadi;")
print("   - taqsimot tekis bo'lsa — fixed bit-pack yutadi;")
print("   - shuning uchun kodek ikkalasini ham bilishi kerak.")

"""Mavjud algoritmlar vs Bekzodjon kodegi.

Har bir usul bir xil ma'lumotni yo'qotishsiz saqlaydi. O'lchanadi:
    - hajm (bayt/yozuv)
    - kodlash tezligi (mln son/s)
    - o'qish (dekodlash) tezligi (mln son/s)
"""
from __future__ import annotations

import gzip
import lzma
import random
import time

import bcodec as bc

N = 50_000
LIMIT = 10**13


# ── matnli ko'rinishlar ─────────────────────────────────────────────────
def text_bytes(v):
    return "\n".join(map(str, v)).encode()


def json_bytes(v):
    return ("[" + ",".join(map(str, v)) + "]").encode()


def gzip_text(v):
    return gzip.compress(text_bytes(v), 6)


def xz_text(v):
    return lzma.compress(text_bytes(v), preset=6)


# ── bit yozish/o'qish ───────────────────────────────────────────────────
def zigzag(x):
    return (x << 1) ^ (x >> 63)


def unzigzag(z):
    return (z >> 1) ^ -(z & 1)


def varint_stream(v):
    return b"".join(bc.varint(x) for x in v)


def decode_varint_stream(blob):
    out, pos = [], 0
    while pos < len(blob):
        x, pos = bc.read_varint(blob, pos)
        out.append(x)
    return out


class BitWriter:
    def __init__(self):
        self.out = bytearray()
        self.acc = 0
        self.n = 0

    def write(self, bits, width):
        if width <= 0:
            return
        self.acc = (self.acc << width) | bits
        self.n += width
        while self.n >= 8:
            self.n -= 8
            self.out.append((self.acc >> self.n) & 0xFF)
            self.acc &= (1 << self.n) - 1

    def finish(self):
        if self.n:
            self.out.append((self.acc << (8 - self.n)) & 0xFF)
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

    def read_bits(self, width):
        v = 0
        for _ in range(width):
            v = (v << 1) | self.read()
        return v


# ── Elias gamma / delta ─────────────────────────────────────────────────
def elias_gamma(v):
    w = BitWriter()
    for x in v:
        x += 1
        b = x.bit_length()
        w.write(0, b - 1)
        w.write(x, b)
    return w.finish()


def decode_elias_gamma(blob, count):
    r = BitReader(blob)
    out = []
    for _ in range(count):
        zeros = 0
        while r.read() == 0:
            zeros += 1
        out.append(((1 << zeros) | r.read_bits(zeros)) - 1)
    return out


def elias_delta(v):
    w = BitWriter()
    for x in v:
        x += 1
        b = x.bit_length()
        lb = b.bit_length()
        w.write(0, lb - 1)
        w.write(b, lb)
        w.write(x & ((1 << (b - 1)) - 1), b - 1)
    return w.finish()


def decode_elias_delta(blob, count):
    r = BitReader(blob)
    out = []
    for _ in range(count):
        zeros = 0
        while r.read() == 0:
            zeros += 1
        b = (1 << zeros) | r.read_bits(zeros)
        low = r.read_bits(b - 1)
        out.append(((1 << (b - 1)) | low) - 1)
    return out


# ── Golomb-Rice ─────────────────────────────────────────────────────────
def golomb_rice(v, k):
    w = BitWriter()
    for x in v:
        q, r = x >> k, x & ((1 << k) - 1)
        w.write(0, q)
        w.write(1, 1)
        w.write(r, k)
    return w.finish()


def decode_golomb_rice(blob, count, k):
    r = BitReader(blob)
    out = []
    for _ in range(count):
        q = 0
        while r.read() == 0:
            q += 1
        out.append((q << k) | r.read_bits(k))
    return out


# ── delta-of-delta (Gorilla) ────────────────────────────────────────────
def delta_of_delta(v):
    out = bytearray()
    prev = dprev = 0
    for i, x in enumerate(v):
        if i == 0:
            out += bc.varint(x)
            prev = x
            continue
        d = x - prev
        out += bc.varint(zigzag(d - dprev))
        prev, dprev = x, d
    return bytes(out)


def decode_dod(blob):
    out, prev, dprev, pos = [], 0, 0, 0
    while pos < len(blob):
        z, pos = bc.read_varint(blob, pos)
        if not out:
            out.append(z)
            prev = z
            continue
        d = dprev + unzigzag(z)
        prev += d
        out.append(prev)
        dprev = d
    return out


# ── o'lchov ─────────────────────────────────────────────────────────────
def measure(fn, decode, data, repeat=2):
    t0 = time.perf_counter()
    for _ in range(repeat):
        blob = fn(data)
    enc = (time.perf_counter() - t0) / repeat
    dec = None
    if decode:
        t0 = time.perf_counter()
        for _ in range(repeat):
            out = decode(blob)
        dec = (time.perf_counter() - t0) / repeat
        assert out == data, "round-trip buzildi"
    return len(blob), enc, dec


def report(title, data, cases):
    print(f"\n{title}  ({len(data):,} yozuv)")
    print(f"  {'usul':22} {'bayt/yozuv':>10} {'tejash':>7} {'yozish':>10} {'oqish':>10}")
    base = None
    n = len(data)
    for label, fn, dec in cases:
        size, enc, dec_t = measure(fn, dec, data)
        base = base or size
        d = f"{n / dec_t / 1000:9.1f}k/s" if dec_t else "         —"
        print(f"  {label:20} {size / n:10.2f} {base / size:6.2f}x {n / enc / 1000:9.1f}k/s {d}")


rnd = random.Random(5)

random14 = [rnd.randrange(LIMIT + 1) for _ in range(N)]
report("14 xonali tasodifiy son", random14, [
    ("text", text_bytes, None),
    ("json", json_bytes, None),
    ("gzip", gzip_text, None),
    ("xz", xz_text, None),
    ("varint", varint_stream, decode_varint_stream),
    ("Elias gamma", elias_gamma, lambda b: decode_elias_gamma(b, N)),
    ("Elias delta", elias_delta, lambda b: decode_elias_delta(b, N)),
    ("Golomb-Rice k=44", lambda v: golomb_rice(v, 44), lambda b: decode_golomb_rice(b, N, 44)),
    ("bit-pack 44 (B)", bc.encode_bits, bc.decode_bits),
])

seq = list(range(10**9, 10**9 + N))
report("Ketma-ket ID", seq, [
    ("text", text_bytes, None),
    ("json", json_bytes, None),
    ("gzip", gzip_text, None),
    ("varint", varint_stream, decode_varint_stream),
    ("delta+varint (S-son)", bc.encode_delta, bc.decode_delta),
    ("delta-of-delta", delta_of_delta, decode_dod),
])

ts = [1_700_000_000 + 60 * i for i in range(N)]
report("Vaqt belgilari (60 s interval)", ts, [
    ("text", text_bytes, None),
    ("json", json_bytes, None),
    ("gzip", gzip_text, None),
    ("varint", varint_stream, decode_varint_stream),
    ("delta+varint", bc.encode_delta, bc.decode_delta),
    ("delta-of-delta", delta_of_delta, decode_dod),
])

prices = [rnd.randrange(8000, 10000) for _ in range(N)]
price_text = lambda v: "\n".join(f"{x / 100:.2f}" for x in v).encode()
report("Narxlar (2 xona, 80.00..99.99)", prices, [
    ("text (float)", price_text, None),
    ("gzip", lambda v: gzip.compress(price_text(v), 6), None),
    ("varint (mikro)", varint_stream, decode_varint_stream),
    ("bit-pack 14 bit", bc.encode_bits, bc.decode_bits),
])

many = [rnd.randrange(1000) * 10_000_000 + 7 for _ in range(200_000)]
report("200k yozuv, 1000 xil qiymat", many, [
    ("text", text_bytes, None),
    ("gzip", gzip_text, None),
    ("xz", xz_text, None),
    ("dictionary (I-son)", bc.encode_dict, bc.decode_dict),
])

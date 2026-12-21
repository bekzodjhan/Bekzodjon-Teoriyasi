"""Bekzodjon kodegi — ko'p xonali sonlarni bitta "xona"ga jamlash.

Asosiy g'oya (Bekzodjon nazariyasi): k ta sonni aralash asosli (mixed radix)
yagona butun songa aylantirish:

    B = (((v0 * base + v1) * base + v2) * base + ... + v(k-1))

Bu yo'qotishsiz (lossless): B dan sonlarni aynan qaytarish mumkin, chunki
har bir qadamda `base` bo'yicha bo'lish qoldiqni beradi.

Atamalar:
    B-son   — birlashtirilgan son (k ta son -> bitta butun son)
    B-xona  — B-sonni saqlaydigan bitta 64-bitli katak (8 bayt)
    B-token — B-sonning eng qisqa matnli ko'rinishi (base62)
    S-son   — siljish (delta) soni
    I-son   — indeks soni (lug'at ichidagi o'rni)

Hammasi faqat nomanfiy butun sonlar bilan ishlaydi.
"""
from __future__ import annotations

import math
from collections import Counter
from typing import Iterable, Sequence

MAX_U64 = 2**64 - 1
B62 = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"


# ── yordamchi ───────────────────────────────────────────────────────────
def varint(n: int) -> bytes:
    """7 bitli LEB128 — kichik sonlar uchun 1 bayt."""
    if n < 0:
        raise ValueError("varint faqat nomanfiy sonlar uchun")
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        out.append(b | (0x80 if n else 0))
        if not n:
            return bytes(out)


def read_varint(buf: bytes, pos: int = 0) -> tuple[int, int]:
    value = shift = 0
    while True:
        b = buf[pos]
        value |= (b & 0x7F) << shift
        pos += 1
        if not b & 0x80:
            return value, pos
        shift += 7


def bits_needed(count: int, base: int) -> int:
    """count ta sonni base asosida saqlash uchun kerakli bit."""
    if count <= 0 or base <= 1:
        return 0
    return math.ceil(count * math.log2(base))


# ── B-son: asosiy amal ──────────────────────────────────────────────────
def pack(values: Sequence[int], base: int) -> int:
    """k ta son -> bitta B-son. Har bir son 0 <= v < base bo'lishi kerak."""
    if base < 1:
        raise ValueError("base >= 1 bo'lishi kerak")
    x = 0
    for v in values:
        if v < 0 or v >= base:
            raise ValueError(f"{v} soni 0..{base - 1} oralig'ida emas")
        x = x * base + v
    return x


def unpack(x: int, count: int, base: int) -> list[int]:
    """B-son -> k ta son (pack ning teskarisi)."""
    if count < 0:
        raise ValueError("count < 0")
    if base < 1:
        raise ValueError("base >= 1 bo'lishi kerak")
    out = [0] * count
    for i in range(count - 1, -1, -1):
        out[i] = x % base
        x //= base
    return out


def encode(values: Iterable[int], base: int | None = None) -> bytes:
    """B-sonni o'z-o'zini tushuntiruvchi baytlarga aylantirish."""
    vals = list(values)
    if base is None:
        base = max(vals) + 1 if vals else 1
    x = pack(vals, base)
    payload = x.to_bytes((x.bit_length() + 7) // 8 or 1, "little")
    return varint(len(vals)) + varint(base) + payload


def decode(blob: bytes) -> list[int]:
    count, pos = read_varint(blob, 0)
    base, pos = read_varint(blob, pos)
    x = int.from_bytes(blob[pos:], "little")
    return unpack(x, count, base)


# ── B-xona: bitta 64-bitli katak ────────────────────────────────────────
def to_cell(n: int) -> bytes:
    """0..2^64-1 oralig'idagi sonni bitta 8 baytli katakka joylash."""
    if n < 0 or n > MAX_U64:
        raise ValueError("B-xona 0..2^64-1 oralig'ini qabul qiladi")
    return n.to_bytes(8, "little")


def from_cell(cell: bytes) -> int:
    if len(cell) != 8:
        raise ValueError("katak aynan 8 bayt bo'lishi kerak")
    return int.from_bytes(cell, "little")


# ── B-token: eng qisqa matnli ko'rinish ─────────────────────────────────
def to_symbol(n: int, alphabet: str = B62) -> str:
    """Sonni base62 (yoki boshqa alifbo) bo'yicha eng qisqa satrga aylantirish."""
    if n < 0:
        raise ValueError("manfiy son")
    base = len(alphabet)
    if n == 0:
        return alphabet[0]
    out = []
    while n:
        n, r = divmod(n, base)
        out.append(alphabet[r])
    return "".join(reversed(out))


def from_symbol(s: str, alphabet: str = B62) -> int:
    base = len(alphabet)
    x = 0
    for ch in s:
        x = x * base + alphabet.index(ch)
    return x


# ── bit darajasidagi jamlash (nazariy chegaraga eng yaqin) ──────────────
def _pack_width(values: Iterable[int], width: int) -> bytes:
    out = bytearray()
    acc = nbits = 0
    for v in values:
        acc = (acc << width) | v
        nbits += width
        while nbits >= 8:
            nbits -= 8
            out.append((acc >> nbits) & 0xFF)
            acc &= (1 << nbits) - 1
    if nbits:
        out.append((acc << (8 - nbits)) & 0xFF)
    return bytes(out)


def encode_bits_fixed(values: Iterable[int], width: int) -> bytes:
    """Sarlavhasiz variant: `width` bit har bir son uchun (sxema tashqarida ma'lum).

    Bu ishlab chiqarish rejimi: baza va uzunlik saqlanmaydi, shuning uchun
    bitta son uchun ham ortiqcha bayt ketmaydi.
    """
    if width < 1:
        raise ValueError("width >= 1")
    vals = list(values)
    for v in vals:
        if v < 0 or v >= (1 << width):
            raise ValueError(f"{v} soni {width} bitga sig'maydi")
    return _pack_width(vals, width)


def decode_bits_fixed(blob: bytes, count: int, width: int) -> list[int]:
    out = []
    acc = nbits = 0
    for byte in blob:
        acc = (acc << 8) | byte
        nbits += 8
        while nbits >= width and len(out) < count:
            nbits -= width
            out.append((acc >> nbits) & ((1 << width) - 1))
            acc &= (1 << nbits) - 1
    return out


def encode_bits(values: Iterable[int], base: int | None = None) -> bytes:
    """Har bir sonni `ceil(log2(base))` bit bilan ketma-ket yozish.

    14 xonali son uchun 44 bit = 5.5 bayt (matnda 14 bayt) — bu yo'qotishsiz
    saqlashning nazariy chegarasi.
    """
    vals = list(values)
    if base is None:
        base = max(vals) + 1 if vals else 1
    width = max(1, (base - 1).bit_length())
    for v in vals:
        if v < 0 or v >= base:
            raise ValueError(f"{v} soni 0..{base - 1} oralig'ida emas")
    return varint(len(vals)) + varint(base) + _pack_width(vals, width)


def decode_bits(blob: bytes) -> list[int]:
    count, pos = read_varint(blob, 0)
    base, pos = read_varint(blob, pos)
    width = max(1, (base - 1).bit_length())
    data = blob[pos:]
    out = []
    acc = nbits = 0
    for byte in data:
        acc = (acc << 8) | byte
        nbits += 8
        while nbits >= width and len(out) < count:
            nbits -= width
            out.append((acc >> nbits) & ((1 << width) - 1))
            acc &= (1 << nbits) - 1
    return out


# ── S-son: siljish (delta) ──────────────────────────────────────────────
def encode_delta(values: Sequence[int]) -> bytes:
    """Ketma-ket sonlar uchun: har biri oldingisidan farqi bilan yoziladi."""
    out = bytearray()
    prev = 0
    for v in values:
        d = v - prev
        prev = v
        out += varint((d << 1) ^ (d >> 63))  # zigzag
    return bytes(out)


def decode_delta(blob: bytes) -> list[int]:
    out = []
    prev = 0
    pos = 0
    while pos < len(blob):
        z, pos = read_varint(blob, pos)
        d = (z >> 1) ^ -(z & 1)
        prev += d
        out.append(prev)
    return out


# ── I-son: lug'at (takrorlanuvchi to'plam) ──────────────────────────────
def encode_dict(values: Sequence[int]) -> bytes:
    """To'plam ma'lum bo'lsa: qiymatlar jadvali + indekslar."""
    uniq = sorted(set(values))
    index = {v: i for i, v in enumerate(uniq)}
    head = varint(len(uniq)) + b"".join(varint(v) for v in uniq)
    body = b"".join(varint(index[v]) for v in values)
    return head + body


def decode_dict(blob: bytes) -> list[int]:
    count, pos = read_varint(blob, 0)
    uniq = []
    for _ in range(count):
        v, pos = read_varint(blob, pos)
        uniq.append(v)
    out = []
    while pos < len(blob):
        i, pos = read_varint(blob, pos)
        out.append(uniq[i])
    return out


# ── oyna: bitta katak ichidagi oraliq ───────────────────────────────────
def window_bits(lo: int, hi: int) -> int:
    """[lo, hi] oraliqdagi istalgan sonni saqlash uchun kerakli bit."""
    if hi < lo:
        raise ValueError("hi < lo")
    return max(1, (hi - lo).bit_length())


def window_pack(n: int, lo: int, hi: int) -> int:
    """Oynadagi sonni siljish (offset) ga aylantirish."""
    if not lo <= n <= hi:
        raise ValueError(f"{n} soni [{lo}, {hi}] oralig'ida emas")
    return n - lo


def window_unpack(x: int, lo: int) -> int:
    return lo + x


def window_cell(n: int, lo: int, hi: int) -> bytes:
    """Bitta oyna: sonni 8 baytli katakka joylash."""
    return window_pack(n, lo, hi).to_bytes(8, "little")


def window_from_cell(cell: bytes, lo: int) -> int:
    if len(cell) != 8:
        raise ValueError("katak aynan 8 bayt bo'lishi kerak")
    return lo + int.from_bytes(cell, "little")


def windows_per_cell(lo: int, hi: int) -> int:
    """Bitta 64-bitli katak nechta shunday oynani manzillashi mumkin."""
    return MAX_U64 // (hi - lo + 1)


# ── o'lchov ─────────────────────────────────────────────────────────────
def entropy_bits(values: Sequence[int]) -> float:
    """Empirik entropiya (taqsimot o'rganilganda erishish mumkin bo'lgan chegara)."""
    n = len(values)
    if not n:
        return 0.0
    return -sum((c / n) * math.log2(c / n) for c in Counter(values).values()) * n


def floor_bits(count: int, distinct: int) -> float:
    """Nazariy chegara: count ta yozuv, har biri distinct xil qiymatdan."""
    if count <= 0 or distinct <= 1:
        return 0.0
    return count * math.log2(distinct)

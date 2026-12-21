"""YGʻOABT: muallif polosalari bilan cheksizliksiz o'lchov kodeki.

Muallif chizmasidagi polosalar saqlanadi (1..1000, 1001..1e5, 1e5..1e6,
1e6..1e9, 1e9+), lekin har bir polosaga o'z mantissa kengligi beriladi.
Shu tufayli kod bir qiymatli dekodlanadi.

Kod: (ishora, daraja, mantissa, birlik, flag)
     ishora    1 bit
     daraja    7 bit  (-64 … 63)
     mantissa  polosaga qarab 13..16 bit
     flag      1 bit  (to'yindi: chegaradan chiqdi, lekin inf/nan yo'q)
"""

import math
from fractions import Fraction

EXP_BITS = 7
EXP_MIN = -64
EXP_MAX = 63

# (nom, pastki daraja, yuqori daraja, mantissa bitlari)
BANDS = (
    ("mikro", EXP_MIN, 0, 16),
    ("kichik", 0, 3, 16),
    ("o'rta-kichik", 3, 5, 14),
    ("o'rta", 5, 6, 13),
    ("katta", 6, 9, 16),
    ("kosmik", 9, EXP_MAX + 1, 16),
)


def band_of(exponent):
    for index, (_n, lo, hi, _b) in enumerate(BANDS):
        if lo <= exponent < hi:
            return index
    return None


def bits_of(index):
    return BANDS[index][3]


def total_bits(index):
    return 1 + EXP_BITS + bits_of(index) + 1


def encode(value, unit=0):
    """Qiymat -> kod. Chegaradan chiqsa flag=±1, qiymat chegaraga tushadi."""
    if value == 0:
        return (0, 0, 0, unit, 0)
    sign = -1 if value < 0 else 1
    x = abs(Fraction(value))
    exponent = int(math.floor(math.log10(float(x))))
    flag = 0
    if exponent > EXP_MAX:
        x, exponent, flag = Fraction(10) ** EXP_MAX, EXP_MAX, 1
    elif exponent < EXP_MIN:
        x, exponent, flag = Fraction(10) ** EXP_MIN, EXP_MIN, -1
    f = float(x) / (10.0 ** exponent)
    f = min(max(f, 1.0), 9.9999999)
    index = band_of(exponent)
    bits = bits_of(index)
    mantissa = int(round(f * (2 ** bits) / 10.0))
    mantissa = min(max(mantissa, 1), 2 ** bits - 1)
    return (sign, exponent, mantissa, unit, flag)


def decode(code):
    sign, exponent, mantissa, unit, _flag = code
    if mantissa == 0:
        return Fraction(0), unit
    index = band_of(exponent)
    bits = bits_of(index)
    f = Fraction(mantissa * 10, 2 ** bits)
    return sign * f * (Fraction(10) ** exponent), unit


def relative_error(value):
    exact = abs(Fraction(value))
    decoded, _ = decode(encode(value))
    if exact == 0:
        return 0.0
    return float(abs(decoded - exact) / exact)


def band_table():
    rows = []
    for index, (name, lo, hi, bits) in enumerate(BANDS):
        rows.append(
            {
                "index": index,
                "name": name,
                "exponent_lo": lo,
                "exponent_hi": hi,
                "mantissa_bits": bits,
                "total_bits": total_bits(index),
                "max_relative_error": 5.0 / (2 ** bits),
            }
        )
    return rows


def coverage_decades():
    return EXP_MAX - EXP_MIN + 1

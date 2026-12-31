"""BZT-R: yadro-halqa kodi (nucleus-ring code).

Yadro — butun son (0, 1, 2, ...). Har yadro atrofida halqalar:
halqa j = [1 - 10^-(j+1), 1 - 10^-j) masofada yotgan sonlar.
Son yadro chegarasiga yaqinlashsa, aniqlik oshadi (halqa qo'shiladi).

Qiymatlar to'plami — chekli haqiqiy sonlar. `nan`, `+inf`, `-inf` kodda
ifodalanmaydi (kod fazosida NaR uchun joy ajratilmagan), shuning uchun
`encode` ularni **CodecError** bilan rad etadi — `ValueError`/`OverflowError`
sizib chiqmaydi (mathcheck M6).
"""

import math

BODY = 0
RING = 1

MAX_RING = 15


class CodecError(ValueError):
    """The value or the code is outside the BZT-R value set."""


def _ring_index(d):
    k = 0
    t = d
    while t < 0.1 and k < MAX_RING:
        t *= 10.0
        k += 1
    return k


def decompose(x):
    """x -> (yadro, rejim, halqa, mantissa). Chekli bo'lmagan x — CodecError."""
    if not isinstance(x, (int, float)) or (isinstance(x, float) and not math.isfinite(x)):
        raise CodecError(f"BZT-R encodes finite reals only; got {x!r}")
    n = math.floor(x)
    f = x - n
    if f >= 1.0:
        n += 1
        f = 0.0
    if f > 0.9:
        d = 1.0 - f
        if d > 0.0:
            k = _ring_index(d)
            y = d * (10.0 ** (k + 1))
            while y >= 10.0 and k > 0:
                k -= 1
                y = d * (10.0 ** (k + 1))
            while y < 1.0:
                k += 1
                y = d * (10.0 ** (k + 1))
            if 0 <= k <= MAX_RING and 1.0 <= y < 10.0:
                return n, RING, k, y
    return n, BODY, 0, f


def encode(x, p=6):
    """Kod: (n, mode, k, m). m — p xonali butun mantissa.

    nan/inf — CodecError: kod fazosida ular uchun kod yo'q (NaR kiritilmagan).
    """
    n, mode, k, y = decompose(x)
    scale = 10 ** p
    m = int(round(y * scale))
    if mode == BODY and m >= scale:
        n, mode, k, m = n + 1, BODY, 0, 0
    if mode == RING and m >= 10 * scale:
        k = max(0, k - 1)
        m = scale
    return (n, mode, k, m)


def decode(code, p=6):
    n, mode, k, m = code
    v = m / float(10 ** p)
    if mode == RING:
        return n + 1.0 - v / (10.0 ** (k + 1))
    return n + v


def bits(code, p=6, nucleus_bits=24):
    return nucleus_bits + 1 + 4 + int(math.ceil(p * math.log2(10)))


def max_abs_error(code, p=6):
    if code[1] == RING:
        return 0.5 * (10.0 ** -(p + code[2] + 1))
    return 0.5 * (10.0 ** -p)


def sort_key(code):
    n, mode, k, m = code
    if mode == RING:
        return (n, 1, k, -m)
    return (n, 0, 0, m)


def to_string(code, p=6):
    x = decode(code, p)
    text = ("%." + str(p + code[2] + 1) + "f") % x
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text

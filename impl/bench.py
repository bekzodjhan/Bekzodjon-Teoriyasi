"""Bekzodjon kodegi benchmarki.

Savol: "ko'p xonali raqamlarni bitta xonaga jamlash" qayerda 2.5x, qayerda
10x beradi va nazariy chegara qayerda?
"""
import random
import time

import bcodec as bc

N = 50_000
# 10**13 - 1 = 9 999 999 999 999: the largest 13-digit number. 10**13 itself is the
# first 14-digit one, which is why the band below is labelled 13 digits (44 bits).
LIMIT = 10**13
ALPHABET94 = "".join(chr(c) for c in range(33, 127))


def speed(fn, data, repeat=3):
    t0 = time.perf_counter()
    for _ in range(repeat):
        blob = fn(data)
    enc = (time.perf_counter() - t0) / repeat
    t0 = time.perf_counter()
    return blob, enc


def show(title, data, cases, note=""):
    print(f"\n{title}  ({len(data):,} yozuv)")
    if note:
        print(f"  {note}")
    print(f"  {'usul':24} {'bayt':>12} {'1 yozuv':>9} {'tejash':>8} {'kodlash':>9}")
    base = None
    for label, fn in cases:
        blob, dt = speed(fn, data)
        base = base or len(blob)
        print(f"  {label:22} {len(blob):12,} {len(blob) / len(data):9.2f}"
              f" {base / len(blob):7.2f}x {len(data) / dt / 1000:8.1f}k/s")


rnd = random.Random(11)

# 0. chegara: 13 xona va 14 xona yonma-yon. Matn ham, kodek ham bir xonaga o'sadi,
# shuning uchun nisbat o'zgarmaydi, lekin "14 xonali" yorlig'i faqat ikkinchi qatorga to'g'ri.
for hi in (13, 14):
    band = [rnd.randrange(10**hi) for _ in range(N)]
    text_b = sum(len(str(v)) + 1 for v in band) / N      # digits + separator, CSV
    codec_b = len(bc.encode_bits(band)) / N
    print(f"\n0) 0 .. 10^{hi}-1 (ko'pi bilan {hi} xona): matn {text_b:.2f} bayt -> "
          f"kodek {codec_b:.2f} bayt ({text_b / codec_b:.2f}x), chegara {hi * 0.4152:.2f} bayt")

# 1. 13 xonali tasodifiy sonlar — eng qiyin holat
uniform = [rnd.randrange(LIMIT) for _ in range(N)]
show(
    "1) 13 xonali tasodifiy son (0 .. 10^13-1)",
    uniform,
    [
        ("text (13 xona)", lambda v: "\n".join(map(str, v)).encode()),
        ("varint", lambda v: b"".join(bc.varint(x) for x in v)),
        ("bit-pack 44 bit", bc.encode_bits),
        ("B-xona 8 bayt", lambda v: b"".join(bc.to_cell(x) for x in v)),
        ("B-token base62", lambda v: " ".join(bc.to_symbol(x) for x in v).encode()),
        ("B-token base94", lambda v: " ".join(bc.to_symbol(x, ALPHABET94) for x in v).encode()),
    ],
    note=f"nazariy chegara: {N * 44 / 8 / N:.2f} bayt/yozuv (44 bit)",
)

# 2. ketma-ket ID
seq = list(range(1_000_000_000, 1_000_000_000 + N))
show(
    "2) Ketma-ket ID (buyurtma raqamlari)",
    seq,
    [
        ("text", lambda v: "\n".join(map(str, v)).encode()),
        ("bit-pack", bc.encode_bits),
        ("delta (S-son)", bc.encode_delta),
    ],
    note="siljish: har biri oldingisidan farqi bilan",
)

# 3. bir milliard oraliqdan tasodifiy ID
billion = [rnd.randrange(10**9) for _ in range(N)]
show(
    "3) 1 milliard oraliqdan tasodifiy ID",
    billion,
    [
        ("text", lambda v: "\n".join(map(str, v)).encode()),
        ("bit-pack 30 bit", bc.encode_bits),
    ],
    note="1e9 < 2^30 -> har biri 3.75 bayt",
)

# 4. ko'p yozuv, kam xil qiymat — "milliardlab raqam -> bitta indeks"
many = [rnd.randrange(1000) * 10_000_000 + 7 for _ in range(200_000)]
_many_index = {v: i for i, v in enumerate(sorted(set(many)))}
_many_idx = [_many_index[v] for v in many]
show(
    "4) 200 000 yozuv, faqat 1000 xil qiymat",
    many,
    [
        ("text", lambda v: "\n".join(map(str, v)).encode()),
        ("dictionary (I-son)", bc.encode_dict),
        ("bit-pack indeks", lambda v: bc.encode_bits(_many_idx)),
    ],
    note="lug'at: jadval + indeks; indeks 10 bit",
)

# 5. 10 son -> 1 B-son
group = [rnd.randrange(10**10) for _ in range(10)]
b_number = bc.pack(group, 10**10)
print("\n5) 10 son -> 1 B-son")
print(f"  sonlar: {group}")
print(f"  B-son : {b_number}")
print(f"  qaytarish: {bc.unpack(b_number, 10, 10**10) == group}")
print(f"  matnda: {sum(len(str(x)) + 1 for x in group)} bayt · "
      f"B-son baytda: {len(b_number.to_bytes((b_number.bit_length() + 7) // 8, 'little'))} bayt")

# 6. bitta 14 xonali son — uch ko'rinish (14 xona = 47 bit = 5.88 bayt)
n = 98_765_432_101_234
print("\n6) Bitta 14 xonali sonning ko'rinishlari")
print(f"  text    : {n}  ({len(str(n))} belgi)")
print(f"  B-xona  : {bc.to_cell(n).hex()}  (8 bayt)")
print(f"  base62  : {bc.to_symbol(n)}  ({len(bc.to_symbol(n))} belgi)")
print(f"  base94  : {bc.to_symbol(n, ALPHABET94)}  ({len(bc.to_symbol(n, ALPHABET94))} belgi)")
print(f"  qaytarish: {bc.from_symbol(bc.to_symbol(n, ALPHABET94), ALPHABET94) == n and bc.from_cell(bc.to_cell(n)) == n}")

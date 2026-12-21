"""Trillionlab raqamlar: hajm, vaqt va xarajat hisobi.

Raqamlar cheksiz — shuning uchun ikkita savol:
    1. ixtiyoriy uzunlikdagi sonlar uchun tejash qanday o'zgaradi?
    2. 10^12 (trillion) yozuvda bu qancha TB, soat va pul?
"""
import random
import sys

sys.set_int_max_str_digits(200_000)

import bcodec as bc

rnd = random.Random(9)

print("1) IXTIYORIY UZUNLIK (tasodifiy raqamlar)")
print(f"   {'xona':>6} {'matn bayt':>10} {'B-kodek':>9} {'tejash':>7} {'chegara':>8}")
for digits in (14, 20, 50, 100, 1000, 5000):
    values = [rnd.randrange(10 ** (digits - 1), 10**digits) for _ in range(500)]
    text_b = sum(len(str(v)) for v in values) / len(values)
    codec_b = len(bc.encode_bits(values)) / len(values)
    floor_b = digits * 0.4152  # log2(10)/8
    print(f"   {digits:>6} {text_b:10.2f} {codec_b:9.2f} {text_b / codec_b:6.2f}x {text_b / floor_b:7.2f}x")

print("\n2) TRILLION YOZUV (10^12)")
print(f"   {'usul':22} {'bayt/yozuv':>10} {'jami TB':>9} {'tejash':>7} {'disk $/oy':>10}")
records = 10**12
cases = [
    ("text (JSON)", 13.89),
    ("gzip", 6.72),
    ("varint", 6.56),
    ("Golomb-Rice", 5.62),
    ("bit-pack (B)", 5.50),
    ("S-son (ketma-ket)", 1.00),
]
base = cases[0][1]
for name, bpr in cases:
    tb = records * bpr / 1e12
    cost = tb * 1000 * 0.023  # $0.023 / GB / oy
    print(f"   {name:20} {bpr:10.2f} {tb:9.2f} {base / bpr:6.2f}x {cost:10,.0f}")

print("\n3) VAQT (10^12 yozuv, B-kodek 5.50 bayt/yozuv = 5.5 TB)")
sizes = {
    "text (13.89 bayt)": records * 13.89,
    "B-kodek (5.50 bayt)": records * 5.50,
    "S-son (1.00 bayt)": records * 1.00,
}
links = [("1 Gbps", 125e6), ("10 Gbps", 1.25e9), ("SSD 500 MB/s", 500e6), ("NVMe 3 GB/s", 3e9)]
print(f"   {'hajm':22} " + " ".join(f"{l[0]:>12}" for l in links))
for name, total in sizes.items():
    cells = " ".join(f"{total / speed / 3600:11.2f}h" for _, speed in links)
    print(f"   {name:22} {cells}")

print("\n4) BITTA DISKGA QANCHA YOZUV SIG'ADI (1 TB)")
for name, bpr in cases:
    print(f"   {name:20} {1e12 / bpr:,.0f} yozuv")

print("\n5) 100 XONALI SON — ko'rinishlar")
big = 10**99 + 123456789
width = big.bit_length()
print(f"   matn                 : {len(str(big))} belgi")
print(f"   kodek (sarlavhasiz)  : {len(bc.encode_bits_fixed([big], width))} bayt")
print(f"   kodek (sarlavha bilan): {len(bc.encode_bits([big]))} bayt")
print(f"   B-token (base62)     : {len(bc.to_symbol(big))} belgi")
print(f"   qaytarish: {bc.decode_bits_fixed(bc.encode_bits_fixed([big], width), 1, width) == [big]}")

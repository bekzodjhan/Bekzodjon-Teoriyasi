"""CryptoPrince ID larini B-kodek bilan qadoqlash.

Bot `newId('ORD', 8)` ishlatadi: 32 belgili alifbo, 8 belgi = 40 bit.
Ya'ni 12 belgili matn aslida 5 baytga sig'adi.
"""
from __future__ import annotations

import random
import time

ALPHABET = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"  # 32 belgi (Crockford)
INDEX = {ch: i for i, ch in enumerate(ALPHABET)}
BODY_BYTES = 5  # 40 bit


def pack_id(order_id: str) -> bytes:
    prefix, _, body = order_id.partition("_")
    if not body:
        body, prefix = prefix, ""
    v = 0
    for ch in body:
        v = v * 32 + INDEX[ch]
    return v.to_bytes(BODY_BYTES, "big")


def unpack_id(blob: bytes, prefix: str = "ORD") -> str:
    v = int.from_bytes(blob, "big")
    chars = []
    for _ in range(8):
        chars.append(ALPHABET[v & 31])
        v >>= 5
    body = "".join(reversed(chars))
    return f"{prefix}_{body}" if prefix else body


def random_id(rnd) -> str:
    return "ORD_" + "".join(ALPHABET[rnd.randrange(32)] for _ in range(8))


rnd = random.Random(51)
ids = [random_id(rnd) for _ in range(100_000)]

t0 = time.perf_counter()
blobs = [pack_id(x) for x in ids]
pack_t = time.perf_counter() - t0

t0 = time.perf_counter()
back = [unpack_id(b) for b in blobs]
unpack_t = time.perf_counter() - t0
assert back == ids, "round-trip buzildi"

text_bytes = sum(len(x) for x in ids)
bin_bytes = sum(len(b) for b in blobs)

print("CRYPTOPRINCE BUYURTMA ID")
print(f"  namuna            : {ids[0]}  ->  {blobs[0].hex()}  ->  {back[0]}")
print(f"  matn              : {text_bytes / len(ids):.2f} bayt/ID")
print(f"  B-kodek           : {bin_bytes / len(ids):.2f} bayt/ID")
print(f"  tejash            : {text_bytes / bin_bytes:.2f}x")
print(f"  tezlik            : {len(ids) / pack_t / 1000:.0f}k/s pack, "
      f"{len(ids) / unpack_t / 1000:.0f}k/s unpack")

print("\nMASSHTAB")
for n, label in ((10**6, "1 mln"), (10**9, "1 mlrd"), (10**12, "1 trillion")):
    t = n * 12
    b = n * 5
    print(f"  {label:10} matn {t / 1e9:8.1f} GB  ->  kodek {b / 1e9:6.1f} GB  "
          f"({t / b:.2f}x)")

print("\nKETMA-KET ID (counter bo'lsa)")
seq = list(range(1_000_000_000, 1_000_000_000 + 100_000))
text = sum(len(str(v)) for v in seq)
import bcodec as bc
blob = bc.encode_delta(seq)
print(f"  matn              : {text / len(seq):.2f} bayt/ID")
print(f"  S-son             : {len(blob) / len(seq):.2f} bayt/ID")
print(f"  tejash            : {text / len(blob):.2f}x")

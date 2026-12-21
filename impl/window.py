"""Bitta oyna: 100 000 000 000 .. 1 999 999 999 999 -> bitta katak.

Savol: 1.9 trillion xil sonni bitta katakka sig'dirish mumkinmi?
Javob: bitta katak **istalgan bittasini** saqlaydi — 8 baytda.
"""
import random

import bcodec as bc

LO = 100_000_000_000
HI = 1_999_999_999_999
SIZE = HI - LO + 1

bits = bc.window_bits(LO, HI)
text_bytes = len(str(HI))
cell_bytes = 8
packed_bytes = bits / 8

print("BITTA OYNA")
print(f"  oraliq            : {LO:,} .. {HI:,}")
print(f"  xil qiymatlar     : {SIZE:,}")
print(f"  kerakli bit       : {bits} bit  (log2 {SIZE:,} = {SIZE.bit_length() - 1}..{SIZE.bit_length()})")
print(f"  matnda            : {text_bytes} bayt")
print(f"  bitta katak       : {cell_bytes} bayt  -> {text_bytes / cell_bytes:.2f}x")
print(f"  bit-pack          : {packed_bytes:.3f} bayt -> {text_bytes / packed_bytes:.2f}x")
print(f"  katakda bo'sh bit : {64 - bits} bit")
print(f"  bitta katakdagi oynalar: {bc.windows_per_cell(LO, HI):,}")

print("\n1 TB DISKKA SIG'ADIGAN SONLAR")
for name, bpr in (("matn (13 bayt)", text_bytes), ("katak (8 bayt)", cell_bytes),
                  ("bit-pack (5.125)", packed_bytes)):
    print(f"  {name:20} {1e12 / bpr:>18,.0f} son")

print("\nMISOL: 1 999 999 999 999")
n = HI
cell = bc.window_cell(n, LO, HI)
print(f"  matn  : {n}  ({text_bytes} belgi)")
print(f"  katak : {cell.hex()}  ({cell_bytes} bayt)")
print(f"  qaytarish: {bc.window_from_cell(cell, LO) == n}")

print("\nROUND-TRIP (chegaralar + 1000 tasodifiy)")
rnd = random.Random(3)
values = [LO, LO + 1, 10**12, HI - 1, HI] + [rnd.randrange(LO, HI + 1) for _ in range(1000)]
ok = all(bc.window_from_cell(bc.window_cell(v, LO, HI), LO) == v for v in values)
print(f"  {len(values)} ta qiymat: {'OK' if ok else 'XATO'}")
assert ok

print("\nBOSHQA OYNALAR")
for lo, hi in ((0, 10**13), (0, 10**18), (0, 2**64 - 1), (10**11, 10**12)):
    b = bc.window_bits(lo, hi)
    print(f"  [{lo:,} .. {hi:,}] -> {b} bit = {b / 8:.2f} bayt")

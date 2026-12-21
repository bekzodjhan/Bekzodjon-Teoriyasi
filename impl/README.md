# impl — ishlaydigan kodek

Sof Python 3.10+ (Termux/Android da ham ishlaydi). Tashqi bog'liqlik yo'q.

```bash
python3 -m pytest -q     # 45 test
python3 bench.py         # asosiy o'lchov
python3 compare.py       # gzip/xz/Elias/Golomb/Gorilla bilan
python3 scale.py         # trillion hisobi
```

## API

```python
import bcodec as bc

# 1. B-son: k ta son -> bitta butun son
group = [6211034110, 1294528184, 709495094]
x = bc.pack(group, base=10**10)
assert bc.unpack(x, 3, 10**10) == group

# 2. Baytlar (o'z-o'zini tushuntiruvchi)
blob = bc.encode([5, 7, 9])
assert bc.decode(blob) == [5, 7, 9]

# 3. Bit darajasida (nazariy chegaraga eng yaqin)
blob = bc.encode_bits(values)          # 14 xonali: 44 bit = 5.5 bayt
assert bc.decode_bits(blob) == values

# 4. B-xona: bitta 64-bitli katak
cell = bc.to_cell(9_876_543_210_123)   # 8 bayt
assert bc.from_cell(cell) == 9_876_543_210_123

# 5. B-token: eng qisqa matn
tok = bc.to_symbol(9_876_543_210_123)  # base62: "2nsgin4F"
assert bc.from_symbol(tok) == 9_876_543_210_123

# 6. S-son: ketma-ket ID lar
blob = bc.encode_delta(range(10**9, 10**9 + 1000))
assert bc.decode_delta(blob) == list(range(10**9, 10**9 + 1000))

# 7. I-son: takrorlanuvchi to'plam
blob = bc.encode_dict([7, 7, 9, 7] * 100)
assert bc.decode_dict(blob) == [7, 7, 9, 7] * 100

# 8. O'lchov
bc.entropy_bits(values)   # empirik entropiya (bit)
bc.floor_bits(len(v), M)  # nazariy chegara (bit)
```

## Funksiyalar

| Funksiya | Kirish | Chiqish | Izoh |
|---|---|---|---|
| `pack` / `unpack` | sonlar ro'yxati | butun son | aralash asos, biektiv |
| `encode` / `decode` | sonlar | baytlar | sarlavha: count, base |
| `encode_bits` / `decode_bits` | sonlar | baytlar | 44 bit/yozuv (14 xona) |
| `encode_bits_fixed` / `decode_bits_fixed` | sonlar, width | baytlar | sarlavhasiz (sxema tashqarida) |
| `to_cell` / `from_cell` | son | 8 bayt | 0..2⁶⁴−1 |
| `to_symbol` / `from_symbol` | son | satr | base62 / base94 |
| `encode_delta` / `decode_delta` | sonlar | baytlar | siljish (zigzag varint) |
| `encode_dict` / `decode_dict` | sonlar | baytlar | lug'at + indeks |
| `entropy_bits` | sonlar | bit | empirik entropiya |
| `floor_bits` | count, M | bit | nazariy chegara |
| `varint` / `read_varint` | son | baytlar | LEB128 |

## Cheklovlar

- Faqat nomanfiy butun sonlar.
- `to_cell` faqat `0 .. 2⁶⁴−1` uchun.
- `encode_bits` da `base` (yoki maksimal qiymat) butun to'plam uchun umumiy.

## Fayllar

```
bcodec.py            kodek (yagona modul, ~280 qator)
bench.py             benchmark (5 stsenariy)
compare.py           mavjud algoritmlar bilan taqqoslash
scale.py             trillion hisob-kitobi
tests/conftest.py    import yo'li
tests/test_bcodec.py 45 test
```

# 10 · Bitta oyna: 1.9 trillion son → bitta katak

## Savol

`100 000 000 000` dan `1 999 999 999 999` gacha — bu **1.9 trillion** xil son.
Ularni bitta «xona» ga sig'dirish mumkinmi?

## Javob

**Ha — har bir sonni alohida bitta katakda.** Katak 8 bayt (64 bit), unda
23 bit bo'sh qoladi.

```
oraliq            : 100 000 000 000 .. 1 999 999 999 999
xil qiymatlar     : 1 900 000 000 000
kerakli bit       : 41 bit          (log₂ 1.9·10¹² = 40.8)
matnda            : 13 bayt
bitta katak       : 8 bayt   → 1.62x
bit-pack          : 5.125 bayt → 2.54x
katakda bo'sh bit : 23 bit
```

## Muhim aniqlik: «bitta oyna» nima

Bu yerda ikki xil narsa bor va ularni aralashtirmaslik kerak:

| Savol | Javob |
|---|---|
| Bitta katak **nechta sonni** saqlaydi? | **Bittasini** |
| Bitta katak **nechta sonni** ifodalay oladi? | **1.9 trilliondan istalgan bittasini** |

Ya'ni katak — bu «1.9 trillion sonni o'ziga jamlagan quti» emas, balki
**manzil maydoni**: u 1.9 trillion xil holatdan birini aniq ko'rsatadi.
Shu sababli 41 bit yetadi.

Va bu amaliy jihatdan aynan kerakli narsa: har bir yozuv 13 bayt matn
o'rniga **5.125 bayt** (yoki 8 bayt katak) oladi.

## Nega 41 bit

```
log₂(1 900 000 000 000) = 40.79 bit  →  41 bit
```

41 bit = 5.125 bayt. Matn 13 bayt. Tejash: `13 / 5.125 = 2.54x`.

## Bitta katak qancha oynani manzillaydi

64-bitli katakda 23 bit bo'sh qoladi:

```
2⁶⁴ / 1.9·10¹² = 9 708 812 ta oyna
```

Ya'ni bitta katak **9.7 million** xil shunday oynani (har biri 1.9 trillion
qiymatli) manzillashi mumkin. Bu — 64 bitning haqiqiy kuchi.

## 1 TB diskka qancha son sig'adi

| Ko'rinish | 1 TB dagi sonlar |
|---|---|
| matn (13 bayt) | 76 923 076 923 |
| katak (8 bayt) | 125 000 000 000 |
| **bit-pack (5.125 bayt)** | **195 121 951 220** |

## Misol

```
1 999 999 999 999
├── matn : "1999999999999"        13 belgi
└── katak: ff 37 d3 60 ba 01 00 00   8 bayt
```

Qaytarish: `True` (1005 ta chegaraviy va tasodifiy qiymatda tekshirilgan).

## Boshqa oynalar

| Oraliq | Bit | Bayt | Matnda |
|---|---|---|---|
| 0 .. 10¹³ | 44 | 5.50 | 14 → 2.54x |
| 0 .. 10¹⁸ | 60 | 7.50 | 19 → 2.53x |
| 0 .. 2⁶⁴−1 | 64 | 8.00 | 20 → 2.50x |
| 10¹¹ .. 10¹² | 40 | 5.00 | 13 → 2.60x |

Qoida: **oraliq toraygan sari kamroq bit kerak**. Agar tizimda faqat 1000
xil qiymat uchrasa — 10 bit (1.25 bayt) yetadi. Buni **M-model** o'zi
aniqlaydi (11-bo'lim).

## Kod

```python
import bcodec as bc

LO, HI = 100_000_000_000, 1_999_999_999_999
cell = bc.window_cell(1_999_999_999_999, LO, HI)   # 8 bayt
n = bc.window_from_cell(cell, LO)                   # 1_999_999_999_999
assert n == 1_999_999_999_999

bc.window_bits(LO, HI)          # 41
bc.windows_per_cell(LO, HI)     # 9 708 812
```

Ishga tushirish: `python3 impl/window.py`.

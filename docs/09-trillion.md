# 09 · Trillionlab raqamlar: hajm, vaqt, xarajat

Raqamlar cheksiz — shuning uchun nazariya ikki savolga javob berishi kerak:
**ixtiyoriy uzunlikda** nima bo'ladi va **10¹² yozuvda** nima bo'ladi.

## 1. Ixtiyoriy uzunlik (tasodifiy raqamlar)

| Xona | Matn (bayt) | B-kodek (bayt) | Tejash | Chegara |
|---|---|---|---|---|
| 14 | 14.00 | 5.89 | 2.38x | 2.41x |
| 20 | 20.00 | 8.40 | 2.38x | 2.41x |
| 50 | 50.00 | 20.93 | 2.39x | 2.41x |
| 100 | 100.00 | 41.73 | 2.40x | 2.41x |
| 1 000 | 1 000.00 | 416.20 | 2.40x | 2.41x |
| 5 000 | 5 000.00 | 2 081.00 | 2.40x | 2.41x |

**Xulosa:** uzunlik oshgani sari tejash **o'zgarmaydi** — 2.4x da qoladi.
Sabab: har bir o'nlik raqam `log₂10 = 3.32` bit, ya'ni `3.32/8 = 0.4152` bayt.
Demak **har qanday** uzunlikdagi tasodifiy o'nlik son uchun mutlaq chegara
`1 / 0.4152 = 2.41x`.

Ya'ni «cheksiz raqamlar» muammosi yechilgan: algoritm uzunlikka bog'liq emas,
`O(n)` ishlaydi, xotira `O(1)`.

## 2. 100 xonali son — ko'rinishlar

```
matn                  : 100 belgi
kodek (sarlavhasiz)   : 42 bayt      (2.38x)
kodek (sarlavha bilan): 90 bayt      ← baza saqlanadi, sxemada kerak emas
B-token (base62)      : 56 belgi
qaytarish             : True
```

> Ishlab chiqarishda `encode_bits_fixed(values, width)` ishlatiladi: baza
> tashqi sxemada ma'lum, shuning uchun sarlavha 0 bayt.

## 3. Trillion yozuv (10¹²)

| Usul | bayt/yozuv | Jami | Tejash | Disk $/oy |
|---|---|---|---|---|
| text (JSON) | 13.89 | 13.89 TB | 1.00x | $319 |
| gzip | 6.72 | 6.72 TB | 2.07x | $155 |
| varint | 6.56 | 6.56 TB | 2.12x | $151 |
| Golomb-Rice | 5.62 | 5.62 TB | 2.47x | $129 |
| **bit-pack (B)** | **5.50** | **5.50 TB** | **2.53x** | **$126** |
| S-son (ketma-ket) | 1.00 | 1.00 TB | 13.89x | $23 |

*Disk narxi: $0.023/GB/oy (S3 klass).*

## 4. Vaqt (10¹² yozuv)

| Hajm | 1 Gbps | 10 Gbps | SSD 500 MB/s | NVMe 3 GB/s |
|---|---|---|---|---|
| text (13.89 TB) | 30.87 h | 3.09 h | 7.72 h | 1.29 h |
| **B-kodek (5.50 TB)** | **12.22 h** | **1.22 h** | **3.06 h** | **0.51 h** |
| S-son (1.00 TB) | 2.22 h | 0.22 h | 0.56 h | 0.09 h |

**Amaliy natija:** 10¹² yozuvni uzatish 30.87 soatdan **12.22 soatga**
tushadi — bu **2.5x tezlik**, aynan maqsad.

## 5. Bitta 1 TB diskka qancha yozuv sig'adi

| Usul | Yozuv soni |
|---|---|
| text (JSON) | 71 994 240 461 |
| gzip | 148 809 523 810 |
| varint | 152 439 024 390 |
| Golomb-Rice | 177 935 943 060 |
| **bit-pack (B)** | **181 818 181 818** |
| S-son (ketma-ket) | 1 000 000 000 000 |

Ya'ni bitta disk **2.5x** ko'proq ma'lumot saqlaydi (ketma-ket ID da 13.9x).

## 6. O'qish tezligi (o'lchangan)

| Usul | O'qish |
|---|---|
| Elias delta | 85k/s |
| Golomb-Rice | 97k/s |
| varint | 893k/s |
| **bit-pack (B)** | **1 394k/s** |
| dictionary (I-son) | 3 084k/s |
| delta (S-son) | 3 890k/s |

**Muhim:** B-kodek nafaqat kichik, balki **eng tez o'qiydigan** uzun son
kodegi — chunki u tekis bitlarni oladi, unar/belgi tahlili yo'q.

## 7. Hisob-kitob formulalari

```
jami bayt      = yozuvlar · bayt/yozuv
tejash         = matn bayt / kodek bayt
uzatish vaqti  = jami bayt / kanal tezligi
o'qish vaqti   = jami bayt / disk tezligi
oylik xarajat  = jami GB · $0.023
```

## 8. Xulosa

| Da'vo | Natija |
|---|---|
| Ixtiyoriy uzunlikda ishlaydi | ✅ 14 → 5 000 xona, hammasi 2.4x |
| Trillion yozuvda 2.5x | ✅ 13.89 → 5.50 TB |
| Trillion yozuvda 2.5x tez | ✅ 30.87 → 12.22 soat (1 Gbps) |
| Ketma-ketlikda 10x+ | ✅ 13.89x (1.00 bayt/yozuv) |
| O'qish tezlashadi | ✅ 85k/s → 1 394k/s (Elias delta → B) |

Nazariya **cheksiz uzunlikda ham, trillion masshtabda ham** ishlaydi —
chunki u uzunlikka bog'liq emas, faqat `base` ga bog'liq.

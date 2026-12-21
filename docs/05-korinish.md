# 05 · Birlashgan ko'rinishlar

Bu bo'limda «birlashgan son» qanday **ko'rinishga** ega bo'lishi ko'rsatilgan —
haqiqiy hisoblangan qiymatlar bilan.

## 1. O'n son → bitta B-son

**Kirish (10 ta alohida yozuv, 108 bayt):**

```
┌────────────┬────────────┬───────────┬───────────┬────────────┐
│ 6211034110 │ 1294528184 │ 709495094 │ 921537126 │ 9955742900 │
├────────────┼────────────┼───────────┼───────────┼────────────┤
│ 6997702712 │ 6859541851 │ 5614870759│ 7986843249│ 3668008404 │
└────────────┴────────────┴───────────┴───────────┴────────────┘
```

**Chiqish (bitta B-son, 42 bayt):**

```
621103411012945281840709495094092153712699557429006997702712
6859541851561487075979868432493668008404
```

**Tekshirish:** `B⁻¹` o'sha 10 ta sonni aynan qaytaradi — `True`.

```
K = 108 / 42 = 2.57x
```

## 2. Bitta 14 xonali son — uch ko'rinish

```
9876543210123
├── text   : "9876543210123"        13 belgi   (13 bayt)
├── B-xona : 8b 82 d9 8f fb 08 00 00  8 bayt   (2⁶⁴ katak)
└── B-token: "/>gsvm@"               7 belgi   (base94)
```

## 3. Ketma-ket ID: 50 000 yozuv

```
text  : 1 000 000 000
        1 000 000 001
        1 000 000 002
        …                    → 550 KB

S-son : +1000000000, +1, +1, +1, …  →  50 KB   (11.0x)
```

## 4. 1 milliard oraliqdan ID

```
text   :  "483 920 117"   → 9.89 bayt
bit-pack:  ████████ 30 bit → 3.75 bayt   (2.64x)
           └─ 2³⁰ = 1 073 741 824 ≥ 10⁹
```

## 5. Takrorlanuvchi to'plam: 200 000 yozuv, 1000 xil qiymat

```
text      : ████████████████████████████████████████ 10.88 bayt/yozuv
dictionary: ███████                                   1.90 bayt  (5.73x)
indeks    : ████                                      1.25 bayt  (8.71x)
```

## 6. Butun oqim (pipeline)

```
   10 ta son
      │
      ▼
┌──────────────┐    B = Σ vᵢ·base^(k−1−i)     ┌──────────────┐
│   G-shakl    │ ──────────────────────────▶  │    B-son     │
│  (vektor)    │                              │ (butun son)  │
└──────────────┘                              └──────┬───────┘
                                                     │
                        ┌────────────────────────────┼────────────────────────────┐
                        ▼                            ▼                            ▼
                 ┌─────────────┐              ┌─────────────┐              ┌─────────────┐
                 │  B-xona     │              │  B-token    │              │  baytlar    │
                 │  8 bayt     │              │  base94     │              │  (bit-pack) │
                 └─────────────┘              └─────────────┘              └─────────────┘
                        │                            │                            │
                        └────────────────────────────┴────────────────────────────┘
                                                     │
                                                     ▼
                                            ┌─────────────────┐
                                            │  B⁻¹ (dekoder)  │
                                            │  aynan 10 ta son│
                                            └─────────────────┘
```

## 7. Solishtirish jadvali (o'lchangan)

| Ko'rinish | 1 yozuv | 50 000 yozuv | K |
|---|---|---|---|
| text (14 xona) | 13.89 bayt | 694 KB | 1.00x |
| varint | 6.56 bayt | 328 KB | 2.12x |
| **bit-pack 44 bit** | **5.50 bayt** | **275 KB** | **2.53x** |
| B-xona (8 bayt) | 8.00 bayt | 400 KB | 1.74x |
| B-token base62 | 8.64 belgi | 432 KB | 1.61x |
| B-token base94 | 7.93 belgi | 397 KB | 1.75x |

> Diqqat: bitta yozuv uchun eng yaxshisi — **bit-pack** (5.50 bayt). B-xona
> 8 bayt, chunki u 64-bitli katakka tekislanadi; lekin u **apparat uchun**
> qulay (CPU bir amalda o'qiydi), shuning uchun tezlik muhim bo'lsa B-xona
> tanlanadi.

# 08 · Mavjud algoritmlar va ularning nazariyadagi o'rni

Nazariyaning kuchi — u **yangi algoritm ixtiro qilmaydi**, balki mavjud
algoritmlarni bitta formulaga jamlaydi va har birining qayerda optimal
ekanini ko'rsatadi.

## Asosiy formula

```
B_base(v₀ … v_{k−1}) = Σᵢ vᵢ · base^(k−1−i)
```

`base` ni tanlash usulni belgilaydi. Quyidagi jadvalda **har bir mashhur
algoritm** shu formulaning xususiy holi ekani ko'rsatilgan.

## 1. Algoritmlar → nazariya

| Mavjud algoritm | Nazariyadagi nomi | `base` qanday tanlanadi |
|---|---|---|
| Varint / LEB128 | B-son, 7 bitli katak | `base = 2⁷` |
| Protobuf zigzag | S-son (ishora) | `base = 2⁶³`, manfiy → juft |
| Bit-packing (Parquet, FastPFOR) | B-son, qat'iy kenglik | `base = 2^w`, `w` sxemada |
| Elias gamma | B-son, unar uzunlik | `base = 2^b`, `b` unar |
| Elias delta | B-son, gamma uzunlik | `base = 2^b`, `b` gamma |
| Golomb-Rice | B-son, sozlangan asos | `base = 2^k`, qism unar |
| Gorilla delta-of-delta | S-son ning S-soni | `base = 2⁶⁴` |
| Dictionary / RLE | I-son | `base = |unique|` |
| Base62 / Base64 | B-token | `base = 62 / 64` |
| LZ4 / zstd | I-son (substring lug'ati) | `base = |lug'at|` |
| Arithmetic / range coding | M-model | `base = 1/P(v)` |
| ANS (rANS / tANS) | M-model (statik) | `base = 1/P(v)` |
| Minimal perfect hash (BBHash) | I-son | `base = |to'plam|` |
| HyperLogLog | *yo'qotishli* sketch | — (nazariyaga kirmaydi) |

**Xulosa:** barcha yo'qotishsiz usullar — `B_base` ning turli `base`
funksiyalari. Farq faqat «asosni qanday tanlash» va «uzunlikni qanday
yozish» da.

## 2. Nega ularni «qisqa» qilish mumkin

Har bir algoritm uchun uchta savol yetarli:

1. **Asos nima?** (qat'iy, o'zgaruvchan, ehtimolga bog'liq)
2. **Uzunlik qanday yoziladi?** (sarlavha, unar, gamma, tashqi sxema)
3. **Nima tejaydi?** (matn → bayt, siljish, lug'at, model)

Shu uch savol bilan 14 ta algoritm **bitta jadvalga** sig'adi. Bu nazariyaning
ilmiy qiymati: u algoritmlar to'plamini **bir parametrli oila** ga aylantiradi.

## 3. O'lchangan taqqoslash (50 000 yozuv)

### 14 xonali tasodifiy son

| Usul | bayt/yozuv | tejash | yozish | o'qish |
|---|---|---|---|---|
| text | 13.89 | 1.00x | 7 360k/s | — |
| json | 13.89 | 1.00x | 8 169k/s | — |
| gzip | 6.72 | 2.07x | 926k/s | — |
| xz | 6.25 | 2.22x | 249k/s | — |
| varint | 6.56 | 2.12x | 1 078k/s | 893k/s |
| Elias gamma | 10.44 | 1.33x | 452k/s | 57k/s |
| Elias delta | 6.53 | 2.13x | 596k/s | 85k/s |
| Golomb-Rice k=44 | 5.62 | 2.47x | 695k/s | 97k/s |
| **bit-pack 44 (B)** | **5.50** | **2.53x** | 1 112k/s | **1 394k/s** |

**Muhim:** B-kodek eng kichik **va** eng tez o'qiydigan usul. Golomb-Rice
hajmda yaqin (5.62), lekin o'qishda **14x sekin** (97k/s vs 1 394k/s) —
chunki u bitma-bit unar o'qiydi, B-kodek esa tekis 44 bitni oladi.

### Ketma-ket ID / vaqt belgilari

| Usul | bayt/yozuv | tejash |
|---|---|---|
| text | 11.00 | 1.00x |
| gzip | 2.18 | 5.05x |
| varint | 5.00 | 2.20x |
| **delta+varint (S-son)** | **1.00** | **11.00x** |
| delta-of-delta | 1.00 | 11.00x |

### Narxlar (2 xona)

| Usul | bayt/yozuv | tejash |
|---|---|---|
| text (float) | 6.00 | 1.00x |
| gzip | 2.00 | 3.01x |
| varint | 2.00 | 3.00x |
| **bit-pack 14 bit** | **1.75** | **3.43x** |

### Takrorlanuvchi to'plam (200k yozuv, 1000 xil)

| Usul | bayt/yozuv | tejash | o'qish |
|---|---|---|---|
| text | 10.88 | 1.00x | — |
| gzip | 2.01 | 5.42x | — |
| xz | **1.53** | **7.11x** | — |
| dictionary (I-son) | 1.90 | 5.74x | 3 084k/s |

**Halol izoh:** bu yerda `xz` hajmda yutadi (7.11x), lekin u butun blokni
ochmasdan bitta yozuvni o'qib bo'lmaydi va 10x sekin. `I-son` esa istalgan
yozuvni **O(1)** da beradi.

## 4. Qaysi holatda qaysi usul

| Holat | Eng yaxshi | Nega |
|---|---|---|
| Tasodifiy uzun sonlar | **B-kodek (bit-pack)** | chegaraga eng yaqin + tez |
| Ketma-ket ID / vaqt | **S-son (delta)** | 11x, O(1) o'qish |
| Takroriy to'plam | **I-son** yoki xz | hajm vs tezlik savdosi |
| Matnli protokol | B-token (base62) | o'qish uchun qulay |
| Ma'lum taqsimot | M-model (arifmetik) | entropiyaga yaqin |

## 5. Xulosa

1. Nazariya mavjud algoritmlarni **inkor qilmaydi** — ularni tushuntiradi.
2. Har biri `B_base` ning bir nuqtasi; bizning kodek shu oilaning
   **chegaraga eng yaqin va eng tez** nuqtasini tanlaydi.
3. «10x» — bu oiladagi eng yaxshi `base` ni tanlash natijasi, sehr emas.

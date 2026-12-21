# 18 · Tezlik va hajm qanday bog‘lanadi

Bu hujjat «hajm kamaysa — tezlik oshadi» degan fikrni **qayerda to‘g‘ri,
qayerda noto‘g‘ri** ekanini o‘lchov bilan ko‘rsatadi.

## 1. Model

```
T = max( baytlar / BW , amallar / IPS )
```

- `BW` — xotira yoki disk polosasi (GB/s);
- `IPS` — protsessor tezligi (amal/s);
- vaqt **ikkisining kattasiga** teng: qaysi biri sekinroq bo‘lsa, o‘sha hal qiladi.

Hajm kamaysa, birinchi had kamayadi. Lekin **faqat u yetakchi bo‘lsa**:

| Holat | Nima yetakchi | Hajm 2x kamaysa |
|---|---|---|
| Katta massiv, RAM | BW | vaqt ~2x kamayadi |
| Kichik massiv, L1/L2 | IPS (hisoblash) | vaqt **o‘zgarmaydi** |
| Disk/SSD/tarmoq | BW (I/O) | vaqt ~2x kamayadi |
| GPU | BW | vaqt ~2x kamayadi |

Shu sababli 1 yadroda BZT memcpy dan orqada (hisoblash), 4 yadroda esa
deyarli teng (polosaga yetdi) — `docs/17`, 3.1-bo‘lim.

## 2. Axborot chegarasi (nega 6.25% dan oshmaydi)

- 0 … 2³⁰−1 orasidagi **tasodifiy** sonning entropiyasi = **30 bit**.
  BZT-30 aynan shuni yozadi → 30/32 = **6.25%** kam. Boshqa hech qanday
  lossless usul bundan kam yozmaydi.
- 2³⁰ … 2³² orasidagi son uchun entropiya **32 bit** → BZT-30 **yo‘qotadi**
  (30 bitga sig‘maydi). `bzt30_fast` bunday qiymatda `exact=no` beradi —
  bu xato emas, format chegarasi.
- Demak: **tasodifiy sonlarda 10x mumkin emas.** 10x faqat **tuzilma**
  (struktura) bo‘lganda chiqadi.

## 3. Tuzilma qayerdan keladi — o‘lchov

VPS, N = 20 000 000, 4 thread, median (3 reps), `hpc/bzt_hpc.cpp`:

| Dataset | memcpy | BZT-30 | adaptiv | lug‘at | eng yaxshi | nisbat |
|---|---:|---:|---:|---:|---|---:|
| `uniform` (tasodifiy) | 4.00 | 3.75 | 3.82 | 4.00 | adaptiv | **1.05x** |
| `sequential` (0,1,2,…) | 4.00 | 3.75 | **0.07** | 4.00 | adaptiv (delta) | **56.9x** |
| `timestamps` (60 s qadam) | 4.00 | 3.75* | **0.07** | 4.00 | adaptiv (delta) | **56.9x** |
| `ids` (1,2,3,…) | 4.00 | 3.75 | **0.07** | 4.00 | adaptiv (delta) | **56.9x** |
| `categorical` (8 xil) | 4.00 | 3.75 | 0.45 | **0.38** | lug‘at | **10.7x** |
| `lowcard` (1000 xil) | 4.00 | 3.75 | 3.82 | **1.25** | lug‘at | **3.2x** |
| `clustered` (16 klaster) | 4.00 | 3.75 | 3.82 | **1.75** | lug‘at | **2.3x** |
| `sparse` (99% nol) | 4.00 | 3.75 | **3.48** | 4.00 | adaptiv | 1.1x |

\* `timestamps` qiymatlari 2³⁰ dan katta → BZT-30 **yo‘qotadi** (`exact=no`);
adaptiv kodek delta rejimini tanlab, to‘g‘ri saqlaydi.

**Xulosa:** 10x+ faqat **qat’iy tuzilmada** (qadam, ketma-ketlik, kam
kardinallik). Tasodifiy sonlarda — 1.05x.

## 4. Nega «tezlik» va «hajm» oldin bog‘lanmagan edi

1. **Implementatsiya:** eski `pack30` har baytni o‘qib-qayta yozardi (RMW) —
   bu BW ni 2x oshiradi. `bzt30_fast` (8 qiymat / 30 bayt, 64-bit so‘zlar)
   muammoni hal qildi: 2.9x tezroq.
2. **Format:** bitta qat’iy 30-bit kod tuzilmani ko‘rmaydi. Tuzilmani
   ko‘rish uchun **adaptiv kodek** kerak: har blokda eng kichik formatni tanlash
   (const / FOR / delta / 30-bit / raw) + global lug‘at.
3. **O‘lchov:** Mvals/s emas, **GB/s** va **bayt/qiymat** ni birga yozish kerak.

## 5. 10x ga erishish yo‘llari (memcpy dan)

| Yo‘l | Qachon ishlaydi | Chegara |
|---|---|---|
| **A. Tuzilma** (delta, lug‘at, FOR) | ID, timestamp, kategoriya, log | tuzilma bo‘lmasa — yo‘q |
| **B. I/O-bound** | disk 500 MB/s, tarmoq | faqat I/O da |
| **C. SIMD** (AVX2/AVX-512) | hisoblash chegarasida | 2–4x, 10x emas |
| **D. Quantization** (float → int8) | vektorlar, ML | aniqlikni yo‘qotadi |
| **E. «Yozmaslik»** (view, compute-on-read) | analitika | boshqa masala |

**10x tezlik + 10x kichik hajm bir vaqtda** faqat A+B birgalikda bo‘lganda:
masalan, 20 GB log faylini diskdan o‘qish — 0.38 B/qiymat bilan 10x kam bayt
→ 10x tez I/O. RAM da esa yo‘q.

## 6. Qaysi sohada ishlash kerak

| Soha | Nega mos | Tayyor vosita |
|---|---|---|
| **Ustunli (columnar) DB** | har ustun uchun kodek | Parquet, ORC, Arrow, Velox |
| **Time-series** | timestamp + delta + lug‘at | InfluxDB, Timescale, QuestDB |
| **Log/analytics** | kam kardinallik, RLE | ClickHouse, DuckDB |
| **Vektor qidiruv** | quantization | FAISS, Qdrant |
| **Ilmiy ma’lumot** | koordinatalar, to‘r | HDF5, Zarr, TileDB |
| **Mobil xotira** | kichik hajm muhim | SQLite, Room |

## 7. Nima kerak (ko‘nikma va vosita)

1. **C++ + SIMD** (AVX2 intrinsics) — bit-packing va delta.
2. **Ustunli formatlar** — Parquet/Arrow spetsifikatsiyasi.
3. **O‘lchov metodikasi** — median, warmup, GB/s, RSS (`hpc/` da bor).
4. **Real ma’lumot** — sintetik dataset yetarli emas; log/ID/timestamp kerak.
5. **Benchmark solishtirish** — ClickHouse/Parquet bilan bir xil faylda.

## 8. Takrorlash

```bash
cd hpc && make -s
for d in uniform sequential clustered lowcard sparse timestamps ids categorical; do
  ./build/bzt_hpc --n 20000000 --reps 3 --dataset $d --threads 4
done
```

Har qator: `payload_bytes / n` = bayt/qiymat; `exact=yes` = yo‘qotishsiz.

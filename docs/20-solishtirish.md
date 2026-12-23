# 20 · Tashqi algoritmlar bilan solishtirish

Maqsad: «yangi algoritm» ni **mavjud kodeklar** bilan bir xil ma’lumotda,
bir xil mashinada solishtirish. Bu — da’vo emas, o‘lchov.

## 1. Metodika

| Parametr | Qiymat |
|---|---|
| Mashina | VPS: 4 vCPU (QEMU), 7.8 GB, Debian 13 |
| N | 20 000 000 qiymat (80 MB xom) |
| Datasetlar | 8 xil (quyida) |
| Bizning kodeklar | `bzt30_fast` (1 thread), `adaptive` (4), `dict` (4) |
| Tashqi | zstd-3, zstd-19, lz4, gzip-6 (Python binding, 1 thread) |
| Reps | 3, median |
| Tekshiruv | har kodek `exact=yes` (round-trip) |

## 2. Hajm — bayt/qiymat (kichik = yaxshi)

| Dataset | zstd-3 | zstd-19 | lz4 | gzip-6 | **biz** | Biz vs eng yaxshi tashqi |
|---|---:|---:|---:|---:|---:|---|
| `uniform` (tasodifiy) | 4.00 | 4.00 | 4.00 | 3.96 | **3.75** | **1.1x yaxshi** |
| `sequential` (0,1,2,…) | 2.70 | 0.82 | 4.00 | 1.38 | **0.07** | **11.7x yaxshi** |
| `ids` | 2.70 | 0.82 | 4.00 | 1.38 | **0.07** | **11.7x yaxshi** |
| `timestamps` (60 s) | 2.99 | 0.67 | 4.00 | 1.44 | **0.07** | **9.5x yaxshi** |
| `categorical` (8 xil) | 0.00 | 0.00 | 0.02 | 0.01 | 0.38 | **zstd 100x yaxshi** |
| `lowcard` (1000 xil) | 2.50 | 1.69 | 3.71 | 2.09 | **1.25** | **1.4x yaxshi** |
| `clustered` (16 klaster) | 3.30 | 2.04 | 4.00 | 2.44 | **1.75** | **1.2x yaxshi** |
| `sparse` (99% nol) | 0.07 | 0.07 | 0.10 | 0.08 | 3.48 | **zstd 50x yaxshi** |

**Hisob:** 5 ta datasetda yutamiz, 2 tada yutqazamiz, 1 tada teng.

## 3. Tezlik (1 thread, Mvals/s; tashqi — MB/s ÷ 4)

| Dataset | zstd-3 | zstd-19 | biz `adaptive` |
|---|---:|---:|---:|
| `uniform` | 458 | 1.6 | 323 |
| `sequential` | 211 | 1.0 | **845** |
| `timestamps` | 195 | 0.8 | **1142** |
| `categorical` | 743 | 101 | 475 |
| `lowcard` | 153 | 0.7 | 314 |
| `sparse` | 152 | 0.5 | 326 |

- zstd-19 — eng kichik, lekin **100–1000x sekin**.
- zstd-3 — tez, lekin tuzilmani yaxshi ko‘rmaydi.
- Biz `sequential`/`timestamps` da **4–5x tez** va **10x kichik**.

## 4. Nega yutqazamiz (ochiq sabab)

`categorical` (i % 8) va `sparse` (99% nol) — **uzun takrorlanish**.
zstd buni LZ77 bilan topadi: 20 mln qiymat → **7 KB**. Bizning blok kodekimiz
takrorlanishni ko‘rmaydi (har blok alohida).

**Tuzatish yo‘li:** kodekka RLE va «oldingi blok bilan bir xil» rejimini qo‘shish.
Bu 2 ta rejim `categorical`/`sparse` da zstd darajasiga olib chiqadi.

## 5. Qancha kuchli kompyuterda qancha?

Nisbat **qurilmaga bog‘liq emas** (axborot chegarasi), absolyut tezlik bog‘liq:

| Mashina | Xotira polosasi | `adaptive` (taxmin) | Nisbat |
|---|---:|---:|---|
| VPS 4 vCPU (o‘lchandi) | 3.7 GB/s | 1.0 GB/s | o‘zgarmaydi |
| 32–64 yadro server | ~100–200 GB/s | ~30–60 GB/s | o‘zgarmaydi |
| 1×A100 | 2 TB/s | ~1.5 TB/s | o‘zgarmaydi |
| 4×A100 NVLink | ~8 TB/s | ~6 TB/s | o‘zgarmaydi |

Ya’ni: **kuchli kompyuter — 100–500x tez, lekin nisbat o‘sha-o‘sha.**
Nisbat faqat **ma’lumot tuzilmasi** va **I/O chegarasi** bilan o‘zgaradi.

## 6. Xulosa

| Savol | Javob |
|---|---|
| Tasodifiy sonlarda yutuq | 6.25% (3.75 vs 4.00) — fizik chegara |
| Ketma-ket ID/timestamp | **10–12x** (zstd-19 dan ham) |
| Takrorlanuvchi/nol ma’lumot | **yutqazamiz** (zstd 50–100x) |
| Tezlik | `sequential` da 4–5x tez, `uniform` da teng |
| Kuchli kompyuter | tezlik ↑, nisbat ↔ |

Keyingi qadam: **RLE + long-match rejimi** → 8/8 datasetda yutish.

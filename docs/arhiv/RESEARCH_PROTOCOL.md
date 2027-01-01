# BZT ilmiy sinov protokoli

## 1. Tadqiqot savollari

- RQ1: BZT-30 payload hajmi va umumiy fayl hajmi bo‘yicha qaysi baseline bilan solishtiriladi?
- RQ2: Encode/decode throughput qanaqa?
- RQ3: Parallel thread soni va CPU arxitekturasi natijaga qanday ta’sir qiladi?
- RQ4: Random access va sequential scan uchun xarajatlar qanday?
- RQ5: Ma’lumot taqsimoti natijani o‘zgartiradimi?
- RQ6: Geometrik qism amaliy hisoblash foydasi beradimi yoki faqat vizualizatsiyami?

## 2. Baseline’lar

Minimal:
1. UINT32 array (4 byte/value).
2. Tekshirilgan, standart 30-bit integer packing (mustaqil implementation yoki kutubxona).
3. BZT-30 implementatsiyasi.

Ixtiyoriy:
4. Zstandard yoki LZ4 bilan byte-stream compression.
5. SIMD-optimized integer packing.
6. 64-bit integer baseline, agar real workload shunday saqlasa.

Lossy testlar uchun:
- uniform scalar quantization;
- workloadga mos standart quantizer.

## 3. Dataset sinflari

Har biri uchun seed va generator parametrlari saqlansin:
- uniform random offsets `[0, 1e9)`;
- monoton o‘suvchi ketma-ketlik;
- kichik kardinalitetli/repeated qiymatlar;
- klasterlangan qiymatlar;
- sparse/chegaraga yaqin qiymatlar;
- real, litsenziyasi mos dataset (keyingi bosqich).

Barcha usullar bir xil input olishi shart.

## 4. O‘lchovlar

- encoded payload bytes;
- to‘liq saqlash hajmi (header, metadata, padding, index bilan);
- encode values/s va MB/s;
- decode values/s va MB/s;
- end-to-end vaqt;
- peak resident memory;
- CPU utilization va thread count;
- correctness / round-trip;
- random-access latency (agar maqsad bo‘lsa).

Natijalarni faqat bitta metrikaga qisqartirmang. Kichikroq fayl sekinroq dekodlanishi mumkin.

## 5. Protokol

1. OS, CPU model, RAM, compiler versiyasi, compiler flags, OpenMP runtime va thread affinity qayd etilsin.
2. Har dataset uchun har bir usul bir xil qiymatlar bilan ishlasin.
3. 1–3 warmup run.
4. Kamida 5 o‘lchangan takror; imkon bo‘lsa 10+.
5. Median, minimum, maximum va interquartile range yoki standard deviation e’lon qilinsin.
6. To‘g‘rilik tekshiruvi har run’da bajarilsin yoki alohida to‘liq test bilan tasdiqlansin.
7. Bir xil CPU frequency/power policy imkon qadar saqlansin.
8. Natijalar CSV/JSON ko‘rinishida, raw log bilan birga arxivlansin.
9. Natijalar apparatga bog‘liq ekani aniq yozilsin.

## 6. Qabul mezonlari

BZT faqat quyidagi holatlarda muvaffaqiyatli deb hisoblanadi:
- lossless rejimda barcha qiymatlar aynan tiklanadi;
- xotira hajmi to‘liq overhead bilan o‘lchanadi;
- baseline’lar to‘g‘ri va kuchli tanlangan;
- takrorlanuvchi tajribalar natijasi barqaror;
- har qanday tezlik yoki hajm yutug‘i statistik va amaliy jihatdan mazmunli;
- kod va protokol mustaqil qayta bajarilishi mumkin.

## 7. Natija jadvali shabloni

| Dataset | N | Method | Bytes total | Encode Mval/s | Decode Mval/s | Peak RAM | Exact |
|---|---:|---|---:|---:|---:|---:|---|
| random | ... | UINT32 | ... | ... | ... | ... | yes |
| random | ... | BZT-30 | ... | ... | ... | ... | yes |

## 8. Halollik talabi

HPC job muvaffaqiyatli bajarilmaguncha “superkompyuterda sinovdan o‘tdi” deb yozmang. Lokal testni “local benchmark”, HPC testni “HPC benchmark” deb alohida belgilang. Benchmark natijalarini oldindan taxmin qilib to‘ldirmang.

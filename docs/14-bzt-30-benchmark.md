# 14 · BZT-30 benchmark: natijalar va tahlil

`impl/bzt_benchmark.py` — bir soatlik stress-test. Diapazon:
`10 000 000 000 .. 10 999 999 999` (1 mlrd qiymat), 30-bit offset kodlash.

## 1. Nima o'lchanadi

| Tomon | Usul |
|---|---|
| A (baza) | `uint32` — 4 bayt, `struct.pack(">I")` |
| B (BZT-30) | 30-bit bit-pack — 3.75 bayt |
| Tekshiruv | har bir partiya **aynan** qaytishi shart |

## 2. Bir daqiqalik yugurish (60 s)

```
UINT32   : 34 340 000 qiymat, 137 360 000 bayt (4.00 bayt/qiymat)
           yozish 19.99M/s, o'qish 22.35M/s
BZT-30   : 34 340 000 qiymat, 128 775 000 bayt (3.75 bayt/qiymat)
           yozish  1.57M/s, o'qish  1.48M/s
HAJM     : uint32 ga nisbatan 6.25% kam
ROUND-TRIP: barcha partiyalar OK
```

**Muhim:** hajm 6.25% kamaydi, lekin tezlik **12–15x sekin**. Sabab —
Python sikli har bir sonni alohida qayta ishlaydi, `struct` esa C ichida.

## 2b. To'liq bir soatlik yugurish (3600 s)

```
Elapsed seconds: 3600.03
Batches: 101 097

UINT32
  total values:        2 021 940 000
  total encoded bytes: 8 087 760 000   (4.00 bayt/qiymat)
  encode: 19.22M/s   decode: 21.24M/s

BZT-30
  total values:        2 021 940 000
  total encoded bytes: 7 582 275 000   (3.75 bayt/qiymat)
  encode:  1.53M/s   decode:  1.48M/s

SIZE REDUCTION vs UINT32: 6.25 %
All batches passed exact round-trip validation.
```

Bir soatda **2.02 mlrd** qiymat qayta ishlandi, barchasi aynan tiklandi.
Tezlik: yozish **12.6x sekin**, o'qish **14.4x sekin** (Python sikli).

## 3. C yadro bilan taqqoslash (1 000 000 son)

`impl/bpack.c` — xuddi shu 30-bit format, `ctypes` orqali:

| Usul | Yozish | O'qish |
|---|---|---|
| `uint32` (struct, C ichida) | 48.44M/s | 28.42M/s |
| BZT-30 (Python) | 1.58M/s | 1.83M/s |
| **BZT-30 (C yadro)** | **95.20M/s** | **84.55M/s** |

Natijalar:
- C yadro `uint32` dan **2.0x tez yozadi**, **3.0x tez o'qiydi**;
- hajm esa **6.25% kam**;
- C va Python **bayt-baytga bir xil** natija beradi (`True`);
- 1 mln sonning round-trip'i aynan (`True`).

**Xulosa:** algoritm aybdor emas — **Python implementatsiyasi** aybdor.
BZT-30 ni Python'da ishlatish 15x sekinlashtiradi; C/SIMD da esa bazadan
tezroq bo'ladi.

## 4. Hajm: kimga nisbatan

| Baza | 1 qiymat | BZT-30 | Tejash |
|---|---|---|---|
| `uint32` | 4.00 bayt | 3.75 | **6.25%** |
| `int64` | 8.00 bayt | 3.75 | **2.13x** |
| o'nlik matn (11 xona) | 11.00 bayt | 3.75 | **2.93x** |
| JSON (11 xona + vergul) | 12.00 bayt | 3.75 | **3.20x** |

Ya'ni «6.25%» — faqat `uint32` ga nisbatan. Matn/JSON bazasiga nisbatan
esa **~3x**.

## 5. BZT 1.0 slaydlaridagi da'volar — tekshiruv

| Da'vo | Holat |
|---|---|
| 1 mlrd qiymat 30 bitga sig'adi | ✅ to'g'ri (`2²⁹ < 10⁹ ≤ 2³⁰`) |
| Offset kodlash qaytariluvchan | ✅ 58 test + benchmark |
| 5×6 glyph 30 bitni ko'rsatadi | ✅ vizual ko'rinish |
| Uniform quantizer xatosi `Δ/2` | ✅ to'g'ri |
| 10x tezlik | ⚠️ C bilan 2–3x (uint32 ga nisbatan); Python'da 15x **sekin** |
| 1000x xotira | ❌ imkonsiz (Shennon) |
| Har qanday sonni 1 belgi | ❌ faqat langar/siljish bilan, 2.5–7.5x |

Slaydlarning o'zi «ilmiy halollik» bo'limida 10x/1000x ni **isbotlanmagan**
deb belgilagan — bu to'g'ri pozitsiya.

## 6. Tavsiyalar

1. **C yadro ishlatilsin.** Python prototipi faqat test uchun; ishlab
   chiqarishda `bpack.c` (yoki Rust) kerak.
2. **30 bit — 4 baytli konteynerda.** `uint32` bilan solishtirganda 6.25%;
   lekin massiv darajasida bit-pack to'liq 3.75 bayt beradi (6.25%).
3. **Matn/JSON bilan solishtirish** asosiy foyda: 3x.
4. **`int64` bazasiga qarshi** 2.13x — ID, timestamp, counter uchun.
5. **10x/1000x da'volarini olib tashlash** yoki «C + struktura» sharti bilan
   aniq yozish.

## 7. Takrorlash

```bash
# to'liq bir soat
python3 impl/bzt_benchmark.py

# tez tekshiruv
python3 impl/bzt_benchmark.py --seconds 60

# C yadro bilan
python3 -c "import sys; sys.path.insert(0,'impl'); import fastbits; print(fastbits.available())"
```

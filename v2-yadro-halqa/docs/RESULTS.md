# Oʻlchov natijalari (BZT-R)

Barcha raqam `python3 -m bzt3.bench` bilan olinadi. Qayta tekshirish uchun shu buyruqni ishlating.

## 1. Chegara yaqinidagi aniqlik

Har halqada son 1 ga yaqinlashadi; xato turgʻun nuqta (27 bit) bilan solishtiriladi.

| Halqa | Son | Turgʻun nuqta xatosi | BZT-R xatosi | Yutuq |
|---|---|---|---|---|
| 0 | 0.685840734641 | 2.65e-07 | 2.65e-07 | 1× |
| 1 | 0.968584073464 | 7.35e-08 | 3.46e-09 | **21×** |
| 2 | 0.996858407346 | 4.07e-07 | 3.46e-10 | **1 176×** |
| 3 | 0.999685840735 | 1.59e-07 | 3.46e-11 | **4 598×** |
| 4 | 0.999968584073 | 4.16e-07 | 3.46e-12 | **120 067×** |
| 5 | 0.999996858407 | 1.42e-07 | 3.46e-13 | **408 767×** |
| 6 | 0.999999685841 | 3.14e-07 | 3.46e-14 | **9 069 536×** |
| 8 | 0.999999996858 | 3.14e-09 | 3.33e-16 | **9 432 317×** |

## 2. Bit/son

| Halqa | BZT-R bit | Turgʻun bit | Tejaldi |
|---|---|---|---|
| 0 | 30 | 27 | −3 |
| 1 | 27 | 27 | 0 |
| 2 | 23 | 27 | 4 |
| 3 | 20 | 27 | 7 |
| 4 | 17 | 27 | 10 |
| 5+ | **13** | 27 | **14** |

## 3. Entropiya (axborot nazariyasi)

| Maʼlumot turi | BZT-R | Turgʻun | Yutuq |
|---|---|---|---|
| Chegara maʼlumoti | **18.8 bit** | 27.0 bit | **1.44×** |
| Softmax chiqishi | **20.5 bit** | 27.0 bit | **1.32×** |

## 4. Katastrofik ayirish

`1 − 10⁻⁷`:

| Tizim | Natija | Nisbiy xato |
|---|---|---|
| float32 | 1.1920928955078125e-07 | **19 %** |
| BZT-R (halqa kodi `0.9999999`) | 9.999999994736442e-08 | **≤ 0.00003 %** |

## 5. Tartib va oʻtish

- 20 000 tasodifiy sonda tartib mosligi: **1.0000** (0 buzilish), `nan` yoʻq.
- Round-trip eng katta nisbat: **1.000**.
- Oʻtish: `0.9999 → 0.999999 → 1.0` (yangi yadro) → `1.5`.

## 6. Hajm (siqish)

| Bosqich | Hajm |
|---|---|
| float32 | 4.00 B/son |
| 4 bitli kvantlash | 0.50 B/son |
| + halqa kodi | 0.43 B/son |
| + entropiya | **0.35 B/son** |
| 1 TB maʼlumot | **→ 83 GB** |

**Muhim:** bu **yoʻqotishsiz** emas. Xato eʼlon qilinadi (4 bitda 10–15 dB SNR).
Yoʻqotishsiz 10× esa **mumkin emas** — bu 4.2-bandda isbotlangan.

## 7. Kod hajmi

| Nima | Oldin | Keyin |
|---|---|---|
| Jadval/kod hajmi | 17 941 bayt | **6 125 bayt** |
| Tezlik (Python) | encode ≈ 1.1 mln/s | decode ≈ 3.3 mln/s |

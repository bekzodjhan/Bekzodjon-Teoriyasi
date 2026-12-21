#! Ilova A. Kod

| Fayl | Nima qiladi |
|---|---|
| `bzt3/ring.py` | yadro-halqa kodi: `decompose`, `encode`, `decode`, `bits`, `max_abs_error`, `sort_key`, `to_string` |
| `bzt3/bench.py` | barcha oʻlchovlar: aniqlik, bitlar, tartib, oʻtish, katastrofik ayirish |
| `bzt2/pack.py` | 4 bitli kvantlash + entropiya (siqish quvuri) |
| `tests/test_bzt3.py` | testlar: bir qiymatlilik, chegara, tartib, oʻtish |

**Ishga tushirish:**

```
python3 -m bzt3.bench
python3 -m unittest discover -s tests -t .
```

Kod sof Python; tashqi kutubxona kerak emas.

**Asosiy funksiyalar:**

```
ring.encode(0.9997, p=6)   -> (0, 1, 3, 3000000)
ring.decode(...)           -> 0.9997
ring.max_abs_error(...)    -> 5e-11
ring.sort_key(...)         -> (0, 1, 3, -3000000)
```

---

#! Ilova B. Jadvallar

**B.1. Halqa chegaralari (p = 6)**

| Halqa | Qiymat oraligʻi | Kafolatlangan xatolik | Bit |
|---|---|---|---|
| tana | 0 … 0.9 | 5·10⁻⁷ | 30 |
| 0 | 0.9 … 0.99 | 5·10⁻⁸ | 30 |
| 1 | 0.99 … 0.999 | 5·10⁻⁹ | 27 |
| 2 | 0.999 … 0.9999 | 5·10⁻¹⁰ | 23 |
| 3 | 0.9999 … 0.99999 | 5·10⁻¹¹ | 20 |
| 4 | 0.99999 … 0.999999 | 5·10⁻¹² | 17 |
| 5 … 15 | 15 ta 9 gacha | 5·10⁻¹³ … 5·10⁻²² | 13 |

**B.2. Asosiy oʻlchovlar**

| Koʻrsatkich | Qiymat |
|---|---|
| Bir qiymatlilik (20 000 son) | 20 000 / 20 000 |
| Tartib buzilishi | 0 |
| Chegara yaqinidagi yutuq | 21× … 9.4·10⁶× |
| Kod uzunligi | 13 … 30 bit |
| Oʻrtacha (chegara maʼlumoti) | 18.8 bit |
| Oʻrtacha (softmax) | 20.5 bit |
| Kvantlash (4 bit) | 9.2 … 23.5× |
| Konstanta jadvali | 2.9× |
| Katastrofik ayirish xatosi | 19 % → 0.00003 % |

---

#! Ilova C. Lugʻat

| Atama | Oddiy tilda |
|---|---|
| **Yadro** | Sonning «uyi» — qaysi butun son yonida turgani |
| **Halqa** | Yadro chegarasidan masofa: 0.99 — birinchi, 0.999 — ikkinchi |
| **Mantissa** | Halqa ichidagi aniq oʻrin |
| **Tana** | Yadro ichidagi oddiy qism (0 … 0.9) |
| **Normalizatsiya** | Chegara oshganda yadroni oshirish qoidasi |
| **Katastrofik ayirish** | Ikki yaqin sonni ayirganda aniqlik yoʻqolishi |
| **Kvantlash** | Sonni chekli sathga yaqinlashtirish |
| **Entropiya** | Maʼlumotdagi haqiqiy axborot miqdori |
| **Posit** | 1 atrofida aniqlikni oshiradigan format (Gustafson) |
| **Shumaxer chegarasi** | Kvant holatini siqishning nazariy chegarasi |
| **SNR** | Signalning shovqinga nisbati |
| **Bit** | Axborot birligi: 0 yoki 1 |

---

#! Ilova D. Adabiyotlar

1. Knuth D. *The Art of Computer Programming*, vol. 2 — pozitsion tizimlar.
2. IEEE 754-2019 — suzuvchi nuqta standarti (`inf`, `nan`, yumaloqlash).
3. Gustafson J., Yonemoto I. *Beating Floating Point at its Own Game: Posit Arithmetic* (2017).
4. Goldberg D. *What Every Computer Scientist Should Know About Floating-Point Arithmetic* (1991).
5. Shannon C. *A Mathematical Theory of Communication* (1948).
6. Schumacher B. *Quantum coding* (1995).
7. Nielsen M., Chuang I. *Quantum Computation and Quantum Information*.
8. Jacob B. et al. *Quantization and Training of Neural Networks…* (2018).
9. Frantar E. et al. *GPTQ* (2023).
10. Dettmers T. et al. *The case for 4-bit precision* (2023).

---

*Kitob tugadi. Kod, testlar va oʻlchov fayllari `BEKZODJON_THEORY_SOURCE.zip` arxivida.*

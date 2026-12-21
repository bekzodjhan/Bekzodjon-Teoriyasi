# 06 · Realligi isboti

Nazariya ikki qismdan iborat: **matematik isbot** (nima mumkin, nima mumkin
emas) va **o'lchov isboti** (kod haqiqatan shuni qiladimi).

## A. Matematik isbot

### Teorema 1 — Birlashgan son yo'qotishsiz

`B(v) = Σ vᵢ·base^(k−1−i)`, `0 ≤ vᵢ < base` — biektiv akslantirish.

**Isbot:** `base` bo'yicha bo'lish qoldiqlari ketma-ket `v_{k−1}, …, v₀` ni
beradi. Har bir qadamda qoldiq yagona, demak teskarilash yagona. ∎

*Kodda:* `pack` / `unpack` — 43 test, jumladan 10¹³ chegarasi va undan uzun
sonlar (`10³⁰`, `10⁴⁰`).

### Teorema 2 — Pastga tushish mumkin emas

`M` xil qiymatdan `N` ta yozuv uchun eng kam hajm `N·log₂M` bit.

**Isbot:** `M^N` xil ketma-ketlik bor; `b` bit bilan ko'pi bilan `2^b` xil
kodlash mumkin; `2^b ≥ M^N ⇒ b ≥ N log₂ M`. ∎

**Natija:** 14 xonali son uchun `5.40 bayt` — mutlaq chegara.

### Teorema 3 — Bizning kodek chegaraga yaqin

`encode_bits` har bir sonni `⌈log₂ base⌉` bit bilan yozadi, ya'ni

```
haqiqiy ≤ N · (⌈log₂ M⌉ + 1)   bit
```

`1` bit — yaxlitlash va sarlavha (count, base) hisobiga.

**O'lchov:** 44.0 bit/yozuv vs chegara 43.2 bit → **1.8% ortiqcha**.

### Teorema 4 — Struktura bo'lsa 10x

Agar ketma-ketlik `vᵢ = v₀ + i` bo'lsa, `Sᵢ = 1` (birinchi yozuvdan keyin),
ya'ni har bir yozuv `1` bayt (varint) oladi. Matnda 11 bayt → **11x**. ∎

## B. O'lchov isboti

`impl/bench.py` natijalari (50 000 yozuv, Python 3.13):

```
1) 14 xonali tasodifiy son (0 .. 10^13)
   nazariy chegara: 5.50 bayt/yozuv (44 bit)
   text (14 xona)     13.89 bayt   1.00x
   varint              6.56 bayt   2.12x
   bit-pack 44 bit     5.50 bayt   2.53x   ← chegarada
   B-xona 8 bayt       8.00 bayt   1.74x
   B-token base94      7.93 belgi  1.75x

2) Ketma-ket ID
   text               11.00 bayt   1.00x
   delta               1.00 bayt  11.00x   ← 10x dan oshdi

3) 1 milliard oraliqdan ID
   text                9.89 bayt   1.00x
   bit-pack 30 bit     3.75 bayt   2.64x

4) 200 000 yozuv, 1000 xil qiymat
   text               10.88 bayt   1.00x
   dictionary          1.90 bayt   5.73x
   bit-pack indeks     1.25 bayt   8.71x
```

### Xulosa

| Da'vo | Natija |
|---|---|
| «14 xonali sonni 2.5x kichraytirish» | ✅ 2.53x (chegara 2.59x) |
| «Ketma-ketlikda 10x» | ✅ 11.0x |
| «Milliardlab raqam bitta indeks» | ✅ 8.71x |
| «Tasodifiy sonni 10x» | ❌ imkonsiz (Teorema 2) |

## C. Tekshirish

```bash
cd impl
python3 -m pytest -q     # 43 passed
python3 bench.py         # yuqoridagi jadval
```

Testlar qamrovi:

- `pack`/`unpack` — chegara qiymatlari, xato holatlar;
- `encode`/`decode` — 20 xil seed bilan tasodifiy 10¹³;
- `encode_bits`/`decode_bits` — 44 bit, kichik alifbo;
- `delta` — tartiblangan va tartibsiz;
- `dict` — takrorlar, bo'sh kirish;
- `to_cell`/`from_cell` — 2⁶⁴ chegarasi;
- `to_symbol`/`from_symbol` — base62, base94;
- `10³⁰`, `10⁴⁰` — 64 bitdan uzun sonlar.

## D. Halol cheklovlar

1. **Tasodifiy ma'lumot 2.5x dan oshmaydi.** Bu kodning kamchiligi emas —
   qonun.
2. **Python tezligi** 1–7 mln son/s. 100x tezlik uchun C/Rust kerak
   (yo'l xaritasida).
3. **Matnli token** har doim baytdan katta (base94 da 7 belgi vs 5.5 bayt).
   Token faqat **ko'rsatish** uchun qulay, saqlash uchun bayt ishlatiladi.
4. **Manfiy sonlar** qo'llab-quvvatlanmaydi (moliyaviy mikrobirliklarda
   ishlatilmaydi).

# 07 · Yo'l xaritasi

## v0.1 — Asos (bajarildi ✅)

- [x] B-son: `pack` / `unpack` (aralash asos)
- [x] Bit darajasida jamlash: `encode_bits` / `decode_bits` (chegaraga 1.8%)
- [x] B-xona: `to_cell` / `from_cell` (8 bayt, 2⁶⁴)
- [x] B-token: `to_symbol` / `from_symbol` (base62, base94)
- [x] S-son: `encode_delta` / `decode_delta`
- [x] I-son: `encode_dict` / `decode_dict`
- [x] 43 test, benchmark
- [x] Nazariya hujjatlari

## v0.2 — Model (keyingi qadam)

- [ ] Arifmetik/range coder
- [ ] `P(vᵢ | v₀…v_{i−1})` modeli (n-gramm + chastota)
- [ ] Entropiyaga yaqinlashishni o'lchash: `K → E`
- [ ] O'qitish skripti (mavjud ma'lumotdan jadval)

**Natija kutilmasi:** takrorlanuvchi/formatli ma'lumotda yana 1.2–1.5x.

## v0.3 — Tezlik

- [ ] C (yoki Rust) implementatsiyasi: `bcodec.c`
- [ ] SIMD bit-pack (AVX2: 8 son bir amalda)
- [ ] Python binding (ctypes / cffi)
- [ ] Maqsad: ≥ 100 mln son/s

**Nega muhim:** hozir Python 1–7 mln son/s beradi; hajm 2.5x kichraygani
uchun disk/network 2.5x tez, lekin CPU hali Python. C bilan 10–50x.

## v0.4 — Integratsiya (CryptoPrince)

- [ ] Buyurtma raqamlari: `CP-YYMMDD-XXNN` → format-aware pack
- [ ] Tranzaksiya hash lari: hex → 16 bayt
- [ ] Chek/receipt raqamlari: S-son
- [ ] API payload: JSON matn → binary (protobuf/custom)
- [ ] Postgres: `bigint` / `bytea` o'rniga bit-pack ustunlar
- [ ] O'lchov: real bazada hajm va javob vaqti

**Kutilma:** API 2–4x yengillashadi, baza 2.5–8x kichrayadi.

## v0.5 — Tadqiqot

- [ ] O'rganiladigan kompressor (neyron tarmoq + arifmetik coder)
- [ ] Vektor kvantlash (G-shakl → kod kitobi)
- [ ] Maqola/taqdimot: nazariya + o'lchovlar

## Metrikalar (har bosqichda o'lchanadi)

| Metrika | v0.1 | v0.2 | v0.3 | v0.4 |
|---|---|---|---|---|
| 14 xonali (bayt) | 5.50 | 5.40 | 5.40 | 5.40 |
| Ketma-ket ID | 1.00 | 0.60 | 0.60 | 0.60 |
| Tezlik (mln/s) | 1–7 | 1–7 | 100+ | 100+ |
| Testlar | 43 | 60+ | 80+ | 100+ |

## Qoidalar

1. Har bir o'zgarish **test** bilan keladi.
2. Har bir da'vo **o'lchov** bilan tasdiqlanadi (`bench.py`).
3. Yo'qotishsizlik buzilsa — o'zgarish qabul qilinmaydi.
4. «10x» faqat struktura bo'lsa va'da qilinadi.

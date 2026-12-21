# 04 · Yangi sonlar: nomlari va ta'riflari

Nazariya yangi tushunchalarni kiritadi. Har biriga **nom**, **belgi** va
**formula** berilgan — shunda ular ustida ishlash oson.

## Asosiy atamalar

### B-son (Birlashgan son)

> **Ta'rif.** `k` ta sonni aralash asosda bitta butun songa jamlagan natija.

```
B = ((((v₀ · base + v₁) · base + v₂) · base + …) · base + v_{k−1})
```

**Misol:** `(6211034110, 1294528184, …, 3668008404)` → bitta 101 xonali B-son.
**Belgi:** `B(v₀…v_{k−1})`.
**Xossa:** teskarisi bor — `B⁻¹` o'sha `k` ta sonni qaytaradi.

### B-xona (Birlashgan xona)

> **Ta'rif.** B-sonni saqlaydigan **bitta 64-bitli katak** (8 bayt).

**Formula:** `B-xona = B mod 2⁶⁴`, agar `B < 2⁶⁴` bo'lsa to'liq saqlanadi.
**Sig'imi:** `2⁶⁴ − 1 = 18 446 744 073 709 551 615` — ya'ni **19 xonali** son.
**Misol:** `9876543210123` → `8b82d98ffb080000` (8 bayt).
**Belgi:** `⟨B⟩`.

### B-token (Birlashgan token)

> **Ta'rif.** B-sonning eng qisqa **matnli** ko'rinishi (base62 yoki base94).

**Formula:** `len = ⌈log_alphabet(B)⌉`.
**Misol:** `9876543210123` → base62 da `2nsgin4F` (8 belgi), base94 da `/>gsvm@` (7 belgi).
**Belgi:** `⟦B⟧`.

### S-son (Siljish soni)

> **Ta'rif.** Ketma-ket sonlar uchun har bir sonning **oldingisidan farqi**.

```
Sᵢ = vᵢ − v_{i−1},   S₀ = v₀
```

**Misol:** `1000000, 1000001, 1000002` → `1000000, 1, 1` → 1 bayt/yozuv (11x).
**Belgi:** `Δv`.

### I-son (Indeks soni)

> **Ta'rif.** Takrorlanuvchi to'plam uchun sonning **lug'atdagi o'rni**.

```
I(v) = index of v in sorted(unique(values))
```

**Misol:** 1000 xil qiymat, 200 000 yozuv → har biri 10 bit = 1.25 bayt (8.71x).
**Belgi:** `idx(v)`.

### G-shakl (Geometrik shakl)

> **Ta'rif.** `k` ta sonni `k` o'lchovli fazodagi **bitta nuqta** sifatida
> ko'rish. B-son — shu nuqtaning manzili.

```
G = (v₀, v₁, …, v_{k−1}) ∈ [0, base)^k
```

**Misol:** 10 son → 10 o'lchovli fazoda bitta nuqta → 42 bayt.
**Belgi:** `G`.

### E-chegara (Entropiya chegarasi)

> **Ta'rif.** Yo'qotishsiz saqlash uchun **eng kam** bit soni.

```
E = N · log₂(M)
```

**Misol:** 14 xonali son uchun `E = 43.2 bit = 5.40 bayt`. Bundan pastga
tushish mumkin emas.
**Belgi:** `E`.

### K-koeffitsient (Siqilish koeffitsienti)

> **Ta'rif.** Matn hajmining kodek hajmiga nisbati.

```
K = hajm(matn) / hajm(kodek)
```

**Misol:** 13.89 / 5.50 = **2.53x**.

### M-model (O'rganilgan model)

> **Ta'rif.** Sonlar taqsimotini o'rganib, kod uzunligini `−log₂P` bilan
> belgilovchi model (arifmetik kodlash bilan birga).

**Maqsad:** `K → E` (chegaraga yaqinlashish).

## Nomlash jadvali

| Nom | Belgi | Ma'nosi | Misol natijasi |
|---|---|---|---|
| B-son | `B` | birlashgan butun son | 10 son → 1 son |
| B-xona | `⟨B⟩` | 8 baytli katak | 14 xona → 8 bayt |
| B-token | `⟦B⟧` | eng qisqa matn | 13 belgi → 7 belgi |
| S-son | `Δv` | siljish | 11 bayt → 1 bayt |
| I-son | `idx` | indeks | 10.88 → 1.25 bayt |
| G-shakl | `G` | nuqta (vektor) | 10 o'lchovli nuqta |
| E-chegara | `E` | eng kam bit | 43.2 bit |
| K-koeffitsient | `K` | tejash | 2.53x |
| M-model | `M` | o'rganilgan taqsimot | entropiyaga yaqin |

## Qisqa yozuv misoli

```
G = (6211034110, 1294528184, …, 3668008404)
B(G) = 6211034110129452818407094950940921537126995574290069977027126859541851561487075979868432493668008404
⟦B(G)⟧ = 7 belgi (base94)
K = 108 / 42 = 2.57x
```

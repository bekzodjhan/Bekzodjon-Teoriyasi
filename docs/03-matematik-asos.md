# 03 · Matematik asos

## 1. Aralash asosli jamlash (B-son)

**Ta'rif.** `base ≥ 1`, `0 ≤ vᵢ < base` bo'lsin.

```
B(v₀,…,v_{k−1}) = Σᵢ vᵢ · base^(k−1−i)
```

**Teorema 1 (biektivlik).** `B` funksiyasi `[0, base)^k → [0, base^k)` to'plamlar
orasida biektiv (bir qiymatli va teskarilanuvchan) akslantirishdir.

**Isbot.**
*In'ektivlik:* agar `B(v) = B(w)` bo'lsa, `B(v) − B(w) = 0`. Eng yuqori
razryaddan boshlab: `(v₀ − w₀)·base^{k−1} + … = 0`. Har bir had `base^{k−1}`
dan kichik bo'lgani uchun yig'indi nolga faqat barcha `vᵢ = wᵢ` bo'lganda teng.
*Syur'ektivlik:* har bir `0 ≤ B < base^k` son uchun `base` bo'yicha bo'lish
qoldiqlari `v_{k−1}, …, v₀` ni beradi. ∎

**Natija:** `k` ta son `k · log₂(base)` bitda saqlanadi — matndagi
`k · (o'nlik raqamlar soni)` baytdan ancha kam.

### 14 xonali son uchun

```
base = 10^13 + 1
bit  = log₂(10^13) = 43.19 bit
bayt = 43.19 / 8 = 5.40 bayt
matn = 14 bayt (14 raqam)
tejash = 14 / 5.40 = 2.59x  (amalda 2.53x — 44 bitga yaxlitlash hisobiga)
```

## 2. Entropiya chegarasi

**Teorema 2 (Shennon).** `M` xil mumkin bo'lgan qiymatdan `N` ta yozuvni
yo'qotishsiz saqlash uchun kamida

```
N · log₂(M)   bit
```

kerak. Bu chegara hech qanday kodlash usuli bilan buzilmaydi.

**Isbot (qisqa).** Har bir yozuv `M` xil holatdan birini tanlaydi, ya'ni
`log₂ M` bit ma'lumot olib keladi. `N` ta mustaqil yozuv — `N log₂ M` bit.
`2^b` xil bit-satri faqat `b` bit bilan ifodalanadi; `M^N` xil ketma-ketlikni
kodlash uchun `2^b ≥ M^N`, ya'ni `b ≥ N log₂ M`. ∎

### Chegara jadvali

| Ma'lumot | M (xil qiymat) | 1 yozuv uchun bit | bayt |
|---|---|---|---|
| 14 xonali son | 10¹³ | 43.2 | 5.40 |
| 1 milliard oraliq | 10⁹ | 29.9 | 3.74 |
| 10 xonali son | 10¹⁰ | 33.2 | 4.15 |
| 32 belgili hex hash | 16³² | 128 | 16.00 |
| 6 xonali PIN | 10⁶ | 19.9 | 2.49 |

**Muhim xulosa:** hash uchun chegara = 16 bayt. Bizning `hex → 16 bayt`
aynan chegaraga teng, ya'ni hashni bundan kichraytirish **hech qachon**
mumkin emas.

## 3. 10x qayerdan keladi

Tasodifiy ma'lumotda chegara `log₂ M` — va u yerda 2.5x maksimum. 10x faqat
**entropiya past** bo'lganda:

| Struktura | Usul | Entropiya | Tejash |
|---|---|---|---|
| Ketma-ketlik `n, n+1, n+2…` | S-son (delta) | ≈ 0 bit | 8–11x |
| Takrorlanish (1000 xil qiymat) | I-son (lug'at) | log₂ 1000 = 10 bit | 5.7–8.7x |
| Format `CP-YYMMDD-XXNN` | format-aware | log₂(12·28·64·90) ≈ 21 bit | 2.5x (chegara 5.75x) |
| Cheklangan oraliq | bit-pack | log₂(oraliq) | 2.5–3x |

**Formula:**

```
tejash = (matn baytlari) / (N · H(X) / 8)
```

bu yerda `H(X)` — taqsimotning entropiyasi. Struktura `H` ni tushiradi,
demak tejashni oshiradi.

## 4. O'rganiladigan model (keyingi qadam)

Statik asos o'rniga **ehtimollik modeli** ishlatiladi:

```
kod uzunligi(vᵢ) = −log₂ P(vᵢ | v₀…v_{i−1})
```

Model yaxshiroq bo'lsa, uzunlik `H(X)` ga yaqinlashadi (arifmetik kodlash).
Bu — «kompyuterni algoritmga o'rgatish» ning aniq matematik ifodasi:

- model = o'rganilgan taqsimot (neytral tarmoq, n-gramm, jadval);
- kod = arifmetik/range coder;
- natija = entropiyaga yaqin hajm.

## 5. Kolmogorov murakkabligi

Sonlar ketma-ketligining «haqiqiy» murakkabligi — uni chiqaradigan **eng qisqa
programmaning uzunligi** `K(x)`. Tasodifiy ketma-ketlik uchun `K(x) ≈ |x|`,
ya'ni siqish yo'q. Strukturali ketma-ketlik uchun `K(x) ≪ |x|`.

Bu nazariyaning falsafiy asosi: **«bitta shakl»** — bu `K(x)` ni kichraytirish,
ya'ni ma'lumotni tavsiflovchi eng qisqa qonuniyatni topish.

## 6. Kodekning formal ta'rifi

```
Kodek = (Encode, Decode)

Encode: [0, base)^k → {0,1}^m
Decode: {0,1}^m → [0, base)^k
Decode(Encode(x)) = x           (yo'qotishsizlik)
m ≈ k · log₂(base)              (chegaraga yaqinlik)
```

Bizning realizatsiya (`impl/bcodec.py`):

| Funksiya | Vazifa | Murakkablik |
|---|---|---|
| `pack` / `unpack` | B-son | O(k) |
| `encode_bits` / `decode_bits` | bit darajasida jamlash | O(k) |
| `encode_delta` / `decode_delta` | S-son | O(k) |
| `encode_dict` / `decode_dict` | I-son | O(k log k) |
| `to_cell` / `from_cell` | B-xona (8 bayt) | O(1) |
| `to_symbol` / `from_symbol` | B-token (base62/94) | O(log n) |

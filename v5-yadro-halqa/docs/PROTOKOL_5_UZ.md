# O‘lchov protokoli — 5-nashr

Bu hujjat kitobdagi har bir jadvalning qanday olinganini yozadi. Maqsad bitta:
o‘quvchi raqamni o‘zi qayta hosil qila olsin.

---

## 0. Umumiy qoidalar

1. **Bitta skript.** Har bir jadval `exp/run_all.py` ichida alohida funksiya.
   Natija `out/results5.json` ga yoziladi; kitob faqat shu fayldan o‘qiydi.
2. **Takror va mediana.** Vaqt o‘lchovlarida 5 takror, natija — mediana.
   O‘rtacha emas, chunki bitta sekin takror o‘rtachani buzadi.
3. **Isinish.** Birinchi takror hisobga olinmaydi (kesh va chastota isishi).
4. **Xato metrikasi.** Aniqlik o‘lchovlarida xato **qoldiqqa nisbatan** olinadi:
   `|x̂ − x| / d`. Boshqa metrika bilan BZT-R32 ning afzalligi ko‘rinmaydi.
5. **Seed.** Tasodifiy sonlar `random.seed(5)` va `np.random.default_rng(5)`.
6. **Apparat yozib qo‘yiladi.** `results5.json` ichida `meta` bloki bor: CPU,
   oqimlar, platforma, sana.

## 1. Qoldiq xatosi (6-bob)

```
har o‘nlik d ∈ [10^-k, 10^-(k-1)), 20 000 nuqta
x = 1 - d                       # binary64 da
f32 = float32(x)                # yaxlitlash
err = |f32 - x| / d
ring = decode(encode(x))
err_ring = |ring - x| / d
```

Nazorat: `err_ring ≤ 2^-24` har bir nuqtada (I2). Buzilish bo‘lsa, test yiqiladi.

## 2. Formatlar musobaqasi (7-bob)

Uch to‘plam: `near1` (d ~ 10⁻⁷ atrofida), `uniform`, `near0`. Har birida
20 000 son. Besh format: float32, bfloat16, float16, fixed32, BZT-R32.
Har biri uchun mediana, maksimum va mutlaq xato yoziladi.

## 3. Tartib (8-bob)

```
1 000 000 tasodifiy x
K32 = order_key(x)      # kod ichidan
K64 = order_key64(x)    # (tomon, qoldiq) dan
qat'iy buzilish: K(x_i) > K(x_j) bo‘lishi, x_i < x_j bo‘lganda
tenglik: K(x_i) == K(x_j), x_i != x_j bo‘lganda
```

`order_key64` `float(d).as_integer_ratio()` dan foydalanadi — bu qoldiqning
barcha 53 bitini saqlaydi va 2⁻⁶⁴ gacha aniqlik beradi.

## 4. Siqish (9-bob)

Har bir ma’lumot uchun 1 000 000 float32, 250 talik bloklar:

- 4 bitli kvantlash: blok minimumi va qadami saqlanadi (8 bayt / 250 son);
- qo‘shimchasiga `zlib.compress(level=6)`;
- sifat: `SNR = 20·log10(rms(signal) / rms(xato))`;
- nazorat: `zlib` yo‘qotishsiz rejimda ham o‘lchanadi (tasodifiy baytlar uchun).

## 5. Tezlik (10-bob)

```
50 000 000 uint32, 5 takror, mediana
rejimlar: copy, pack_naive, pack_u128, pack_buf (+ unpack variantlari)
oqimlar: 1 va 4 (OpenMP)
tasodifiy murojaat: 1 000 000 indeks, alohida o‘lchanadi
```

Nazorat: `packers_agree` (to‘rt packer bir xil bayt beradi) va
`roundtrip_ok` (unpack(pack(x)) == x).

## 6. BZT-F (11-bob)

Besh ma’lumot turi, 1 000 000 butun son:

| Nomi | Taqsimot |
|------|----------|
| tekis 10⁹ | `randint(0, 10^9)` |
| ketma-ket | `1000 + i` |
| kam kardinallik | 7 ta qiymatdan tasodifiy |
| klasterlangan | 100 ta markaz atrofida ±50 |
| vaqt belgilari | 1 700 000 000 + saralangan tasodifiy qadamlar |

Rejimlar: bitta baza (global), 1024 talik bloklar, zlib. Sarlavha (24 bayt)
va CRC (4 bayt) hisobga olinadi. Nazorat: har bir rejimda aynan tiklash.

## 7. Fan misollari (13-bob)

Har biri darslik formulasidan:

| Misol | Formula |
|-------|---------|
| matematika | `1 - 1e-10` |
| kosmos | `1 - 1/(2γ²)`, γ = 7000/0.938 |
| gravitatsiya | `GM/(Rc²)`, GM = 3.986e14 |
| neyrobiologiya | `1 - exp(-0.1/1000)` |
| genetika | `1 - (1 - 1e-9)^10` |
| sun’iy intellekt | softmax: `1 - exp(-20)/10` |

Xato qoldiqqa nisbatan o‘lchanadi; `0` — aynan tiklash (I11).

## 8. Yig‘iladigan xato (12-bob)

```
10 000 000 qadam, har qadamda x *= (1 - 1e-7)
nazariy: exp(-1) = 0.36787944117
holatlar: float32, BZT-R32, binary64, binary64 + BZT faqat yozishda
```

## 9. Nimani takrorlab bo‘lmaydi

- **Tezlik raqamlari** apparatga bog‘liq. Boshqa mashinada 2–3 barobar farq
  bo‘lishi mumkin; nisbatlar (18×, 1.27×) esa saqlanadi.
- **Aniqlik raqamlari** IEEE 754 ga bog‘liq, ya’ni platformadan qat’i nazar
  bir xil chiqadi. Ular to‘liq takrorlanadi.

## 10. Buyruqlar

```bash
python3 -m unittest discover -s tests -v
python3 exp/run_all.py
g++ -O3 -march=native -std=c++17 -fopenmp bench/pack_bench.cpp -o bench/pack_bench
./bench/pack_bench 50000000 5 4
python3 book5.py
```

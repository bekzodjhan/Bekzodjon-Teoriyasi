# 01 · Tushuncha: g'oya qanday ishlaydi

## Kundalik misol

O'n ta sonni qog'ozga yozamiz:

```
6211034110  1294528184  709495094   921537126   9955742900
6997702712  6859541851  5614870759  7986843249  3668008404
```

Matnda bu — 10 ta alohida yozuv, jami **108 belgi** (probel bilan).

Endi ularni **bitta songa** aylantiramiz:

```
6211034110129452818407094950940921537126995574290069977027126859541851561487075979868432493668008404
```

Bu — **B-son** (birlashgan son). U 42 bayt. Ya'ni 2.57x kichik, va eng
muhimi: undan o'sha 10 ta sonni **aynan** qaytarish mumkin.

## Nega bu ishlaydi

Sonlar o'nlik sanoq tizimida **matn** sifatida yoziladi: har bir raqam — bitta
belgi (1 bayt). Lekin son — bu belgi emas, **qiymat**. Qiymatni saqlash uchun
kerak bo'lgan joy qiymatning o'ziga bog'liq:

| son | o'nlik matnda | kerakli bit | baytda |
|---|---|---|---|
| 7 | 1 belgi | 3 bit | 1 |
| 1000 | 4 belgi | 10 bit | 2 |
| 9 876 543 210 123 | 13 belgi | 44 bit | 5.5 |

Ya'ni matn har doim **ortiqcha** yozadi: `1000` ni 4 belgi bilan saqlaydi,
aslida esa 10 bit (1.25 bayt) yetadi.

## «Shakl» nima degani

Har bir sonni **koordinata** deb qaraymiz. 10 ta son — bu 10 o'lchovli fazodagi
**bitta nuqta**:

```
nuqta = (v₀, v₁, v₂, …, v₉)  ∈  [0, base)¹⁰
```

Nuqtaning «manzili» — bitta butun son:

```
B = ((((v₀ · base + v₁) · base + v₂) · base + …) · base + v₉)
```

Bu manzilni istalgan sanoq tizimida yozish mumkin:

- ikkilikda → 42 bayt,
- base62 da → qisqa token,
- 64-bitli katakda → 8 bayt (agar son 2⁶⁴ dan kichik bo'lsa).

Ya'ni **«bitta shakl»** — bu o'sha manzilning ko'rinishi. Shakl sehr emas:
u **sanoq tizimi** va **asos** (base) tanlovi.

## Uch qatlam

Nazariya uch qatlamdan iborat:

1. **Jamlanma (B-son).** k ta son → bitta butun son. Yo'qotishsiz, teskarisi
   bor. 2.5x gacha beradi (tasodifiy ma'lumotda ham).
2. **Struktura (S-son, I-son).** Sonlar tasodifiy emas: ketma-ket, takroriy,
   formatli. Farq (delta) yoki indeks (lug'at) ishlatilsa — 8–11x.
3. **Model (kelajak).** Taqsimot o'rganiladi (`P(keyingi raqam | oldingilar)`)
   va kod uzunligi entropiyaga yaqinlashadi. Bu — «kompyuterni algoritmga
   o'rgatish» ning matematik shakli.

## Muhim tushuncha: chegara

Har qanday yo'qotishsiz kodlash uchun **eng kichik hajm** bor:

```
eng kam bit = log₂(mumkin bo'lgan qiymatlar soni)
```

14 xonali son uchun: `log₂(10¹³) = 43.2 bit = 5.4 bayt`.
Demak 13 belgidan 5.4 baytdan pastga tushish **mumkin emas** — na shakl, na
neyron tarmoq, na kvant kompyuter bilan.

Lekin 2.5x — bu ham katta: 1 TB ma'lumot 400 GB bo'ladi, va o'qish tezligi
hajmga bog'liq bo'lgani uchun amalda **2.5x tezlik** beradi.

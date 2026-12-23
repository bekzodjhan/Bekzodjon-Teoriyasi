# Portfel sinovi — 10 sxema, 10 juftlik, $100

**Sana:** 2026-12-23 · **Birja:** Binance (public REST, kalitsiz) · **Kod:** [`experiments/portfolio_lab.py`](../experiments/portfolio_lab.py), [`experiments/make_ods.py`](../experiments/make_ods.py) · **Jadval:** [`PORTFEL_SINOVI.ods`](PORTFEL_SINOVI.ods) · **Xom natija:** [`experiments/portfolio_results.json`](../experiments/portfolio_results.json)

> **English abstract.** Ten mechanical strategies were run as equal-weight portfolios on ten
> USDT pairs (≥5 years of history), on 1-hour and daily bars, starting from 100 USD, with 0.10 %
> fee per side and 0.02 % slippage. Twenty-five portfolio-level tests were produced (10 base +
> 15 stop-loss variants), each split 70/30 in-sample/out-of-sample and checked with a 200-draw
> circular-shift permutation test at portfolio level. **No strategy beats random timing:
> every positive result has p ≥ 0.41** (Bonferroni threshold 0.002). All five 1-hour portfolios lost
> money (−20 % … −92 %); fees alone consumed 60–262 % of capital. On daily bars the best
> risk-adjusted candidate is *price > SMA200 + 5 % stop-loss*: +103 % total (CAGR 12.5 %),
> out-of-sample +16.9 %, max drawdown 37 %, Sharpe 0.58 — but p = 0.53, so it is a hypothesis,
> not a proven edge. A block bootstrap of that portfolio puts a 100 USD year at
> **77 … 163 USD (5–95 %), median 106 USD, 40 % chance of a loss**.

---

## 1. Qamrov — halol chegara

| Nima | Qiymat |
|---|---|
| Birja | Binance (public REST). Boshqa birjalar API kaliti va ma'lumot litsenziyasisiz tekshirilmadi |
| Juftliklar | 10 ta, kamida 5 yillik tarix: BTC, ETH, ZEC, SOL, XRP, BNB, NEAR, DOGE, TRX, ADA |
| Chiqarilgan | HYPE, HOME, STRK, ENA, PEPE — tarixi qisqa (2–3 yil) |
| Chiqarilmagan sabab | Stablecoin (USDC, USD1, RLUSD…), aksiya tokenlari (NVDAB, SOXLB…), leverage tokenlar |
| Taymfreym | 1 soat (2 yil, 17 520 bar) va kunlik (6 yil, 2 190 bar) |
| Kapital | **$100** (teng vazn: har juftlikka $10) |
| Xarajat | komissiya 0.10 % bir tomonga + slippage 0.02 % |

**Muhim:** $100 bilan har juftlikka $10 tushadi. Bu Binance minimal buyurtma ($5) dan yuqori, lekin
juda kichik: 10 ta pozitsiya uchun boshqaruv xatosi katta bo'ladi.

## 2. Metodika

1. **Signallar** bar yopilishida hisoblanadi, ijro keyingi bar narxida — kelajakka qarash yo'q.
2. **Portfel** — teng vaznli o'rtacha; barcha juftliklar bir xil kalendar oynada.
3. **IS/OOS** — birinchi 70 % in-sample, oxirgi 30 % out-of-sample.
4. **Stop-loss** (sug'urta) — 5 %, 10 %, 15 %; stop tegsa chiqadi va signal nolga qaytmaguncha
   qayta kirmaydi.
5. **Permutatsiya** — barcha juftliklar bir xil siljiladi (200 marta). p — "tasodifiy vaqt
   shu natijadan yaxshiroq bo'lish ulushi".
6. **Bonferroni** — 25 test uchun ahamiyatlilik chegarasi 0.05 / 25 = **0.002**.
7. **Bootstrap** — 21 kunlik bloklar, 5 000 yo'l, 252 kun → $100 dan 1 yillik taqsimot.

## 3. Natijalar — 1 soatlik savdo (2 yil)

| Sxema | Natija | DD | Sharpe | Xarajat | Bitim | 100 $ dan |
|---|---|---|---|---|---|---|
| S1 SMA 9/21 | **−79.8 %** | 82.3 % | −1.33 | **224.8 %** | 937 | 20 $ |
| S2 RSI(14) qaytish | −71.1 % | 77.0 % | −1.66 | 61.5 % | 256 | 29 $ |
| S3 Bollinger chiqish | −62.3 % | 65.9 % | −0.95 | 165.4 % | 689 | 38 $ |
| S4 Momentum 24 soat | **−92.0 %** | 92.4 % | −2.74 | **261.9 %** | 1091 | 8 $ |
| S5 Donchian breakout | −20.3 % | 32.1 % | −0.25 | 59.6 % | 248 | 80 $ |

**Xulosa:** qisqa muddatli savdo bu komissiya sharoitida ishlamaydi. Xarajat ustuni buni bir
qatorda ko'rsatadi: S4 da 262 % — boshlang'ich kapitaldan 2.6 baravar ko'p.

## 4. Natijalar — kunlik savdo (6 yil)

| Sxema | Natija | CAGR | IS → OOS | DD | Sharpe | 100 $ dan |
|---|---|---|---|---|---|---|
| L1 SMA 50/200 | +63.6 % | +8.6 % | +91.9 % → **−14.7 %** | 48.2 % | +0.41 | 164 $ |
| L2 Sotib olib ushlash | **+1899.6 %** | +64.7 % | +2253 % → **−15.0 %** | **77.1 %** | +1.05 | 2000 $ |
| L3 Narx > SMA200 | +147.5 % | +16.3 % | +137.4 % → **+4.2 %** | 44.5 % | +0.61 | 247 $ |
| L4 Volatillik nishoni 40 % | +258.8 % | +23.7 % | +320.0 % → −14.6 % | 49.6 % | +0.78 | 359 $ |
| L5 RSI(14) < 40 | −36.6 % | −7.3 % | +2.7 % → −38.2 % | 58.2 % | +0.07 | 63 $ |

**Ikki muhim fakt:**

1. **Sotib olib ushlash hamma "strategiyadan" yaxshiroq** — +1899 % (6 yil, 10 juftlik savati).
   Ya'ni bu davrda strategiyalar alfa qo'shmadi, beta (bozorda bo'lish) hamma narsani qildi.
2. **Oxirgi 30 % da deyarli hammasi minusda** — bozor rejimi o'zgardi. Faqat L3 (trend filtri)
   OOS da musbat: +4.2 %.

## 5. Stop-loss (sug'urta) ta'siri

| Sxema | Stop | Natija | OOS | DD | Sharpe | p | 100 $ dan |
|---|---|---|---|---|---|---|---|
| L3 Narx > SMA200 | yo'q | +147.5 % | +4.2 % | 44.5 % | 0.61 | 0.685 | 247 $ |
| **L3 Narx > SMA200** | **5 %** | **+103.0 %** | **+16.9 %** | **37.1 %** | **0.58** | **0.530** | **203 $** |
| L3 Narx > SMA200 | 10 % | +101.7 % | +12.5 % | 39.8 % | 0.53 | 0.735 | 202 $ |
| L3 Narx > SMA200 | 15 % | +87.6 % | +8.1 % | 40.7 % | 0.49 | 0.815 | 188 $ |
| L2 Sotib olib ushlash | yo'q | +1899.6 % | −15.0 % | 77.1 % | 1.05 | 1.000 | 2000 $ |
| L2 Sotib olib ushlash | 10 % | +590.4 % | −29.5 % | 55.9 % | 0.90 | 0.690 | 690 $ |
| L4 Volatillik nishoni | yo'q | +258.8 % | −14.6 % | 49.6 % | 0.78 | 0.920 | 359 $ |
| L4 Volatillik nishoni | 10 % | +54.5 % | −0.1 % | **9.3 %** | **0.99** | 0.955 | 155 $ |
| L4 Volatillik nishoni | 15 % | +73.9 % | −2.5 % | 19.7 % | 0.86 | 0.755 | 174 $ |

**O'qish:** stop-loss riskni haqiqatan kamaytiradi (L4: DD 49.6 % → 9.3 %), lekin foydani ham
kesadi (259 % → 54 %). Eng yaxshi risk/foyda nisbati — **L3 + 5 % stop**: DD 37 %, OOS musbat.

## 6. Tanlov — "foyda bor, risk juda kam" ro'yxati

Mezonlar va natija:

| Daraja | Shart | Soni |
|---|---|---|
| **A** | foyda > 0, DD < 25 %, OOS > 0, Sharpe > 0.5 | **0 ta** |
| **B** | foyda > 0, DD < 40 %, OOS > 0 | **2 ta** |
| C | foyda > 0, DD < 50 % | 10 ta |
| Jami testlar | — | 25 |

**B daraja (yagona nomzodlar):**

| Sxema | Natija | OOS | DD | Sharpe | p | 100 $ dan |
|---|---|---|---|---|---|---|
| L3 Narx > SMA200 + stop 5 % | +103.0 % | +16.9 % | 37.1 % | 0.58 | 0.530 | 203 $ |
| L3 Narx > SMA200 + stop 10 % | +101.7 % | +12.5 % | 39.8 % | 0.53 | 0.735 | 202 $ |

**Ammo p = 0.53.** Ya'ni bu natija tasodifiy siljishdan ajralmaydi. Bonferroni chegarasi 0.002 —
hech bir test undan o'tmadi. **B daraja — kuzatuv ro'yxati, isbotlangan ustunlik emas.**

## 7. $100 bilan qancha o'qish mumkin

Eng yaxshi nomzod (L3 + 5 % stop) uchun blok-bootstrap, 1 yil, 5 000 yo'l:

| Ko'rsatkich | $100 dan |
|---|---|
| Yomon holat (5 %) | **77 $** |
| 25 % | 92 $ |
| **Mediana** | **106 $** |
| 75 % | 124 $ |
| Yaxshi holat (95 %) | **163 $** |
| Zarar ehtimoli | **40 %** |

Tarixiy 6 yillik natija: $100 → $203 (CAGR 12.5 %). Lekin bu 6 yilning 5 yili bull bozori edi.

**Javob:** oyiga 1–2 $ emas, **yiliga ~6 $ mediana**, va 40 % ehtimol bilan zarar. Bu $100 uchun
juda oz. Kapital kichik bo'lganda komissiya va slippage ulushi katta bo'ladi.

## 8. BZT hisob-kitobi bilan farqi

Bir xil pozitsiya, faqat hisob-kitob formati boshqa ([batafsil](BIRJA_SINOVI.md)):

| Format | Natijaga ta'siri |
|---|---|
| float32 | ±0.00001 pp |
| BZT-R32 | ±0.00004 pp |
| Komissiya (bir bitim) | 0.20 pp |

Ya'ni format xatosi komissiyaning **1/5000** qismi. Savdo natijasiga ta'siri yo'q.
BZT ning haqiqiy afzalligi — chegaraga yaqin masofani saqlash (float32 dan 6 600× … 5 000 000×
aniqroq), ya'ni **o'lchov va hisobot** qatlamida.

## 9. Risklar

| Risk | Daraja | Izoh |
|---|---|---|
| Komissiya | **yuqori** | 1h da kapitalning 60–262 % i ketdi |
| Rejim o'zgarishi | **yuqori** | 15 musbat testning 15 tasida OOS natija IS dan yomon; faqat 4 tasida OOS musbat |
| Overfitting | **yuqori** | 25 test, 0 tasi Bonferroni dan o'tdi |
| Kichik kapital | o'rta | $10 pozitsiya — minimal buyurtmaga yaqin |
| Slippage | o'rta | 0.02 % qat'iy qabul qilindi, real sharoitda ko'proq |
| Likvidlik | past | faqat yuqori hajmli juftliklar |
| Texnik xato | past | kod ochiq, qayta yurgiziladi |

## 10. Xulosa va tavsiya

1. **Qisqa muddatli (1 soat) savdo bu xarajat bilan foydasiz** — 5 sxemaning hammasi minusda.
2. **Kunlik trend filtri (L3) — yagona mantiqiy g'oya:** sotib olib ushlashdan kamroq daromad,
   lekin ancha kam risk (DD 44.5 % vs 77.1 %) va OOS da musbat.
3. **Stop-loss riskni kamaytiradi, foydani ham.** 5 % stop — eng yaxshi nisbat.
4. **Statistik isbot yo'q.** Hech bir sxema permutatsiya testidan o'tmadi (p ≥ 0.41).
   Shuning uchun bu **gipoteza**, "ishlaydigan algoritm" emas.
5. **$100 uchun kutilgan natija: yiliga ~6 $ mediana, 40 % zarar ehtimoli.**
   Bu daromad manbai emas — o'lchov va o'rganish vositasi.

**Tavsiya:** L3 + 5 % stop ni **demo (paper) hisobda 3–6 oy** oldinga sinash. Agar OOS natijasi
saqlanib qolsa, kichik kapital bilan boshlash mumkin. Real pulni hozir qo'ymaslik kerak.

**Bu hujjat investitsiya maslahati emas.**

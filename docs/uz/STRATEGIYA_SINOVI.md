# 10 ta savdo sxemasi — birjada sinov natijalari

**Sana:** 2026-12-23 · **Ma'lumot:** Binance public REST · **Kod:** [`experiments/strategy_lab.py`](../experiments/strategy_lab.py) · **Xom natija:** [`experiments/strategy_results.json`](../experiments/strategy_results.json)

> **English abstract.** Ten mechanical strategies (5 intraday on 1-hour bars, 5 long-term on daily
> bars) were backtested on BTCUSDT and ETHUSDT with 0.10 % fee per side and 0.02 % slippage, no
> look-ahead, 70/30 in-sample/out-of-sample split and a circular-shift permutation test (500 draws).
> **Twenty tests, zero strategies with statistically significant edge** (smallest p = 0.186). Every 1-hour
> strategy lost money: 367–1607 trades pay 88–386 % of the capital in costs. On daily bars the SMA-200 filter was
> best (+102.6 % BTC, +195.2 % ETH vs buy-and-hold +88.6 % / +139.0 %), but it gave back most of its
> in-sample gain out-of-sample. The BZT number format changes the same backtest result by
> **0.00001–0.00004 percentage points** — about 1/5000 of one trade's commission.

---

## 1. Qisqa xulosa

1. **20 ta test, 0 ta tasdiqlangan ustunlik.** Hech bir sxema permutatsiya testidan o'tmadi
   (eng kichik p = 0.19). Ya'ni kirish vaqtlari tasodifiy siljishdan ajralmadi.
2. **1 soatlik savdo komissiya bilan o'ladi.** 5 sxema ham yutqazdi: −41 % … −99 %. Sabab —
   367…1607 bitim, ya'ni **88…386 % xarajat** (kapitalning foizida).
3. **Kunlik savdoda trend filtri ishladi:** `Narx > SMA200` filtri BTC da +102.6 %, ETH da
   +195.2 % berdi (sotib olib ushlash: +88.6 % / +139.0 %), drawdown esa yarmi.
   Lekin out-of-sample da foyda deyarli yo'qoldi — bu overfitting belgisi.
4. **BZT formati natijani o'zgartirmaydi:** bir xil backtest float32 da ±0.00001 pp,
   BZT-R32 da ±0.00004 pp farq berdi. Komissiya — 20 bp. Ya'ni format xatosi bitta bitim
   komissiyasining **1/5000** qismi.

## 2. Metodika

| Qoida | Qiymat |
|---|---|
| Signal hisoblash | bar yopilishida |
| Ijro | keyingi bar narxidan (kelajakka qarash yo'q) |
| Komissiya | 0.10 % har tomonga (taker) |
| Slippage | 0.02 % |
| Pozitsiya | bir vaqtda bitta, leverage yo'q, short = −1 |
| Bo'linish | birinchi 70 % in-sample (IS), oxirgi 30 % out-of-sample (OOS) |
| Test | 500 marta pozitsiyani aylantirish (permutatsiya), p < 0.05 = ustunlik |

**Ma'lumot oynalari:** 1 soatlik — 2023-12-24 → 2026-12-23, 26 280 bar (BTC bu davrda
126 011 dan 38 768 gacha tushib, keyin 46 500 ga qaytdi). Kunlik — 2020-12-25 → 2026-12-23,
2 190 bar (BTC +88.2 %, ETH +138.7 %).

## 3. O'nta sxema

**Qisqa muddat (1 soatlik bar):**

| Kod | Nomi | Kirish | Chiqish |
|---|---|---|---|
| S1 | SMA 9/21 kesishmasi | SMA9 > SMA21 → long, aks holda short | doim bozorda |
| S2 | RSI(14) qaytish | RSI < 30 → long; RSI > 70 → short | RSI 50 ni kesib o'tganda |
| S3 | Bollinger(20, 2σ) | narx yuqori tasma ustida → long; pastda → short | o'rta chiziqda |
| S4 | Momentum 24 soat | 24 bar daromad > +2 % → long; < −2 % → short | 0 ni kesganda |
| S5 | Donchian(20) | 20 bar maksimumidan yuqori → long (faqat long) | 10 bar minimumidan pastda |

**Uzoq muddat (kunlik bar):**

| Kod | Nomi | Qoida |
|---|---|---|
| L1 | SMA 50/200 oltin kesishma | SMA50 > SMA200 → long, aks holda cash |
| L2 | Sotib olib ushlash | doim long (nazorat) |
| L3 | Narx > SMA200 filtri | narx SMA200 dan yuqori → long, pastda → cash |
| L4 | Volatillik nishoni 40 % | doim long, hajm = 40 % / real volatillik (0…1) |
| L5 | RSI(14) < 40 (kunlik) | RSI < 40 → long, RSI > 60 → cash |

## 4. Natijalar — qisqa muddat (1 soat)

| Sxema | Juftlik | To'liq davr | Bitimlar | Yutuq | Maks. DD | p |
|---|---|---|---|---|---|---|
| S1 SMA 9/21 | BTC | **−94.9 %** | 1424 | 31.5 % | 96.4 % | 0.190 |
| S2 RSI(14) | BTC | −73.4 % | 387 | 45.5 % | 78.4 % | 0.730 |
| S3 Bollinger | BTC | −88.9 % | 1055 | 45.4 % | 91.9 % | 0.210 |
| S4 Momentum | BTC | **−98.0 %** | 1285 | 31.3 % | 98.4 % | 0.930 |
| S5 Donchian | BTC | **−51.2 %** | 381 | 48.0 % | 63.4 % | 0.304 |
| S1 SMA 9/21 | ETH | −96.2 % | 1448 | 32.0 % | 96.7 % | 0.218 |
| S2 RSI(14) | ETH | −88.5 % | 381 | 48.0 % | 91.3 % | 0.938 |
| S3 Bollinger | ETH | −91.3 % | 1052 | 45.1 % | 92.0 % | 0.272 |
| S4 Momentum | ETH | **−99.1 %** | 1607 | 33.7 % | 99.1 % | 0.770 |
| S5 Donchian | ETH | **−41.4 %** | 367 | 49.6 % | 56.3 % | 0.186 |

**Xarajat hisobi** (∑|Δpozitsiya| × 0.12 %, kapitalga nisbatan): S1 — **342 %**, S3 — 253 %,
S4 — 308 %, S2 — 93 %, S5 — 91 %. Yutuq foizi 31–50 %, ya'ni tanga tashlashga yaqin;
komissiya esa har o'tishda, shartsiz olinadi.

## 5. Natijalar — uzoq muddat (kunlik)

| Sxema | Juftlik | To'liq davr | IS | OOS | Bitimlar | Yutuq | DD | p |
|---|---|---|---|---|---|---|---|---|
| L1 SMA 50/200 | BTC | −4.0 % | +124.1 % | −55.7 % | 6 | 50.0 % | 63.7 % | 0.656 |
| L2 Sotib olib ushlash | BTC | +88.6 % | +263.5 % | −46.3 % | 1 | 100 % | 76.6 % | 1.000 |
| **L3 Narx > SMA200** | BTC | **+102.6 %** | +129.0 % | −8.5 % | 25 | 56.0 % | **36.3 %** | 0.228 |
| L4 Volatillik nishoni | BTC | +30.2 % | +149.6 % | −46.6 % | 1533 | 49.2 % | 65.3 % | 0.860 |
| L5 RSI(14) < 40 | BTC | −65.0 % | −32.6 % | −46.2 % | 24 | 50.0 % | 70.4 % | 0.964 |
| L1 SMA 50/200 | ETH | −19.8 % | −3.8 % | −16.6 % | 7 | 57.1 % | 68.6 % | 0.678 |
| L2 Sotib olib ushlash | ETH | +139.0 % | +250.9 % | −30.0 % | 1 | 100 % | 79.3 % | 1.000 |
| **L3 Narx > SMA200** | ETH | **+195.2 %** | +176.8 % | **+6.6 %** | 15 | 60.0 % | **41.9 %** | 0.210 |
| L4 Volatillik nishoni | ETH | +48.6 % | +109.9 % | −28.4 % | 1940 | 51.2 % | 60.9 % | 0.850 |
| L5 RSI(14) < 40 | ETH | −50.1 % | +7.7 % | −52.4 % | 26 | 46.2 % | 75.5 % | 0.856 |

## 6. Tahlil — nima ishladi, nima ishlamadi

**Ishlagan yagona g'oya — trend filtri (L3).** Ikkala juftlikda ham sotib olib ushlashdan
yaxshiroq, drawdown deyarli yarmi (36 % vs 77 %). Mantiq: yirik tushishlarda cash da o'tirish.

Kunlik sxemalarda xarajat kichik: L3 — 6.0 % (BTC) va 3.6 % (ETH), L1 — 1.4 %/1.7 %,
L5 — 5.6 %/6.1 %. Ya'ni kunlik savdoda muammo komissiya emas, qoidaning o'zi.

**Lekin uchta ogohlantirish bor:**

1. **Out-of-sample da ustunlik yo'qoldi.** BTC L3: in-sample +129 % → OOS −8.5 %.
   ETH L3: +176.8 % → +6.6 %. In-sample — o'tmish, OOS — kelajakka yaqinroq.
2. **Hech biri statistik ahamiyatli emas.** Eng kichik p = 0.186 (S5). 20 ta test o'tkazildi:
   20 tasida 5 % darajada kamida bitta soxta topilma chiqishi ehtimoli ~64 %. Shuning uchun
   "eng yaxshi" ni tanlash — overfitting.
3. **Parametrga juda sezgir.** Uch trend qoidasi: L1 (SMA 50/200) **−4.0 %**, L2 (sotib olib
   ushlash) **+88.6 %**, L3 (narx > SMA200) **+102.6 %**. Farq faqat chiqish qoidasida
   (6, 1 va 25 bitim) — bu barqaror ustunlik emas.

**Nima ishlamadi:** 1 soatlik barcha sxemalar, kunlik RSI qaytishi (L5), oltin kesishma (L1),
volatillik nishoni (L4 — sotib olib ushlashdan yomon).

## 7. BZT hisob-kitobi bilan taqqoslash

Bir xil pozitsiya, bir xil narxlar — faqat hisob-kitob formati boshqa:

| Sxema | float64 natija | float32 farqi | BZT-R32 farqi |
|---|---|---|---|
| S1 BTC 1h | −92.36 % | −0.000010 pp | +0.000006 pp |
| L3 BTC 1d | +110.72 % | +0.000041 pp | +0.000032 pp |

**O'qish:** format natijani **yuz mingdan bir foiz punkti** darajasida o'zgartiradi. Bir bitim
komissiyasi 20 bp = 0.20 pp. Ya'ni format xatosi komissiyaning **1/5000** qismi.

**Qayerda BZT haqiqatan farq qiladi (o'lchangan, oldingi hujjatda):** chegaraga yaqin masofada —
`d = 1 − x` ni saqlashda float32 dan 6 600× … 5 000 000× aniqroq. Bu **signal** emas,
**o'lchov** aniqligi: risk metrikani, daromadni, funding hisobini to'g'ri chiqarish uchun.

**Qayerda farq yo'q:** savdo natijasida. Format strategiya yaratmaydi.

## 8. Risklar va ochiq cheklovlar

- **Bitta juftlik, bitta davr.** BTC va ETH — ikkisi ham bir xil bozor rejimida. Boshqa davrda
  natija boshqacha bo'ladi.
- **Slippage real emas:** 0.02 % qat'iy qabul qilindi; real bozorda katta hajmda u ko'proq.
- **Likvidlik, funding, birja to'xtashi** hisobga olinmadi.
- **Overfitting:** 10 sxema × 2 juftlik = 20 test; eng yaxshisini tanlash statistik xato.
- **OOS ham tarix:** "out-of-sample" faqat mening tanlagan bo'linishim uchun.
- **Bu investitsiya maslahati emas.** Bu o'lchov hisoboti.

## 9. Qayta yurgizish

```bash
python3 experiments/strategy_lab.py     # natijani strategy_results.json ga yozadi
```

Har bir raqam shu skriptdan chiqadi: yangi oynada yurgizsangiz, yangi raqamlar chiqadi —
bu normal, chunki ma'lumot tirik.

## 10. Xulosa

1. **10 sxema, 20 test, 0 tasdiqlangan ustunlik.** Ochiq natija shu.
2. **1 soatlik savdoni komissiya yeydi** — 367…1607 bitimda 88…386 % xarajat.
3. **Kunlik trend filtri eng yaxshi g'oya**, lekin out-of-sample da foydasi yo'qoladi.
4. **BZT formati savdo natijasini o'zgartirmaydi** (1/5000 komissiya), lekin o'lchov aniqligini
   oshiradi — integratsiya shu qatlamda mantiqiy.

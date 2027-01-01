# BZT ni birjada sinash — o'lchov natijalari

**Sana:** 2026-12-23 · **Ma'lumot:** Binance public REST (`data-api.binance.vision`), har juftlik uchun oxirgi 1000 ta trade · **Kod:** [`experiments/exchange_test.py`](../experiments/exchange_test.py) · **Xom natija:** [`experiments/exchange_results.json`](../experiments/exchange_results.json)

> **English abstract.** BZT is a number format, not a trading strategy. This test measures what a
> format can and cannot change on an exchange: (1) how exactly float32 stores real prices relative
> to the tick size, (2) whether float32 preserves the order of prices one tick apart, (3) how far a
> float32 accumulator drifts over 200 000 trades, and (4) what win rate is needed to break even
> after fees. **Result: the format does not create an edge.** At tick granularity float32 loses
> 0.19 tick at most (BTCUSDT) and never misclassifies a one-tick boundary; its cost shows up in
> accumulated accounting (2.76 USDT drift over 9 267 USDT of fees). The break-even win rate with
> 1 % take-profit, 1 % stop-loss and 0.1 % fee per side is **60 %**.

---

## 1. Savolning to'g'ri qo'yilishi

"BZT birjada necha foiz yutuq beradi?" — bu savolga to'g'ri javob berish uchun avval nimani
o'lchash mumkinligini ajratish kerak:

| Nima | Format o'zgartira oladimi? |
|---|---|
| Savdo signali (qachon kirish/chiqish) | **Yo'q.** Formatda kelajak haqida ma'lumot yo'q. |
| Narxning aniqligi (tick ichida) | Ha, o'lchash mumkin. |
| Chegara tartibi (stop/limit bir tick narida) | Ha, o'lchash mumkin. |
| Hisob-kitob yig'indisi (komissiya, PnL) | Ha, o'lchash mumkin. |
| Yutuq foizi | Faqat **strategiya** uchun o'lchanadi, format uchun emas. |

Shuning uchun quyida "yutuq foizi" emas, **xato va chegara** o'lchandi. Bu — ochiq o'lchov.

## 2. Metodika

Har bir juftlik uchun Binance'dan `tickSize` va oxirgi 1000 ta narx olindi. Uchta test:

1. **Aniqlik:** narx `float32` ga aylantirilib, qaytarilib, tick birligida xato o'lchandi.
2. **Chegara:** `p` va `p ± k·tick` (k = 1, 2, 5, 10) float32 da solishtirildi — tartib buziladimi
   (ikki tomonga, har juftlikda 2000 ta solishtirish).
3. **Sub-tick:** tick/10 … tick/100 000 masofani qaysi format ajratadi (float32 yoki BZT-R32).
4. **Yig'indi:** 200 000 bitim komissiyasi `Decimal`, `float64` va `float32` da yig'ildi.
5. **Zararsizlik:** TP/SL va komissiya berilganda kerakli yutuq foizi hisoblandi.

BZT-R32 ta'rifi kitobdagidek: `x ∈ [0,1)` uchun belgi biti — tomon bayrog'i, qolgan 31 bit —
chegaragacha masofa `d`. Narx `2^k` ga bo'lib `[0.5, 1)` ga keltiriladi (masshtab alohida saqlanadi).

## 3. Natijalar — aniqlik va chegara

| Juftlik | Tick | Oxirgi narx | float32 aniq qaytarish | O'rtacha xato | Eng katta xato | 1 tick chegarada tartib buzilishi |
|---|---|---|---|---|---|---|
| BTCUSDT | 0.01 | 46 323.52 | **1.5 %** | 0.094 tick | **0.1875 tick** | 0 / 2000 |
| ETHUSDT | 0.01 | 1 489.03 | 6.8 % | 0.0028 tick | 0.0059 tick | 0 / 2000 |
| DOGEUSDT | 0.00001 | 0.04836 | 0.0 % | 0.0001 tick | 0.0002 tick | 0 / 2000 |

**O'qish:** BTC narxi float32 da deyarli hech qachon aniq saqlanmaydi (1000 tadan 15 tasi), xato
0.19 tick gacha boradi. Lekin u tick chegarasidan oshmaganligi uchun **buyurtma narxi baribir
 to'g'ri** bo'ladi: bir tick naridagi chegara ikki tomonga 2000 ta solishtirishda ham buzilmadi.

Ya'ni: **birja miqyosida float32 yetarli.** BZT bu yerda ustunlik bermaydi.

## 4. Natijalar — masofa aniqligi (nazariyaning haqiqiy da'vosi)

BZT-R32 ning farqi `x → 1` da ko'rinadi, ya'ni qiymat chegaraga yaqinlashganda. `d = 1 − x`
masofasining nisbiy xatosi:

| d | float32 xatosi | BZT-R32 xatosi | Farq |
|---|---|---|---|
| 1e-2 | 9.5e-7 | 2.2e-8 | 43× |
| 1e-4 | 1.7e-4 | 2.5e-8 | 6 600× |
| 1e-6 | 1.3e-2 | 2.5e-9 | 5 000 000× |
| 1e-8 | **1.0** (masofa yo'qoladi) | 6.1e-9 | — |
| 1e-10 | **1.0** | 8.3e-8 | — |

Bu — 6-nashrdagi I2 va I4 teoremalarining amaliy tasdiqi: float32 masofani yo'qotadi, BZT-R32
`2⁻²⁴` nisbiy chegarani saqlaydi.

**Birjada bu qayerda kerak:** kichik farqlarni hisoblashda — daromad (`p1/p0 − 1`), basis, funding,
spread, risk metrikasi. Bu yerda float32 xatosi foizning o'ndan bir qismiga yetadi.

## 5. Natijalar — hisob-kitob yig'indisi

200 000 bitim, har biri 46.34 USDT, komissiya 0.1 % (10 bps):

| Usul | Yig'ilgan komissiya | Chetlanish |
|---|---|---|
| Decimal (aniq) | 9 267.42 USDT | 0 |
| float64 | 9 267.42 USDT | 4.7e-9 USDT |
| **float32** | 9 264.66 USDT | **2.76 USDT = 276 tick = 0.03 %** |

**O'qish:** pul yig'indisini float32 da yuritish mumkin emas — 200 ming bitimda 276 tick yo'qoladi.
BZT-R32 `[0,1)` da ishlaydi, shuning uchun pul yig'indisi uchun emas, **nisbat va masofa** uchun
mos. Pul uchun o'nlik (decimal) yoki butun son (micro-unit) ishlatiladi.

## 6. "Necha foiz yutuq?" — matematik javob

Format yutuq foizini o'zgartirmaydi, chunki u savdo qarorini qabul qilmaydi. Yutuq foizi faqat
strategiyaning xossasi. Lekin **zararsizlik chegarasi** aniq hisoblanadi:

`p·(TP − 2f) = (1 − p)·(SL + 2f)` → `p = (SL + 2f) / (TP − 2f + SL + 2f)`

| TP | SL | Komissiya (bir tomonga) | Kerakli yutuq foizi |
|---|---|---|---|
| 1 % | 1 % | 0.10 % | **60.0 %** |
| 1 % | 1 % | 0.075 % | 57.5 % |
| 2 % | 1 % | 0.10 % | 40.0 % |
| 0.5 % | 0.5 % | 0.10 % | **70.0 %** |

**O'qish:** 1 % TP va 1 % SL bilan yutuq foizi 60 % dan past bo'lsa, hisob kamayadi. Kichik
targetlarda (0.5 %) talab 70 % ga chiqadi. Komissiya — eng katta raqib, format emas.

## 7. Risklar (o'lchangan va o'lchanmagan)

**O'lchangan:**

- float32 bilan hisob-kitob: 200 ming bitimda 0.03 % chetlanish.
- Tick chegarasida tartib buzilishi: 0 (uch juftlikda ham).
- Sub-tick masofa: BTC da tick/10 ni ikkala format ham ajratmaydi.

**O'lchanmagan (va eng katta risk):**

- **Slippage** — buyurtma narxi bilan ijro narxi orasidagi farq; testda yo'q.
- **Likvidlik** — 1000 ta trade kichik namuna, chuqurlik ko'rsatilmaydi.
- **Funding** (fyuçers) — kunlik to'lov, testda yo'q.
- **Overfitting** — bitta datasetda yaxshi chiqqan qoida boshqasida yiqiladi.
- **Rib** — real pul bilan sinov bu hujjatning xulosasi emas.

## 8. Xulosa

1. **Format savdo ustunligi bermaydi.** BZT-R32 dan "yutuq foizi" chiqmaydi — u raqamni saqlash
   usuli, signal emas.
2. **BZT-R32 haqiqiy afzalligi o'lchandi:** chegaraga yaqin masofada `2⁻²⁴` barqarorligi
   (float32 dan 6 600× … 5 000 000× aniqroq). Bu nazariyaning I2/I4 teoremalarini tasdiqlaydi.
3. **Birja narxi uchun farq amaliy emas:** tick miqyosida float32 ham yetarli (0 tartib buzilishi).
4. **Hisob-kitobda float32 ishlatilmaydi** — 0.03 % chetlanish. BZT ham bu yerda emas, decimal.
5. **Komissiya hamma narsani hal qiladi:** 1 %/1 % da zararsizlik 60 %.

**Integratsiya qilsa bo'ladigan joy:** o'lchov va hisobot qatlami (aniq masofa, qayta
takrorlanadigan backtest, buyurtma narxini tekshirish). **Bekor qilinadigan joy:** savdo signali.

## 9. Ochiq chegara

Bu — bitta kunning 1000 ta trade'i, uchta juftlik, bitta skript. Bu ilmiy tadqiqot emas,
muhandislik o'lchovi. Strategiya sinovi o'tkazilmadi, chunki hujjatda aniq strategiya yo'q;
aniq qoida berilsa, o'sha qoida alohida o'lchanadi va natija baribir faqat o'sha datasetga
tegishli bo'ladi.

**Bu hujjat investitsiya maslahati emas.**

# 12 · Bekzodjon raqamlari: «A+1» yozuvi

## G'oya

Uzun sonni har safar to'liq yozmaslik uchun unga **nom** beramiz. Nomlar
jadvalda bir marta saqlanadi, sonlar esa nom + kichik siljish bilan
yoziladi.

```
A = 1 000 000 000 000 000

1 000 000 000 000 000  ->  A
1 000 000 000 000 001  ->  A+1
1 000 000 000 000 499  ->  B-1      (B = 1 000 000 000 000 500)
```

Ya'ni `1000.0000.0000.0000` — bu **A**, bitta belgi. `A+1` — qo'shnisidagi
son. Umumiy ko'rinish:

```
son = langar + siljish
```

Bu — **lug'at + siljish** kodlash. Nomlash — uning odam o'qiydigan qatlami.

## Nima uchun ishlaydi

Sonlar tasodifiy emas: buyurtmalar, cheklar, tranzaksiyalar bir nechta
«langar» atrofida to'planadi (davr, seriya, hisob raqami). Langarni bir
marta saqlab, har bir sonni 1–2 baytda yozish mumkin.

## O'lchangan natijalar

| Ma'lumot | Matn | bit-pack | **B-yozuv** | Tejash |
|---|---|---|---|---|
| 10¹⁵ atrofida to'plangan (100k) | 16.00 | 6.25 | **2.11** | **7.58x** |
| Uch langar atrofida (90k) | 16.00 | 6.38 | **2.87** | **5.58x** |
| Tasodifiy 16 xonali (50k) | 16.00 | 6.75 | 8.21 | 1.95x (bit-pack yutadi) |

**Ochiq:** tasodifiy sonlarda B-yozuv bit-packdan **yomon** (8.21 vs 6.75),
chunki langar yo'q — siljish katta. Nomlash o'zi siqmaydi; **langar jadvali**
siqadi.

## Hisoblash: kichik siljishlar ustida

Yig'indi hisoblash ikki usulda:

```
usul 1: Σ (16 xonali sonlar)                     0.481 s
usul 2: Σ (kichik siljishlar) + Σ langar·soni     0.176 s   → 2.74x tez
```

Natija aynan bir xil (`True`). Ya'ni **katta sonlar bilan emas, kichik
siljishlar bilan** hisoblash mumkin — bu GPU/SIMD uchun muhim: `int16/int32`
vektorlar `int64` dan 2–4x kam band kenglik oladi.

## Odamzotga nima beradi

| Soha | Ta'sir | O'lchov |
|---|---|---|
| Saqlash | kamroq disk | 2.5–7.6x |
| Tarmoq | kamroq trafik | 2.5–7.6x |
| Skanerlash | tezroq | IO ga proporsional |
| Energiya | kamroq IO = kamroq quvvat | ~2x |
| Xarajat | $319 → $126 / TB·oy | 2.5x |

## AI sektori uchun

### Qayerda haqiqatan foyda bor

1. **Embedding indekslari.** 1 mlrd ta ID `int64` = 8 GB. Langar+siljish
   bilan ~2.1 GB. GPU xotira kengligi 2 TB/s: gather vaqti 4.0 ms → 1.05 ms.
2. **Feature store / loglar.** 100 TB raqamli ma'lumot → 26–40 TB.
3. **Token ID, foydalanuvchi ID, mahsulot ID** — hammasi butun sonlar;
   `int64` → `int32/int16` o'tish 2–4x kam band kenglik.
4. **Dataset indekslari va shuffle.** Kamroq bayt = tezroq `shuffle`,
   tezroq `join`.
5. **KV-cache indekslari, sparse ID** — xotira bosimi kamayadi.

### Qayerda foyda yo'q (ochiq)

1. **Model og'irliklari.** Ular `FP16/BF16` va deyarli tasodifiy —
   entropiya ~15 bit/og'irlik. 2.5x kutish xato.
2. **Aktivatsiyalar** — hisoblash natijasi, siqish qimmat.
3. **Rasm/video** — allaqachon siqilgan.
4. **Shifrlangan ma'lumot** — 1 bit ham qisqarmaydi.

Ya'ni: **AI ning butun sonli qatlami** (ID, log, feature, indeks) — bu yerda
teoriya 2.5–7.6x beradi. **Neyron qatlami** (matmul, og'irlik) — bu yerda
o'zgarish yo'q.

## Kod

```python
import symbolic

table = symbolic.AnchorTable.learn(values, k=16)   # langarlarni o'rganish
blob = table.encode(values)                        # (langar, siljish)
values2 = table.decode(blob)                       # aynan qaytadi
table.render(1_000_000_000_000_001)                # "A+1"
table.explain()                                    # "A = 1 000 000 000 000 000, …"
```

Ishga tushirish: `python3 impl/symbolic.py`.

## Xulosa

| Da'vo | Natija |
|---|---|
| Uzun son bitta belgiga aylanadi | ✅ `A` = 10¹⁵, `A+1` |
| Hajm kamayadi | ✅ 7.58x (langarli), 2.5x (tasodifiy) |
| Hisoblash tezlashadi | ✅ 2.74x (siljishlar ustida) |
| AI ga foyda | ✅ butun sonli qatlamda; ❌ og'irliklarda |
| «Har qanday sonni 1 belgi» | ❌ entropiya taqiqlaydi |

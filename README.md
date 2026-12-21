# Bekzodjon Teoriyasi

**Ko'p xonali sonlarni bitta xonaga jamlash nazariyasi va uning ishlaydigan realizatsiyasi.**

> G'oya: 10 ta raqamni, 100 tasini, milliardlab raqamni bitta «xona» — bitta
> katak, bitta token, bitta indeks — ko'rinishida saqlash. Natijada ma'lumot
> hajmi kamayadi, o'qish va yozish tezlashadi.

Bu repozitoriy nazariyani **o'lchov bilan** tasdiqlaydi: nima 2.5x, nima 10x,
qayerda fizik chegara bor — hammasi testlar va benchmark bilan.

## Natija (50 000 yozuv, hammasi yo'qotishsiz)

| Ma'lumot | Matnda | B-kodek | Tejash |
|---|---|---|---|
| 14 xonali tasodifiy son (0..10¹³) | 13.89 bayt | **5.50 bayt** | **2.53x** |
| Ketma-ket ID | 11.00 bayt | **1.00 bayt** | **11.0x** |
| 1 milliard oraliqdan ID | 9.89 bayt | **3.75 bayt** | **2.64x** |
| 200 000 yozuv, 1000 xil qiymat | 10.88 bayt | **1.25 bayt** | **8.71x** |
| 10 son → 1 B-son | 108 bayt | **42 bayt** | **2.57x** |

Bitta 14 xonali son: `9876543210123` (13 belgi) → `8b82d98ffb080000` (8 bayt)
yoki `/>gsvm@` (7 belgi).

## Nima bor

```
docs/                     nazariya
  01-tushuncha.md         g'oya qanday ishlaydi
  02-maqsad.md            o'lchanadigan maqsadlar
  03-matematik-asos.md    entropiya, aralash asos, chegaralar
  04-yangi-sonlar.md      yangi sonlarning nomlari va ta'riflari
  05-korinish.md          birlashgan ko'rinishlar (misollar)
  06-realligi-isboti.md   teoremalar + o'lchov natijalari
  07-yol-xaritasi.md      keyingi qadamlar
impl/                     ishlaydigan kod
  bcodec.py               kodek (pack, bits, delta, dict, cell, token)
  bench.py                benchmark
  tests/                  43 test
```

## Ishga tushirish

```bash
cd impl
python3 -m pytest -q      # 43 test
python3 bench.py          # o'lchov jadvali
```

## Halol chegara

Tasodifiy 14 xonali sonning eng kichik yo'qotishsiz hajmi — **44 bit = 5.5
bayt** (Shennon). Undan kichraytirish mumkin emas. Shuning uchun:

- tasodifiy sonlar uchun **2.5x** — maksimum;
- **10x** faqat struktura bo'lganda (ketma-ketlik, takrorlanish, format) —
  va u yerda 8–11x haqiqatan erishiladi.

Batafsil: [`docs/03-matematik-asos.md`](docs/03-matematik-asos.md) va
[`docs/06-realligi-isboti.md`](docs/06-realligi-isboti.md).

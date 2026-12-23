# 02 · Maqsad

## Asosiy maqsad

Ko'p xonali sonlarni **bitta xonaga** jamlab, ma'lumot hajmini kamaytirish va
shu hisobiga ishlash tezligini oshirish — **kamida 2.5x, struktura bo'lsa
10x**.

## O'lchanadigan maqsadlar

| # | Maqsad | O'lchov | Holat |
|---|---|---|---|
| M1 | Ixtiyoriy 14 xonali sonni yo'qotishsiz 2.5x kichraytirish | bayt/yozuv | ✅ 13.89 → 5.50 (2.53x) |
| M2 | Ketma-ket ID larda 10x | bayt/yozuv | ✅ 11.00 → 1.00 (11.0x) |
| M3 | 1 milliard oraliqdan ID larda 2.5x | bayt/yozuv | ✅ 9.89 → 3.75 (2.64x) |
| M4 | Takrorlanuvchi to'plamda 8x | bayt/yozuv | ✅ 10.88 → 1.25 (8.71x) |
| M5 | 10 son → 1 B-son, teskarisi aniq | round-trip | ✅ 43 test |
| M6 | Kodlash tezligi ≥ 1 mln son/s (Python) | son/s | ✅ 1.1–7.1 mln/s |
| M7 | O'lchov entropiya chegarasidan ±5% | bit/yozuv | ✅ 44.0 bit (chegara 43.2) |

## Cheklovlar (buzilmasligi shart)

1. **Yo'qotishsizlik.** Har bir kodlashdan keyin ma'lumot aynan qaytishi shart.
   Testlar buni tekshiradi (`impl/tests/test_bcodec.py`).
2. **Determinizm.** Bir xil kirish → bir xil chiqish. Tasodifiylik yo'q.
3. **Chiziqlilik.** Kodlash `O(n)`, xotira `O(1)` (oqim bo'yicha).
4. **Faqat butun sonlar.** Float ishlatilmaydi — moliyaviy ma'lumotda xato
   bo'lmasligi uchun (CryptoPrince qoidasi: mikro-birliklar).
5. **Portativlik.** Sof Python (Termux/Android da ham ishlaydi), keyin C.

## Maqsad emas (ochiq ro'yxat)

- ❌ Tasodifiy 14 xonali sonni 1 baytga sig'dirish — **imkonsiz** (Shennon).
- ❌ Ma'lumotni «yo'q qilib» qayta tiklash — bu siqish emas, bu yo'qotish.
- ❌ Universal «hamma narsani 10x» — 10x faqat strukturada.

## Muvaffaqiyat mezoni

Nazariya **muvaffaqiyatli** hisoblanadi, agar:

1. yuqoridagi M1–M7 bajarilsa;
2. real tizimda (CryptoPrince: buyurtma raqamlari, tranzaksiya hash lari,
   cheklar) o'lchangan tejash ≥ 2x bo'lsa;
3. kodlash/dekodlash API javob vaqtini oshirmasa (≤ 5%).

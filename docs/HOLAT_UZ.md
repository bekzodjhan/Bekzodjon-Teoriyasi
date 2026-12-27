# Bekzodjon Teoriyasi: holat, isbotlar va strategiya

**Muallif:** Bekzodjon · 2026-12-27 · [English](STATUS_EN.md)

## 1. Nima qilindi

| Ish | Natija |
|---|---|
| Ikki ochiq repo tekshirildi | [to'liq hisobot](HISOBOT_2026-12-27.md) |
| Xatolar tuzatildi | native xotira hisobi, chekka kirishlar, pytest nomlari, LICENSE, konteyner CRC32 va NaN |
| BZT-P kodeki | [README](../bztp/README.md) |
| Tajriba 1: tezlikdan bashorat | [natija](../bztp/VPREDICT.md): mezon bajarilmadi (0 %, +9.2 %, +10.7 %) |
| Tajriba 2: KV-kesh | **o'tkazilmadi**: GPT-2 modelini yuklab olish bu muhitda yopiq |

## 2. Isbotlar va ularning chegarasi

**T1. BZT-P xato chegarasi.** Qadam `h = 2·eb·(1 − 2^-20)`, `s = round((x − b)/h)`.
Kodlovchi har bir chekli qiymat uchun `|b + s·h − x| ≤ eb` ekanini hisoblab tekshiradi.
Shart bajarilmasa, blok bit-aniq saqlanadi. Dekodlovchi aynan shu `b + s·h` ifodasini hisoblaydi.
Demak bir xil IEEE-754 muhitida chegara saqlanadi.

**T2. Yo'qotishsizlik.** 64-bitli butun sonlarda farq olish modul 2^64 bo'yicha teskarilanadi:
yig'indi olish dastlabki bitlarni aynan qaytaradi.

**T3. Tezlikdan bashorat.** `r = q − I(w)` saqlanadi (w — dekodlangan tezlik), dekodlovchi `q = r + I(w)` ni tiklaydi.
`I(w)` ikkala tomonda bir xil hisoblansa, `q` aniq tiklanadi. Cheklov: bu yerda T1 dagi
zaxira yo'li yo'q; chegara sinov skriptida har faylda tekshirilgan.

`docs/en/MATH_CORE_en.md` dagi I1–I12 teoremalari bu tekshiruvda qayta isbotlanmagan.

## 3. G'oyalar holati

| G'oya | Holat |
|---|---|
| Bit-packing, aralash asosli sanoq, «A+1» | ishlaydi, ilgaridan ma'lum |
| BZT-2L | o'lchangan, lekin BZT-P va SZ3 kuchliroq |
| BZT-P | o'lchangan, ma'lum usullar birikmasi |
| BZT-R32 chegara aniqligi | o'lchangan; yangiligi isbotlanmagan |
| Bekzodjon chegarasi | o'lchangan; asosi klassik χ² yaqinlashuvi |
| Tezlikdan bashorat | qisman yutuq, mezon bajarilmagan |
| «Halqalar — kvant o'lchov daraxti» | o'xshatish, natija emas |
| Ko'p sonni bitta son o'rniga sig'dirish | ixtiyoriy ma'lumot uchun mumkin emas |

## 4. Strategiya: keyingi qadamlar

**Qoida.** Mezon sinovdan oldin yoziladi. Raqib eng kuchlisi bo'ladi. Yutqazish ham yoziladi.

1. **KV-kesh (Tajriba 2).** Mezon: bir xil haqiqiy bayt hisobida (eksponent va sarlavha bilan)
   perplexity va top-1 KIVI yoki KVQuant dan yomon bo'lmasin. **Tenglik ham yutuq** deb
   qabul qilinadi; bu qaror sinovdan oldin qilindi. Tenglik chegarasi: top-1 farqi ≤ 0.5 punkt,
   perplexity nisbati ≤ 1.01. Tenglik yangilik degani emas.
   Kerak: GPT-2 og'irliklari bor kompyuter. Mavjud kod: QDI `experiments/kv_squeeze`.
   KIVI va KVQuant amalga oshirishlari hali repoda yo'q.
2. **Siqish.** BZT-P ni ko'rilmagan katta ma'lumotda sinash (SDRBench, server metrikalari).
3. **GPS.** Ochiq GNSS yozuvlarida pozitsiya va ishonchli xato chegarasi. Xatosiz GPS maqsad emas.

## 5. Takrorlash

```bash
pip install numpy zfpy zstandard h5py hdf5plugin brotli pytest
python3 -m pytest
python3 bztp/bench.py
python3 bztp/bench_vpredict.py
```

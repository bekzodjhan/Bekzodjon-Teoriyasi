# Arxiv: yutqazishlar va saboqlar / Archive of losses and lessons

**Bekzodjon** · MIT. Yangi yozuv oxiriga qo'shiladi; eski yozuv o'chirilmaydi.

| # | Sinaldi / Tried | Raqib / Rival | Natija / Result | Sabab / Cause | Qaytarmaslik / Do not repeat |
|---|---|---|---|---|---|
| 1 | BZT-2L | farq + LZMA; SZ3, BZT-P | yutqazdi / lost | **o'lchangan:** qo'shni qiymatlar farqini ishlatgan usul ancha kichik fayl berdi | bashoratsiz ikki qatlamli kvantlash |
| 2 | BZT-P, tol=1e-6 | SZ3 | 7.80 vs 9.41 | **gipoteza:** SZ3 interpolyatsion bashorati kuchliroq; tekshirilmagan | farq tartibini 3 dan oshirish (8 va 12 hech narsa bermadi) |
| 3 | BZT-P tezligi | ZFP | ZFP ancha tez | **gipoteza:** ZFP native kod, BZT-P Python/NumPy | tezlikni Python prototipida da'vo qilish |
| 4 | Tezlikdan bashorat | SZ3, BZT-P | mezon bajarilmadi: 0 %, +9.2 %, +10.7 % | **gipoteza:** yirik xatoda tezlik aniqligi foyda bermaydi; Parker'da SZ3 kuchliroq | shu bashoratning o'zini o'zgartirmasdan qayta sinash |
| 5 | 8.125-bit mikro-float KV (QDI v0.30) | int8 | tenglik, yutuq yo'q | **o'lchangan:** eksponent ham bayt egallaydi | eksponentni hisobga kiritmaslik |

## Keyingi g'oyalar / Next ideas (sinalmagan / untested)

- #2 uchun: interpolyatsion bashorat, avval SZ3 usulini o'qib.
- #3 uchun: BZT-P yadrosini C da yozish va qayta o'lchash.
- #4 uchun: orbita dinamikasidan (tortishish modeli) bashorat; avval adabiyot qidiruvi.

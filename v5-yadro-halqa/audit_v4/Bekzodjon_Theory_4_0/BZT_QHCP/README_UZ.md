# BZT-QHCP 1.0 — kvant/HPC uchun klassik xabar konverti

Men bu modulni mavjud QR tizimini almashtirish uchun emas, balki superkompyuter,
klaster, simulyator va kvant qurilmaning **klassik boshqaruv/so‘rov-javob kanali**
uchun qo‘shdim.

## Nima kafolatlanadi
- Xabar baytlari aynan saqlanadi; siqish yoqilmagan bo‘lsa, payload o‘zgarmaydi.
- Magic, versiya, xabar turi, ketma-ketlik raqami va uzunlik tekshiriladi.
- CRC32 tasodifiy uzatish xatolarini aniqlaydi.
- SHA-256 payload yaxlitligini mustaqil tekshiradi.
- Noto‘g‘ri, kesilgan yoki limitdan katta xabar rad etiladi.
- JSON so‘rov/javoblar kanonik UTF-8 ko‘rinishda yuboriladi.

## Muhim chegaralar
Bu modul kvant kanal emas, kvant ustunligi emas va fizik xatosiz uzatishni kafolatlamaydi.
U klassik transport qatlamiga qo‘yiladigan framing/integrity qatlamidir. TCP/MPI/TLS
o‘rnini bosmaydi. CRC va SHA xatoni tuzatmaydi; faqat aniqlaydi. Tuzatish kerak bo‘lsa,
transportda retransmission yoki alohida ECC qo‘llanadi.

## Ishga tushirish
```bash
python -m unittest discover -s tests -v
```

Men benchmark va natijalarni apparat, tarmoq, transport, payload va takrorlar bilan
alohida qayd etaman. “Xatosiz” degan da’voni faqat tekshiruvlar doirasida ishlataman.

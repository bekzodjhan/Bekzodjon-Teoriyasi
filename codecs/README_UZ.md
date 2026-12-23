# Kodeklar — muallifning izohi

Bu papkadagi uchta modul alohida, tekshiriladigan qismlarga ajratilgan. Har birining domeni
qat'iy, va hech biri umumiy siqish algoritmi deb da'vo qilinmaydi.

## BZT core 1.0 — bzt30.py va bztl.py

Men BZT-30 va BZT-L ni alohida, tekshiriladigan modullarga ajratdim.

- `bzt30.py`: faqat 10,000,000,000 dan 10,999,999,999 gacha bo‘lgan butun sonlar; 30-bit payload, format sarlavhasi, element soni va CRC32.
- `bztl.py`: faqat finite IEEE-754 binary64 qiymatlari [0.5, 1); BZT-L ning oldingi noaniq 5-baytli sarlavhasi o‘rniga versiyalangan format, 64-bit element soni va qat’iy uzunlik tekshiruvi.

Men ushbu codec'larni umumiy ma’lumot siqish algoritmi deb da’vo qilmayman. Ularning domeni qat’iy. Test:
`python3 -m unittest discover -s codecs -v`

## BZT-QHCP 1.0 — bzt_qhcp.py

Men bu modulni mavjud QR tizimini almashtirish uchun emas, balki superkompyuter,
klaster, simulyator va kvant qurilmaning **klassik boshqaruv/so‘rov-javob kanali**
uchun qo‘shdim.

### Nima kafolatlanadi
- Xabar baytlari aynan saqlanadi; siqish yoqilmagan bo‘lsa, payload o‘zgarmaydi.
- Magic, versiya, xabar turi, ketma-ketlik raqami va uzunlik tekshiriladi.
- CRC32 tasodifiy uzatish xatolarini aniqlaydi.
- SHA-256 payload yaxlitligini mustaqil tekshiradi.
- Noto‘g‘ri, kesilgan yoki limitdan katta xabar rad etiladi.
- JSON so‘rov/javoblar kanonik UTF-8 ko‘rinishda yuboriladi.

### Muhim chegaralar
Bu modul kvant kanal emas, kvant ustunligi emas va fizik xatosiz uzatishni kafolatlamaydi.
U klassik transport qatlamiga qo‘yiladigan framing/integrity qatlamidir. TCP/MPI/TLS
o‘rnini bosmaydi. CRC va SHA xatoni tuzatmaydi; faqat aniqlaydi. Tuzatish kerak bo‘lsa,
transportda retransmission yoki alohida ECC qo‘llanadi.

### Ishga tushirish
```bash
python3 -m unittest discover -s codecs -v
```

Men benchmark va natijalarni apparat, tarmoq, transport, payload va takrorlar bilan
alohida qayd etaman. “Xatosiz” degan da’voni faqat tekshiruvlar doirasida ishlataman.

---

Inglizcha qisqa tavsif va jadval: [`README.md`](README.md).

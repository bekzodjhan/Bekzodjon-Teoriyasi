# BZT core 1.0

Men BZT-30 va BZT-L ni alohida, tekshiriladigan modullarga ajratdim.

- `bzt30.py`: faqat 10,000,000,000 dan 10,999,999,999 gacha bo‘lgan butun sonlar; 30-bit payload, format sarlavhasi, element soni va CRC32.
- `bztl.py`: faqat finite IEEE-754 binary64 qiymatlari [0.5, 1); BZT-L ning oldingi noaniq 5-baytli sarlavhasi o‘rniga versiyalangan format, 64-bit element soni va qat’iy uzunlik tekshiruvi.

Men ushbu codec'larni umumiy ma’lumot siqish algoritmi deb da’vo qilmayman. Ularning domeni qat’iy. Test:
`python -m unittest discover -s tests -v`

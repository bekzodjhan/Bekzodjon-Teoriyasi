# Bekzodjon Theory 4.0 — qayta ishlangan tadqiqot to‘plami

Men ushbu to‘plamda yuklangan ZIP'lardagi mavjud ishlarni saqladim, topilgan xatolarni tuzatdim va yangi, alohida klassik xabar konverti qatlamini qo‘shdim. Yuklangan asl ZIP va Python fayllarini baytma-bayt `original_archives/` ichida saqladim. Tuzatilgan nusxalar `source_archive_review/` ichida. Yangi modullar `core/` va `BZT_QHCP/` ichida.

## Men belgilagan arxitektura

1. **BZT-30** — tor, qat’iy butun-son diapazonida lossless 30-bit packing.
2. **BZT-L** — faqat binary64 `[0.5, 1)` oralig‘ida lossless kodlash.
3. **BZT-32** — avvalgi prototip; hozircha umumiy codec sifatida tasdiqlanmagan.
4. **BHK** — mavjud dumaloq optik kod prototipi; men QR standartini almashtirmadim.
5. **BZT-GNS** — 12-lik katta butun son arifmetikasi va vizual tarmoq ifodasi.
6. **BZT-QHCP** — superkompyuter, simulyator va kvant qurilma bilan klassik so‘rov-javob almashish uchun xabar framing/integrity qatlami.

## Kvant va superkompyuter bilan ishlash bo‘yicha muhim farq

Men QR yoki odamlar ishlatadigan mavjud tizimlarni o‘zgartirmadim. BHK optik kod sifatida alohida qoldi. BZT-QHCP esa klassik baytlar orqali so‘rov/javobni tartiblash, xabarni tekshirish, ketma-ketlik raqamini saqlash va buzilgan/kesilgan xabarni rad etish uchun mo‘ljallangan.

Kvant protsessorlar odatda klassik boshqaruv kompyuteri orqali buyruq va natijalarni oladi. Shu sababli bu modul **kvant aloqa kanali yoki kvant protokoli emas**; u klassik interfeysga qo‘yiladigan framing va integrity qatlamidir. Men apparatga xos adapter, autentifikatsiya, TLS/MPI transporti va qurilma API'sini keyingi alohida qatlam sifatida ko‘raman.

## Men nimalarni tuzatdim

- Ikki HPC C++ nusxasidagi kompilyatsiyani buzuvchi `\n` belgisi olib tashlandi.
- BHK dog‘ sinovida hech qachon rost bo‘lmaydigan `.0` ehtimollik sharti tuzatildi.
- BHK dekoderiga rasm o‘lchami/turi, kontur, ring count, ECC, method index, payload length va decompression limit tekshiruvlari qo‘shildi.
- BZT-L eski noaniq header formati o‘rniga versiyalangan header, 64-bit element soni, domain/length validation bilan qayta yozildi.
- BZT-GNS raqamlar ro‘yxatidagi bo‘sh, noto‘g‘ri va bool qiymatlarni qat’iy rad etadi.
- BZT-30 va BZT-L uchun mustaqil modullar, format sarlavhasi va testlar yaratildi.
- BZT-QHCP CRC32 va SHA-256 orqali xabar yaxlitligini tekshiradi.

## Testlarni ishga tushirish

```bash
python -m unittest discover -s core/tests -v
python -m unittest discover -s BZT_QHCP/tests -v
python source_archive_review/BZT_GNS_v0_1_Research_Package/BZT_GNS_v0_1/bzt_gns.py test
```

BHK uchun:
```bash
pip install -r requirements-bhk.txt
python -m py_compile source_archive_review/BHK_kod_va_sinovlar/bhk.py
```

HPC C++:
```bash
g++ -O3 -std=c++17 -fopenmp source_archive_review/BZT_Complete_Research_HPC_AI_Package/BZT_Complete_Research_Package/src/bzt_hpc.cpp -o bzt_hpc
./bzt_hpc 1000000 4 1048576
```

## Men tasdiqlamagan da’volar

Men hozircha BZT boshqa barcha siqish algoritmlaridan samaraliroq, kvant hisoblashni tezlashtiradi yoki xatosiz aloqa kafolatlaydi deb yozmadim. Buni faqat bir xil dataset, bir xil apparat, bir xil aniqlik, bir xil transport va raqib algoritmlar bilan takrorlanuvchi tajribalar tasdiqlashi mumkin.

BZT-30 ning nazariy payload tejalishi shu qat’iy diapazonda 32-bit saqlashga nisbatan 6.25%. Bu umumiy siqish ustunligi emas. BZT-L ham faqat ko‘rsatilgan float64 oralig‘iga tegishli.

Men natijani ilmiy jihatdan kuchli qilish uchun har bir da’voni test, kod, versiya va xom natija bilan bog‘lashni tanladim.

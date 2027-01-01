# v5 — «Yadro va halqa» (beshinchi nashr, 2026)

**Kitob:** [`out/Bekzodjon_Theory_5_nashr.pdf`](out/Bekzodjon_Theory_5_nashr.pdf) — 42 sahifa, o‘zbek tilida.

Bu papka nazariyaning beshinchi nashri: matn, kod, o‘lchovlar va tekshiruv
bitta joyda. To‘rtinchi nashr `audit_v4/` da o‘z holida saqlangan — solishtirish
uchun kerak bo‘ladi.

---

## 1. Beshinchi nashr nima bilan farq qiladi

**1. Yozuv ikki tomonlama bo‘ldi.** Qoldiq `d = min(x, 1 − x)` sifatida
o‘lchanadi: son qaysi chegaraga yaqin bo‘lsa, o‘sha tomondan. Buning uchun
qo‘shimcha bit kerak emas — float32 ning belgi biti `[0, 1)` da bo‘sh turadi va
u «tomon» bayrog‘iga aylandi.

**2. Chegara savoli yopildi.** 0.9, 0.99, 0.999 — bular chegara emas, tasodifiy
nuqtalar. Optimal chegara **0.5** va u isbotlangan (3-bob, I4).

**3. Da’volar tekshirildi.** O‘n da’vo rad etildi, uch hisoblash xatosi tan
olindi, o‘n bir savolga yozma javob berildi — [`docs/AUDIT_5_UZ.md`](docs/AUDIT_5_UZ.md).

## 2. Natijalar

### Isbotlangan (12 teorema)

| № | Teorema | Natija |
|---|---------|--------|
| I1 | Yagonalik | har bir son uchun (s, d) juftligi yagona |
| I2 | Qoldiq chegarasi | \|d̂ − d\| ≤ 2⁻²⁴·d, d ga bog‘liq emas |
| I3 | float32 qonuni | \|x̂ − x\| ≤ 2⁻²⁵, nisbiy xato 2⁻²⁵/d |
| I4 | Optimal chegara | halqa faqat d < 0.5 da yutadi, demak chegara 0.5 |
| I5 | Bepul aniqlik | qo‘shimcha bit talab qilinmaydi |
| I6 | Bit chegarasi | 10⁹ qiymat uchun ≥ 29.9 bit; 13 bit imkonsiz |
| I7 | Halqa birlashmasi | birlashtirish 2.32 bit yo‘qotadi |
| I8 | Tartib kaliti | K(x) monoton o‘sadi, 0.5 da sakrash yo‘q |
| I9 | Kalit aniqligi | kalit qoldiqni 2⁻⁶⁴ gacha ajratadi |
| I10 | Geometriya | biyektiv chizish entropiyani o‘zgartirmaydi |
| I11 | Aynan tiklash | d < 2⁻²⁹ bo‘lsa, BZT-R32 x ni xatosiz tiklaydi |
| I12 | Savdo teoremasi | fixed32 va BZT-R32 kesishishi d = 2⁻⁹ |

### O‘lchangan

| Bob | Nima | Asosiy raqam |
|-----|------|--------------|
| 6 | qoldiq xatosi | 10⁻⁷ da 1 024×–167 086 991× yutuq (7 o‘lchangan holat), 10⁻⁹ da float32 100% xato |
| 7 | besh format | maks. xato 0.20 → 5.9·10⁻⁸ |
| 8 | tartib | 32-bitli kalitda 0.31% tenglik, 64-bitlida 0.0035% |
| 9 | siqish | 4 bit + zlib 7.5–100×, tasodifiy baytlarda 1.0003× |
| 10 | tezlik | pack ≈3.0 Gqiymat/s, sodda variantdan ≈19× tez |
| 11 | BZT-F | global→blok: `ketma-ket` 2.50→1.26 MB (2.0×), `vaqt belgilari` 3.38→2.13 MB (1.6×); qolgan 3 to‘plamda blok kattaroq |

Barcha raqamlar [`out/results5.json`](out/results5.json) dan olinadi — kitob
matniga qo‘lda kiritilgan raqam yo‘q.

> **Tuzatish (2027-01-01).** Ikki qator `results5.json` ga mos kelmasdi.
>
> * **6-qator:** «3 481×» daraxtning hech yerida uchramaydi — `results5.json` da yo‘q.
>   O‘lchangan nisbatlar: grover 1 024×, nevro 15 729 264×, LHC 26 971 180×,
>   AI 167 086 991×; math/grav/DNA da qoldiq aynan 0. 3 481 na minimum, na maksimum,
>   na mediana — kuzatib bo‘lmaydigan son edi.
> * **11-qator:** «tekis 3.75 / blokli 1.26 / zlib 1.95 MB» — bu **uch xil to‘plam**
>   (`uniform 1e9` global, `ketma-ket` blok, `vaqt belgilari` zlib), bitta qatorga
>   qo‘shib yozilgan. Hech bir to‘plamda bu uchlik birga uchramaydi. To‘g‘ri
>   taqqoslama — bir to‘plam ichida global va blok: faqat 2 to‘plamda blok yutadi,
>   3 tasida blok **kattaroq**.

## 3. Papka tarkibi

```
v5-yadro-halqa/
  book5.py              kitobni quradi (ReportLab, 42 sahifa)
  out/
    Bekzodjon_Theory_5_nashr.pdf   tayyor PDF
    results5.json                  xom o‘lchov natijalari
    fig/*.png                      kitobdagi 8 rasm (300 dpi)
  core/ring.py          BZT-R32 kodek va tartib kalitlari
  core/frame.py         BZT-F: ixtiyoriy oraliq
  exp/run_all.py        barcha o‘lchovlar -> out/results5.json
  bench/pack_bench.cpp  packing va tasodifiy murojaat (C++/OpenMP)
  tests/test_core5.py   13 ta avtomatik test
  docs/AUDIT_5_UZ.md    audit: rad etilgan da’volar, tuzatilgan xatolar
  docs/OCHIQ_SAVOLLAR_UZ.md  11 savolga javob
  docs/PROTOKOL_5_UZ.md har bir jadval qanday olingani
  fonts/                IBM Plex (OFL) — kitob shriftlari
  audit_v4/             4-nashr arxivi (solishtirish uchun)
```

## 4. Ishga tushirish

```bash
python3 -m unittest discover -s tests -v   # 13 test
python3 exp/run_all.py                     # o‘lchovlar (~40 s)
python3 book5.py                           # PDF -> out/
```

C++ o‘lchovi:

```bash
g++ -O3 -march=native -std=c++17 -fopenmp bench/pack_bench.cpp -o bench/pack_bench
./bench/pack_bench 50000000 5 4
```

`exp/run_all.py` bu faylni o‘zi ham quradi; `g++` bo‘lmasa, bench qadami
`available: false` deb yoziladi va qolgan o‘lchovlar baribir bajariladi.

## 5. Formatning yadrosi

```python
def encode(x):                     # x, [0, 1) oraliqda
    side = 0 if x <= 0.5 else 1
    dist = x if side == 0 else 1.0 - x
    return (side << 31) | (f32_bits(dist) & 0x7FFFFFFF)

def decode(code):
    dist = bits_f32(code & 0x7FFFFFFF)
    return dist if not (code & 0x80000000) else 1.0 - dist
```

Pastki yarimda bu aynan float32. Yuqori yarimda esa xato 2⁻²⁴ dan oshmaydi.

## 6. Chegaralar — ochiq aytilgan

- Format `[0, 1)` (yoki `[0, 1]`) uchun. Manfiy sonlar uchun belgi biti yo‘q.
- Fayl hajmini kamaytirmaydi. Aniqlikni qayta taqsimlaydi.
- Yig‘iladigan xatoni kamaytiradi, lekin yo‘q qilmaydi (12-bob).
- Geometrik glif hisoblashni tezlashtirmaydi.
- Universal siqish yo‘q — buni axborot nazariyasi taqiqlaydi.

## 7. Keyingi qadam (6-nashr)

| № | Ish | Nima kerak |
|---|-----|------------|
| T1 | haqiqiy model og‘irliklarida tekshirish | `.pt`/`.safetensors` fayl |
| T2 | datchik yozuvlarida tekshirish | CSV/parquet ma’lumot |
| T7 | 1 TB hajmda o‘lchov | bir kecha vaqt |

## 8. Iqtibos

```bibtex
@book{xudoyberdiyev2026bzt5,
  author    = {Xudoyberdiyev, Bekzodjon Xamroqul o'g'li},
  title     = {Bekzodjon Theory: yadro va halqa},
  edition   = {5},
  year      = {2026},
  address   = {Toshkent},
  url       = {https://github.com/bekzodjhan/Bekzodjon-Teoriyasi}
}
```

# 6-nashr — jamlangan kitob va tekshiruvlar

Bu papka **oltinchi nashr** uchun. 1–5 nashrlarning hammasi bitta kitobga
jamlanadi, yonida esa tekshiruvlar to'plami turadi.

## Fayllar qayerga tushadi

| Papka | Fayl nomi | Nima |
|---|---|---|
| [`kitob/`](kitob/) | `Bekzodjon_Theory_6_nashr.pdf` | kitob (telefonda o'qish uchun) |
| [`tekshiruvlar/`](tekshiruvlar/) | `Tekshiruv_Bekzodjon_6_nashr.zip` | testlar, audit, protokol, xom natijalar |

Nom muhim emas — yuklagandan keyin tartibga solinadi. Lekin shu nom bilan
yuklasangiz, havolalar darhol ishlaydi.

## Qanday yuklanadi (telefondan ham bo'ladi)

1. https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/tree/main/v6-kitob/kitob
2. **Add file** → **Upload files**
3. PDF'ni sudrab tashlang (yoki *choose your files*)
4. Pastda **Commit changes**

Xuddi shu narsa `tekshiruvlar/` papkasi uchun.

## Qoidalar

- **25 MB** — brauzer orqali bitta faylning chegarasi. PDF 6 MB, ZIP 10 MB —
  ikkisi ham bemalol o'tadi. Kattaroq fayl kerak bo'lsa: release'ga qo'yiladi
  (u yerda 2 GB gacha).
- ZIP ichiga `results/dump*/`, `*.bin`, `hpc/build/` kabi katta dump'larni
  solmang — repoda `.gitignore` aynan shularni chiqarib tashlaydi.
- Har qayta yuklangan PDF git tarixida to'liq nusxa bo'lib qoladi, shuning
  uchun imkon qadar **yakuniy** variantni yuklang.

## Yuklagandan keyin

- `v6.0` release yaratiladi (`RELEASE_NOTES_6.md` tayyor matn), PDF va ZIP
  asset sifatida biriktiriladi;
- README'dagi «Nashrlar» jadvali va havolalar yangilanadi;
- `v6-kitob/README.md` shu fayllarni ko'rsatadigan qilib tuzatiladi.

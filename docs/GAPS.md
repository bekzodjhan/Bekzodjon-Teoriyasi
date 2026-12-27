# Kamchiliklar reyestri (2026-12-27 holatiga)

Bu fayl — keyingi ishlar uchun navbat. Har band: **nima buzuq → nimaga qimmatga tushadi →
keyingi qadam → qanday tekshiriladi**. Band yopilganda o'chirilmaydi, `done` deb belgilanadi,
sababi yoziladi.

Holat belgilari: `open` — tuzatilmagan, `done` — shu commitda yopilgan.

## O'lchov protokoli

| # | Kamchilik | Nima uchun muhim | Keyingi qadam | Tekshirish | Holat |
|---|---|---|---|---|---|
| G1 | `results/*.json` ning bir qismini `run_all` yozmaydi: `backend_envelope`, `container`, `multi_channel`, `omni_long`, `orbital_long` faqat qo'lda yurgiziladi | README jadvali JSON bilan mos (`render_tables --check`), lekin **JSON kod bilan mos emas** — kodda o'zgarish bo'lsa jadval eskiradi | bu modullarni `run_all` ning `--no-slow` / to'liq pog'onasiga qo'shish | `python3 -m bztx.run_all --write` dan keyin `git diff --stat bztx/results` bo'sh bo'lishi | open |
| G2 | Kutubxona versiyalari qotirilmagan (CI: `pip install numpy zfpy zstandard brotli ...`) | LZMA/brotli/zstd ning yangi versiyasi siqilgan o'lchamni o'zgartiradi — 20.09× → 19.7× jimgina | `requirements-ci.txt` bilan versiyalarni qotirish + `results/` da `lib_versions` maydoni | CI'da `pip freeze` diffi; `backend_envelope.json` da versiya hash'i | open |
| G3 | Hech bir jadvalda ishonch oralig'i yo'q: 30 kanal medianasi bitta son | 30 kanal — kichik tanlanma; per-kanal tarqoqlik ko'rinmaydi | har jadvalga min/max va bootstrap 95 % interval qo'shish | `render_tables` ustun qo'shadi; test oraliqni tekshiradi | open |
| G4 | `omni_long`, `orbital_long` raqamlari faqat bitta ketma-ketlikda | "10 yillik OMNI2" — 4 kanal, 1 davr | davrlarni (2015-2018 / 2019-2022 / 2023-2024) alohida o'lchash | yangi `results/omni_windows.json` | open |
| G5 | Raqiblar: ZFP, LZMA, zlib, brotli, zstd — lekin **SZ3** (ilmiy siqishda asosiy raqib) yo'q | "ZFP dan yaxshi" kuchli da'vo emas, SZ3 kuchliroq raqib | SZ3 ni `bztx/backends.py` ga qo'shish (`pip install pysz`) | `python3 -m bztx.backends` | open |
| G6 | Vaqt maydonlari hali 5 ta natija faylida (`adaptive`, `backends`, `block_search`, `orbital`, `vector`) — bitta mashina, Python reference | qayta o'lchashda diff shovqini; mashina farqi da'voga aralashadi | vaqtni alohida faylga chiqarish yoki `machine` maydoni qo'shish | `python3 -c "import json,glob;[print(f) for f in glob.glob('bztx/results/*.json') if 'ms' in open(f).read()]"` | open |

## Hujjatlar

| # | Kamchilik | Nima uchun muhim | Keyingi qadam | Tekshirish | Holat |
|---|---|---|---|---|---|
| G7 | 16 tilda README bor, lekin faqat `bztx/README.md`/`.uz.md` marker bilan renderlanadi | tarjimalardagi raqamlar jimgina eskiradi | tarjimalarda jadval o'rniga havola; yoki barchasini markerli qilish | test: har README'da `2.65`/`1.54` konteksti | open |
| G8 | `docs/en/BZT_X_FULL.md` ichida o'zbekcha ilova, `README.md` oxirida inglizcha paragraflar | o'quvchi qaysi tilni o'qiYOTGANINI bilmaydi | tilni ajratish yoki sarlavhada belgilash | ko'zdan kechirish | open |
| G9 | `tools/book/book.py`, `book3.py`, `experiments/exp.py` ishlamaydi (`cv2`, `reedsolo`, `bhk` yo'q) | PDF tarixini qayta yasab bo'lmaydi | `requirements-book.txt` + `bhk` ni almashtirish yoki arxivga ko'chirish | `python3 tools/book/book.py` | open (v0.31 da izohlandi) |
| G10 | `docs/en/*.pdf` qo'lda yasalgan, `scripts/` dagi manbadan CI'da qayta yasalmaydi | PDF bilan md ajralib ketadi | CI'da `make docs` + PDF hash tekshiruvi | `sha256sum docs/en/*.pdf` | open |

## Kod sifati

| # | Kamchilik | Nima uchun muhim | Keyingi qadam | Tekshirish | Holat |
|---|---|---|---|---|---|
| G11 | Ruff: 69 ta band qoldi (kitob/figura skriptlarida F401/F405/F841) | shovqin orasida haqiqiy xato ko'rinmaydi | `[tool.ruff]` da `tools/`, `v2-yadro-halqa/figures/` ni `per-file-ignores` ga qo'shish | `python3 -m ruff check .` | open |
| G12 | `bztx/render_tables.py` faqat 3 blokni biladi | yangi jadval qo'shilsa yana qo'lda yoziladi | bloklarni ro'yxatdan (registry) olish | test | open |
| G13 | `hpc/` C++ yadro faqat `make check` bilan tekshiriladi, fuzz yo'q | buzuq kirish oqimi = segfault | `experiments/robustness` uslubidagi mutatsiya testi | `make fuzz` | open |

## Nima uchun bu ro'yxat "kuchaytirish" degani

Har bir band oxirida **tekshirish** ustuni bor. Yangi algoritm yozganda birinchi savol shu
bo'ladi: u qaysi bandni yopadi va qaysi test buni isbotlaydi. Testsiz algoritm — bu yangi
da'vo, ya'ni yangi qarz.

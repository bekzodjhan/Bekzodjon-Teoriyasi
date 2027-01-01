# Kamchiliklar reyestri (2026-12-27 holatiga)

Bu fayl — keyingi ishlar uchun navbat. Har band: **nima buzuq → nimaga qimmatga tushadi →
keyingi qadam → qanday tekshiriladi**. Band yopilganda o'chirilmaydi, `done` deb belgilanadi,
sababi yoziladi.

Holat belgilari: `open` — tuzatilmagan, `done` — shu commitda yopilgan.

## O'lchov protokoli

| # | Kamchilik | Nima uchun muhim | Keyingi qadam | Tekshirish | Holat |
|---|---|---|---|---|---|
| G1 | `results/*.json` ning bir qismini `run_all` yozmaydi | README jadvali JSON bilan mos, lekin **JSON kod bilan mos emas** | bajarildi: `backend_envelope`, `container bench`, `omni_long`, `orbital_long`, `multi_channel`, `rejected`, `native --wrappers` `run_all` ning to'liq pog'onasida; `tests/test_protocol.py::test_every_results_file_has_a_producer_that_run_all_runs` har bir faylning yozuvchisi borligini va u `run_all` da borligini tekshiradi | `python3 -m pytest bztx/tests -q` | done |
| G2 | Kutubxona versiyalari qotirilmagan | yangi brotli/zfpy siqilgan o'lchamni jimgina o'zgartiradi | bajarildi: `requirements.txt` (qotirilgan), CI shu fayldan o'rnatadi, `backend_envelope.json` da `provenance.versions`; brotli/zstd/zfpy yo'q bo'lsa modul **ishlamaydi** (jimgina ustun tashlab ketmaydi) | `python3 -m pytest bztx/tests -k provenance` | done |
| G3 | Jadvalda tarqoqlik yo'q: 30 kanal medianasi bitta son | kichik tanlanma, per-kanal farq ko'rinmaydi | bajarildi: `per_backend` da `min/max/p10/p90/loo_min/loo_max` (order statistics — RNG yo'q), `paired` bloki kanal-bo'yicha juftlikning yutilish soni va aniq belgi testi bilan; jadvalga "wins, median (worst)" ustuni qo'shildi | `test_backend_envelope_records_versions_and_spread`, `test_audit_spread_is_deterministic` | done |
| G4 | OMNI2 bo'yicha 10 yillik oyna tafsiloti yo'q edi | "10 yil" quyosh sikli bo'ylab barqaror degan da'vo isbotsiz | `omni_long.py` endi faylni 2015–2018 / 2019–2022 / 2023–2024 oynalariga bo'lib o'lchaydi (bo'linish kalendar bilan tekshiriladi: 87 672 soatlik yozuv). `window_spread` har (kanal, tolerans) uchun | `python3 -m bztx.omni_long`, `docs`dagi `table:solar_windows` | done |
| G5 | Raqiblar faqat ZFP + umumiy kompressorlar | "ZFP dan yaxshi" da'vo emas | bajarildi: `docs/en/RIVALS.md` + `bztx/rivals.py` (SZ3 `pysz` bilan, ZFP, LZMA-9, BZT-2L, BZT-2LP; bir xil mutlaq xato chegarasi). Natija: BZT-2LP 1 % da SZ3 ni 25/30 kanalda yutadi (median 1.39×), 0.1 % da 13/30 | `python3 -m bztx.rivals`, `bztx/tests/test_rivals.py` | done |
| G6 | Vaqt maydonlari 6 ta natija faylida (`adaptive`, `backends`, `block_search`, `orbital`, `vector`, `native_wrappers`) | qayta o'lchashda diff shovqini | vaqtni `timings` blokiga ajratish yoki `machine` maydoni; o'lchangan hajm/ratio qismi barqaror | `python3 -c "import json,glob;[print(f) for f in glob.glob('bztx/results/*.json') if 'mb_s' in open(f).read()]"` | open |

## Hujjatlar

| # | Kamchilik | Nima uchun muhim | Keyingi qadam | Tekshirish | Holat |
|---|---|---|---|---|---|
| G7 | 16 tilda README bor, faqat bir nechtasi marker bilan renderlanadi | tarjimalardagi raqamlar jimgina eskiradi | bajarildi: `test_translated_readmes_do_not_carry_numbers_without_markers` tarjimalarda eskirgan konvert raqamlarini taqiqlaydi; `README.en.md` dagi 2.65× → 1.54× (30/30) tuzatildi; qolgan tarjimalar jadvalga havola qiladi | `python3 -m pytest bztx/tests -k translated` | done |
| G8 | `docs/en/BZT_X_FULL.md` ichida o'zbekcha ilova, `README.md` oxirida inglizcha paragraflar | o'quvchi qaysi tilni o'qiYOTGANINI bilmaydi | tilni ajratish yoki sarlavhada belgilash | ko'zdan kechirish | open |
| G9 | `tools/book/book.py`, `book3.py`, `experiments/exp.py` ishlamaydi (`cv2`, `reedsolo`, `bhk` yo'q) | PDF tarixini qayta yasab bo'lmaydi | `requirements-book.txt` + `bhk` ni almashtirish yoki arxivga ko'chirish | `python3 tools/book/book.py` | open (v0.31 da izohlandi) |
| G10 | `docs/en/*.pdf` qo'lda yasalgan, `scripts/` dagi manbadan CI'da qayta yasalmaydi | PDF bilan md ajralib ketadi | CI'da `make docs` + PDF hash tekshiruvi | `sha256sum docs/en/*.pdf` | open |

## Kod sifati

| # | Kamchilik | Nima uchun muhim | Keyingi qadam | Tekshirish | Holat |
|---|---|---|---|---|---|
| G11 | Ruff: `bztx/` toza, qolgan daraxtda 893 ta band (kitob/figura/eksperiment skriptlari) | shovqin orasida haqiqiy xato ko'rinmaydi | `ruff.toml` qo'shildi, darvoza **`bztx/`** ga cheklandi (CI + `verify.sh`); `bztx/` da 0 band. Qolgan daraxt — alohida ish, ataylab darvozadan tashqarida | `python3 -m ruff check bztx`, `python3 -m ruff check . --statistics` | bajarildi (qism) |
| G12 | `render_tables` faqat 3 blokni biladi | yangi jadval qo'shilsa qo'lda yoziladi | bajarildi: `TABLES` registry, 7 blok (`envelope`, `container`, `object`, `provenance`, `rejected`, `solar`, `long`); `--check` CI'da ishlaydi | `python3 -m bztx.render_tables --check` | done |
| G13 | `hpc/` C++ yadro faqat `make check` bilan tekshiriladi, fuzz yo'q | buzuq kirish oqimi = segfault | `experiments/robustness` uslubidagi mutatsiya testi | `make fuzz` | open |

## Bu auditda topilgan va yopilgan yangi bandlar

| # | Nima topildi | Nima qilindi | Tekshirish | Holat |
|---|---|---|---|---|
| G14 | `results/rejected.json` ning **yozuvchisi yo'q edi** va uning tayanch raqami (10.32×, blok 1024, 9 bit) 30 kanalning hech birida qaytmaydi — eski ma'lumot bo'lagidan qolgan | `bztx/rejected.py` yozildi: uchta rad javobi nomlangan kanalda (ISS.X, 1 %, LZMA-6) qayta o'lchanadi; README §4 jadvali endi JSON dan renderlanadi | `python3 -m bztx.rejected`, `render_tables --check` | done |
| G15 | `results/native.json` — hech bir modul yozmaydigan, boshqa sxemadagi (`kernel/matched/wrappers`) qo'lda yasalgan fayl | `native.py --wrappers` o'zi `results/native_wrappers.json` yozadi; egasiz `native.json` o'chirildi (hech bir hujjat unga tayanmaydi) | `test_every_results_file_has_a_producer_that_run_all_runs` | done |
| G16 | `omni_long` va `orbital_long` zfpy bo'lmagan mashinada **yiqilardi** (`NoneType` subscripts) — ya'ni JSON faqat zfpy bor mashinada qayta yasalardi | chop etish himoyalandi (`_zfp_cell`), `zfp_wrapped` maydoni qo'shildi | `python3 -m bztx.omni_long`, `python3 -m bztx.orbital_long` | done |
| G17 | README §2.3–2.4 jadvallarida **assimetriya** bor edi: o'ralgan BZT xom ZFP ga qarshi (25.69× vs 7.77×) | ikkala modul ZFP ni ham LZMA-6 bilan o'raydi; jadvallar `table:solar`/`table:long` dan renderlanadi. Natija: Parker 1 % da 3.3× emas, **1.05×**; Moon 0.01 % da **yutqazadi**; V_sw 0.01 % da ZFP **21 % oldinda** | `test_long_series_carry_the_symmetric_zfp_column`, `test_losses_are_published_not_hidden` | done |

G17 muhim: u da'voni kuchaytirmadi — **kamaytirdi**, va shuning uchun yozib qo'yildi.
"Yutqazsak, qasos olamiz" degani raqamni yashirish emas: keyingi algoritm shu kataklarni
yutishi kerak, va qaysi kataklar ekani endi faylda turibdi.

| G18 | `encode_best(wrap=…)` qaytgan oqimni **o'ramaydi** — u faqat nomzodlarni baholaydi. `rejected.py` va `rivals.py` shu oqimni o'ralgan deb o'lchagan | har ikkala faylda BZT nisbati ~3× kam ko'rsatilgan (ISS.X 1 %: 6.33× emas, **19.86×**); README §3b dagi "SZ3 dan 14× orqada" xulosasi noto'g'ri edi — haqiqiy farq **3.1×** | `wrap` shartnomasi docstring'da yozildi, ikkala modul tuzatildi, `test_encode_best_wrap_is_a_sizer_not_an_output_step` qulflaydi; `rejected.json`, `rivals.json` qayta yasaladi | `python3 -m bztx.rejected`, `python3 -m bztx.rivals` | done |
| G19 | Taper yumshoq kanalda qiymatni kvantlaydi, bashorat qilmaydi: 30 kanalda SZ3 dan 3.1× orqada (1 %) | eng katta raqib farqi | `bztx/predictive.py` (BZT-2LP: Lorenzo + nisbiy qadam + blok bit-pack + LZMA-9/brotli-11/zstd-22). Natija: 1 % da 86.5× median, SZ3 dan 1.39× oldinda (25/30); o'z taperidan 4.3–5.5× yaxshi | `python3 -m bztx.predictive --self-test`, `test_predictive_roundtrip_hits_the_bound` | done |
| G20 | `q` oqimi blok kengligi `w` bilan bit-packed — entropiya `H(q)` undan 37–87 % kichik | keyingi 1.4–2× shu yerda | diapazon koder (statik gistogramma) — formula `docs/en/RIVALS.md` §C1 | hali yozilmagan | open |
| G21 | Random access va streaming yo'q: bitta LZMA tanasi, dekodlash ketma-ket | SZ3/ZFP blok bo'yicha o'qiydi | §C3 (blok indeksi) va §C4 (blok boshiga predictor reset) | hali yozilmagan | open |
| G22 | `mathcheck` **M6 = FAIL**: `ring.encode(nan/inf)` ichkaridan `ValueError`/`OverflowError` chiqarardi; usti bilan M6 ning o'z hukmi ham noto'g'ri edi — o'zining `fix` ustunida "typed CodecError" deyilgan, lekin verdict satri har qanday `*Error` ni FAIL deb sanardi | kod fazosida NaN/±Inf yo'q, shuning uchun shartnoma aniq bo'ldi: `bzt3.ring.CodecError` (`ValueError` vorisi — eski `except ValueError` buzilmaydi), va M6 endi "builtin sizib chiqdi" ni FAIL, "typed rad" ni PASS deb ajratadi; qo'shimcha chekli son roundtrip tekshiruvi ham qo'shildi | `python3 -m bztx.mathcheck`, `bztx/tests/test_ring_specials.py` | done |
| G23 | **Darvoza yiqila olmasdi**: CI `bztx.run_all --quick` dan keyin FAIL id'larini `python3 -c` bilan **chop etardi** — print exit 0, ya'ni `M6 FAIL` bilan repo yashil o'tardi | `bztx.mathcheck` endi FAIL bo'lsa exit 1 (`exit_status`), `run_all` rc orqali uni ko'taradi; CI qadami faqat `run_all --quick` ni chaqiradi | `bztx/tests/test_verdict_gate.py` (sintetik FAIL, CONDITIONAL, jonli to'plam, end-to-end exit kodi) | done |
| G24 | `bztp/codec.py` chegarasi ifodalanmagan edi: chekli oraliq float64 ga sig'masa `0 * inf = nan` → `RuntimeWarning: invalid value encountered in scalar multiply` | qoida **yozildi**, jimlantirilmadi: bo'sh blok, konstanta, sig'maydigan oraliq va `1e-290` dan kichik shkala — hammasi "blokni aynan saqlash" (`eb = 0`) degani; `errstate` hiylasi olib tashlandi | `bztp/tests/test_extreme_range.py` (`errstate(all="raise")` ostida ham) | done |

## Nima uchun bu ro'yxat "kuchaytirish" degani

Har bir band oxirida **tekshirish** ustuni bor. Yangi algoritm yozganda birinchi savol shu
bo'ladi: u qaysi bandni yopadi va qaysi test buni isbotlaydi. Testsiz algoritm — bu yangi
da'vo, ya'ni yangi qarz.

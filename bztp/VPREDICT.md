# Tajriba 1: koordinatani tezlikdan bashorat qilish (2026-12-27)

**Oldindan qo'yilgan mezon:** 1e-2, 1e-4, 1e-6 xatoda SZ3 va BZT-P ning yaxshisidan kamida 10 % kichik fayl.

**Natija: mezon bajarilmadi.** Jami: 1e-2 da 0.0 %, 1e-4 da +9.2 %, 1e-6 da +10.7 %. Parker to'plamida SZ3 dan yomon.
To'liq jadval: `RESULTS_vpredict.md`. Takrorlash: `python3 bztp/bench_vpredict.py`.

**Yangilik emas deb hisoblansin:** fizik bog'lanishdan bashorat qilish ma'lum yo'nalish
(masalan, PILOT-C, arXiv 2508.03730, holatdan olingan tezlikni siqadi). Adabiyot qidiruvi qisqa edi.

**Cheklovlar:** 8 ta silliq orbita to'plami, BZT-P ishlab chiqilgan ma'lumot; `a`, `b` va tezlik aniqligi
har faylda tanlanadi; SZ3 ko'p o'lchamli massiv rejimida sinalmagan; kodek bir xil IEEE-754 muhitini talab qiladi.

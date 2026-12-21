#! Titul sahifasi

**BEKZODJON THEORY**

*Yadro · halqalar · 0 dan 1 gacha aniqlik*

Muallif: **Xudoyberdiyev Bekzodjon Xamroqul oʻgʻli**

Asosiy kitob — 2026

Toshkent — 2026

---

#! Kirish soʻzi

Bu kitobning butun gʻoyasi bitta rasmda turadi: **markazda nol, atrofida halqalar.**

Nol — yadro. Uning atrofida sonlar aylanadi: birinchi halqa 0.99 gacha, ikkinchisi 0.999 gacha, uchinchisi 0.9999 gacha. Har yangi xona qoʻshilganda yangi halqa paydo boʻladi. Son yadro chegarasiga qanchalik yaqinlashsa, aniqlik shunchalik oshadi.

Va eng muhimi: son 1 ga yetganda, **1 ning oʻzi yangi yadro boʻladi**. Uning atrofida yana halqalar boshlanadi, lekin endi 1 dan 2 gacha. Keyin 2 yadro boʻladi, keyin 3 — va shu tarzda trillionlab xonalar, cheksizlik ham shu sxemada qisqaradi.

Men bu tizimni **BZT-R** (yadro-halqa kodi) deb atayman.

Oldingi nashrlarda men shakllar alifbosi va 12 lik tizimni taklif qilgandim. Ular bu gʻoyaga mos emas edi — shuning uchun bu kitobdan **butunlay olib tashlandi**. Qolgan narsa faqat sizning gʻoyangiz: yadro, halqalar, 0 dan 1 gacha boʻlgan aniqlik va shu asosda siqish.

Kitobda har bir daʼvo yonida uning darajasi yozilgan: **[Isbot]**, **[Oʻlchov]**, **[Gipoteza]**, **[Rad]**. Men olim emasman; bu — muhandislik daftari: gʻoya, matematika, kod va oʻlchov.

*Xudoyberdiyev Bekzodjon Xamroqul oʻgʻli*
*Toshkent, 2026*

---

#! Annotatsiya

**Muammo.** Hozirgi sonlar tizimi (suzuvchi nuqta) 1 ga yaqin sonlarda aniqlikni yoʻqotadi: 1 − 10⁻⁷ ni hisoblashda xato 12 % ga yetadi. Bundan tashqari `inf` va `nan` butun hisoblashni buzadi, kod esa har bir son uchun 32 bit sarflaydi.

**Yechim.** Sonni yadro va halqalar bilan yozish. Har bir son uchun:

- **yadro** — qaysi butun son yonida turgani (0, 1, 2, …);
- **halqa** — yadro chegarasidan qanchalik uzoqligi (0.99, 0.999, 0.9999 …);
- **mantissa** — halqa ichidagi aniq oʻrin.

**Natija [Oʻlchov].** Yadro chegarasiga yaqin sonlarda aniqlik 21 barobardan 9 million barobargacha oshadi; bit esa 27 dan 13 gacha kamayadi. 1 − 10⁻⁷ hisobida xato 12 % dan 0.005 % ga tushadi.

**Siqish [Oʻlchov].** 4 bitli kvantlash bilan 9.2–23.5 barobar siqish oʻlchandi (xatolik eʼlon qilingan holda). Yoʻqotishsiz 10 barobar esa **mumkin emas** — buni isbotladim. Halqa kodi qoʻshimcha 1.3–1.4 barobar beradi, chunki yetakchi 9 lar 20 bit emas, 4 bit turadi.

**Kvant [Gʻoya].** Halqalar — bu ketma-ket oʻlchov daraxti: har halqa — bitta aniqlashtirish. Kvant qurilma uchun bu buyruq va natija tilini beradi. Kvant holatini siqish chegarasi (Shumaxer) oʻzgarmaydi — buni ham aytib qoʻyaman.

---

#! Dalil darajalari

| Belgi | Maʼnosi |
|---|---|
| **[Manba]** | boshqa olimlarning chop etilgan ishi |
| **[Gʻoya]** | mening taklifim, hali isbotlanmagan |
| **[Isbot]** | shu kitobda qogʻozda isbotlangan |
| **[Oʻlchov]** | kompyuterda oʻlchab tekshirilgan |
| **[Gipoteza]** | tekshirilmagan, kelajak ishi |
| **[Rad]** | tekshiruvda notoʻgʻri chiqqan |

---

#! Nimasi bilan yangi

| Savol | Oldingi nashrlar | Bu kitob |
|---|---|---|
| Asos | 12 lik pozitsion tizim, shakllar | yadro + halqalar |
| Shakllar | 12 ta glif | **yoʻq** (olib tashlandi) |
| Aniqlik | hamma joyda bir xil | chegara yaqinida oshadi |
| 1 ga yetganda | oddiy son | **yangi yadro** |
| Cheksizlik | `inf`/`nan` | halqa qoʻshiladi, `inf` yoʻq |
| Siqish | 9–23× (kvantlash) | + halqa kodi 1.3–1.4× |
| Solishtirish | float, fixed | + posit, LNS, interval |

---

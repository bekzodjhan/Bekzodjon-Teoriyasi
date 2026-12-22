# Ochiq savollar va javoblar — 5-nashr

To‘rtinchi nashr oxirida yozib qoldirilgan o‘n bir savol. Har biriga javob
bor: **isbot**, **o‘lchov** yoki **ochiq**. Uchinchisi ham javob.

---

### 1. Bit packing va offset kodlashdan boshqa yangi matematik amal bormi?

Yo‘q. Yangi amal emas — yangi **parametrlash**. Format `x` ni emas, `d` ni
tekis nisbiy aniqlik bilan saqlaydi. Bu float32 ni qayta parametrlash, yangi
algebra emas. Isbot: I2, I5.

### 2. Geometriya hisoblashda foyda beradimi?

Yo‘q. Biyektiv chizish — bu bit o‘rinlarini almashtirish (permutatsiya), u
axborot miqdorini o‘zgartirmaydi. 30 katak 30 bit, 2³⁰ holat. Qiymati —
didaktik va mnemotexnik. Isbot: I10.

### 3. Qaysi ish yuklamasiga foyda beradi?

Qoldiq kichik bo‘lgan hisoblarga:

- fizika: 1 − v/c, vaqt sekinlashuvi, so‘nish koeffitsiyentlari;
- sun’iy intellekt: log-ehtimollik, softmax, kichik gradientlar;
- datchik signallari: chegaraga yaqin o‘lchovlar;
- ma’lumotlar bazasi: tartiblash kalitlari.

Saqlash hajmiga foyda bermaydi (9-bob).

### 4. Siqish, tezlik va tasodifiy murojaat orasidagi savdo?

30-bitli packing: −6.25% hajm, +37–48% tasodifiy murojaat kechikishi,
ketma-ket o‘qishda narx deyarli yo‘q. O‘lchov: 10-bob.

### 5. Qat’iy oraliqdan tashqariga umumlashtirish bormi?

Ha — BZT-F: bazani sarlavhaga (yoki har blokka) yozish, kenglikni ma’lumotdan
hisoblash. Bu adabiyotda *frame of reference* (FOR) deb ataladi; men uni yangi
deb e’lon qilmayman. O‘lchov: 11-bob.

### 6. Payload va to‘liq fayl hajmi?

Payload 6.25% tejaydi; sarlavha va CRC bilan 5.6–6.2% qoladi. Blokli rejimda
sarlavha ulushi 0.8% gacha tushadi.

### 7. Encode/decode tezligi?

C++ (4 oqim, 50 mln son): encode ≈3.0, decode ≈3.0 Gqiymat/s. Sodda baytma-bayt
variantdan ≈19× tez; nusxalash tezligidan (≈3.8) atigi 1.25× sekin.

### 8. Oqimlar va arxitektura ta’siri?

Deyarli yo‘q: bir oqimda ham ≈2.4 Gqiymat/s. Masala hisoblashda emas, xotira
polosasida. Shuning uchun SIMD ham katta foyda bermaydi.

### 9. Tasodifiy murojaat narxi?

30-bitli massivda ≈9 ns, tekislangan `uint32` da ≈6.4 ns — ≈1.4× sekin.

### 10. Ma’lumot taqsimoti natijani o‘zgartiradimi?

Keskin. Tekis ma’lumotda 30 bit optimal, blokli rejim yutqazadi (3.75 va
3.83 MB). Klasterlangan ma’lumotda 13 bit yetadi (1.38 MB). Saralangan vaqt
belgilarida zlib yutadi (1.95 va 2.13 MB).

### 11. Qoldiqni saqlash yig‘iladigan xatoni kamaytiradimi?

Qisman. 10⁷ qadamli ko‘paytirish zanjirida xato 11.1% dan 4.9% ga tushadi,
lekin double bilan solishtirganda hali katta. Format yig‘indini tuzatmaydi —
buning uchun Kahan yig‘indisi yoki double kerak. Xulosa: BZT-R32 — saqlash
formati, arifmetika formati emas.

---

## Javobsiz qolgan uchta savol

1. Haqiqiy model og‘irliklarida natija qanday? (GPU va dataset kerak)
2. Boshqa arxitekturada (ARM) tezlik qanday? (apparat kerak)
3. Odam 30-bitli glifni qanchalik tez o‘qiydi? (30 ko‘ngilli va etik ruxsat)

Bu uchtasi 16-bobdagi reja jadvalida T1, T5, T8 bandlari sifatida turadi.

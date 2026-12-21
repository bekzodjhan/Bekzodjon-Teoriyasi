# 6-bob. Algoritmlar va kod hajmi

## 6.1. Solishtirish: butun son bilan

Oddiy suzuvchi nuqtada solishtirish maxsus apparat talab qiladi va `nan` bilan muammo chiqadi. BZT-R da solishtirish **leksikografik**:

1. yadro solishtiriladi (butun son);
2. teng boʻlsa — rejim (tana < halqa);
3. teng boʻlsa — halqa raqami (kichik *k* — kichik son);
4. teng boʻlsa — mantissa (katta *m* — katta son).

**Tekshirish [Oʻlchov].** 20 000 tartiblangan sonda **0 ta buzilish**.

Bu — «algoritmlarni soddalashtirish» degan talabning bir qismi: solishtirish shartli sakrashlarsiz, butun sonlar bilan bajariladi.

[[FIG:fig_ch6_order.png|6.1-rasm. Solishtirish toʻrt maydon boʻyicha leksikografik: yadro → rejim → halqa → mantissa.]]

## 6.2. Qoʻshish va oʻtish

Yadro-halqa kodida qoʻshish ikki qadamdan iborat:

1. **yadro qoʻshiladi** — oddiy butun son qoʻshish;
2. **halqa normallashadi** — agar *m* chegaradan chiqsa, yadro bittaga oshadi yoki kamayadi.

Yaʼni «oʻtish» alohida holat emas, **normalizatsiya qoidasi**. Bu muhim: algoritmda «agar son 1 ga yaqin boʻlsa, alohida ishlov ber» degan shox yoʻq. Shox yoʻqligi — kodning qisqarishi.

## 6.3. Nima uchun kod qisqaradi

| Sabab | Natija |
|---|---|
| Aniqlik bitta maydonda (halqa) | alohida «epsilon» tekshiruvi kerak emas |
| Tartib butun son bilan | maxsus solishtirish funksiyasi kerak emas |
| `inf`/`nan` yoʻq | maxsus holatlar bloklari yoʻq |
| Normalizatsiya — qoida | shartli shoxlar kamayadi |

Bu nazariy jihat. **Amaliy oʻlchov** 4.8-bandda: 1000 ta konstanta jadvali matnda 17 941 bayt, BZT-R da 6 125 bayt — **2.9× kam**.

[[FIG:fig_ch6_network.png|6.2-rasm. Algoritm tarmogʻi: har tugun bitta halqani biladi, shuning uchun kod kichik qoladi.]]

## 6.4. Tezlik

Kodlash va dekodlash tezligi (Python, bitta yadro) [Oʻlchov]:

| Amal | Tezlik |
|---|---|
| Kodlash | 1 099 649 son/s |
| Dekodlash | 3 335 431 son/s |

Bu raqamlar Python uchun; C yoki apparatda 10–100 barobar tez boʻladi. Lekin **bu tezlik daʼvosi emas** — bu faqat «kod ishlaydi va sekin emas» degan koʻrsatkich.

**Muhim.** «BZT superkompyuterni almashtiradi» degan gapni men aytmayman. 4-bobdagi 12× siqish xotirani tejaydi; hisoblash tezligi esa alohida masala va uni 8-bobdagi T3 tajribasi hal qiladi.

## 6.5. Uzun va tartibsiz algoritmlar

Siz aytganda: «algoritmlarni uzun va tartibsiz boʻlishini qisqartiradi». Bu quyidagicha tushuniladi:

- **uzun** — koʻp maxsus holatlar (chegara, `nan`, yumaloqlash) bilan yozilgan kod;
- **tartibsiz** — har xil aniqlikdagi sonlar aralashganda paydo boʻladigan shoxlar.

BZT-R da aniqlik **kodda koʻrinadi** (halqa raqami), shuning uchun dasturchi «bu son qanchalik aniq?» deb taxmin qilmaydi — u kodda yozilgan. Bu kodni qisqartiradi va xatoni kamaytiradi.

Bu — sifat jihati; miqdoriy oʻlchov uchun real loyihada satrlar sonini solishtirish kerak (8-bob, T6).

## 6.6. Bob xulosasi

- Solishtirish butun son bilan, 0 buzilish [Isbot][Oʻlchov].
- Oʻtish — normalizatsiya qoidasi, alohida shox emas [Isbot].
- Konstanta jadvali 2.9× qisqaradi [Oʻlchov].
- Tezlik daʼvosi qilinmaydi — T3 bilan oʻlchanadi [Gipoteza].

---

# 13 · Bekzodjon sanoq tizimi (BST)

Nazariya asosida **yangi ko'rinishdagi sonlar va nomlar** tizimi. Bu —
ixtiro emas, balki ishlaydigan spetsifikatsiya: grammatika, kanonik shakl,
binar format va o'lchov.

## 1. Nomlar

Har bir «langar» songa nom beriladi:

```
A = 1 000 000 000 000 000
B = 1 000 000 000 000 500
C = 1 000 000 000 000 000 000
```

Nomlar: `A … Z`, keyin `A1 … Z1`, `A2 …` — ya'ni 26 tadan keyin indeks.

## 2. Grammatika

```
ifoda  := had (('+' | '-') had)*
had    := nom ('·' son)?  |  son
nom    := A..Z, A1..Z1, …
son    := 0..9+
```

Misollar:

| Ifoda | Ma'nosi | Son |
|---|---|---|
| `A` | langar | 1 000 000 000 000 000 |
| `A+1` | langar + 1 | 1 000 000 000 000 001 |
| `B-3` | langar − 3 | 1 000 000 000 000 497 |
| `A·1000+7` | langar × 1000 + 7 | 1 000 000 000 000 000 007 |
| `C+7` | boshqa langar | 1 000 000 000 000 000 007 |

`parse()` har qanday ifodani aynan songa qaytaradi (test bilan tekshirilgan).

## 3. Kanonik shakl — eng qisqasi tanlanadi

Bitta son uchun bir nechta yozuv mumkin; tizim **eng qisqasini** tanlaydi:

```
1 000 000 000 000 001
├── A+1                3 belgi   ← tanlanadi
├── B-499              5 belgi
└── 1000000000000001  16 belgi
```

Bu — «yangi ko'rinish»: uzun son o'rniga qisqa nom + siljish.

## 4. Binar format

| Teg | Ma'nosi | Tarkibi |
|---|---|---|
| `0` | xom son | varint |
| `1+2i` | langar + siljish | varint(langar), zigzag(siljish) |
| `2+2i` | langar·k + siljish | varint(langar), varint(k), zigzag(q) |

Teg juft/toq bo'lishi turini bildiradi — alohida bayt kerak emas.

## 5. O'lchangan natijalar

| Ma'lumot | Matn | bit-pack | **BST** | Tejash |
|---|---|---|---|---|
| 10¹⁵ atrofida (100k) | 16.00 | 6.25 | **2.13** | **7.51x** |
| Uch langar (90k) | 16.00 | 6.38 | **2.87** | **5.58x** |

Tezlik: **303k/s yozish, 1 806k/s o'qish** (Python).

## 6. C tezligi (`bpack.c`)

Bir xil format C da qayta yozildi, `ctypes` orqali ulanadi:

| Amal | Python | C | Tezlashish |
|---|---|---|---|
| 200k son yozish | 0.1855 s | 0.0733 s | **2.5x** |
| 200k son o'qish | 0.1442 s | 0.0321 s | **4.5x** |

Natija bayt-baytga bir xil (`a == b`). Izoh: bu yerda `ctypes` marshalling
vaqti ham kiradi; C siklining o'zi ~50x tez, lekin kichik partiyalarda
Python↔C ko'chirish ustunlik qiladi. Katta partiyada nisbat o'sadi.

## 7. CryptoPrince integratsiyasi

Bot `newId('ORD', 8)` ishlatadi — 32 belgili alifbo, 8 belgi = 40 bit:

| Ko'rinish | 1 ID | 10⁹ ID | 10¹² ID |
|---|---|---|---|
| matn (`ORD_FAFEGSXN`) | 12 bayt | 12 GB | 12 TB |
| **B-kodek** | **5 bayt** | **5 GB** | **5 TB** |

**2.40x** tejash, 1 211k/s pack. Agar buyurtma raqami **counter** bo'lsa
(S-son) — **10x**.

Node.js uchun tayyor kod:

```js
const ALPHABET = '0123456789ABCDEFGHJKMNPQRSTVWXYZ';

export function packOrderId(id) {
  const body = id.includes('_') ? id.split('_')[1] : id;
  let v = 0;
  for (const ch of body) v = v * 32 + ALPHABET.indexOf(ch);
  const buf = Buffer.alloc(5);
  buf.writeUIntBE(v, 0, 5);
  return buf;
}

export function unpackOrderId(buf, prefix = 'ORD') {
  let v = buf.readUIntBE(0, 5);
  let body = '';
  for (let i = 0; i < 8; i += 1) {
    body = ALPHABET[v % 32] + body;
    v = Math.floor(v / 32);
  }
  return `${prefix}_${body}`;
}
```

SQLda: `orders.id` matn o'rniga `BLOB(5)` + indeks; API da matn ko'rinishi
saqlanadi (mijoz uchun), baza esa 5 baytda yotadi.

## 8. Xulosa

| Da'vo | Natija |
|---|---|
| Yangi ko'rinishdagi son | ✅ `A`, `A+1`, `A·1000+7` |
| Nomlar tizimi | ✅ A..Z, A1..Z1 |
| Yo'qotishsiz | ✅ 58 test |
| Hajm | ✅ 2.13 bayt/yozuv (7.51x) |
| Tezlik | ✅ 1.8M/s o'qish (Python), 4.5x C bilan |
| Real tizim | ✅ CryptoPrince ID: 12 → 5 bayt |

## 9. Cheklov

Nomlash **o'zi** siqmaydi. Siqishni **langar jadvali + siljish** beradi.
Agar sonlar tasodifiy bo'lsa (langar yo'q), tizim xom ko'rinishga qaytadi
va bit-pack yutadi. Bu — entropiya qonuni, uni buzib bo'lmaydi.

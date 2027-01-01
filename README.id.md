# Teori Bekzodjon

[![CI](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/actions/workflows/ci.yml/badge.svg)](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/actions/workflows/ci.yml)

**Teori untuk memadatkan bilangan multi-digit ke dalam satu sel, dan implementasinya yang berjalan.**

**Bahasa:** [O'zbekcha](README.md) · [English](README.en.md) · [Русский](README.ru.md) · [中文](README.zh.md) · [日本語](README.ja.md) · [Deutsch](README.de.md) · [Español](README.es.md) · [Français](README.fr.md) · [Português](README.pt.md) · [Italiano](README.it.md) · [한국어](README.ko.md) · [العربية](README.ar.md) · [Türkçe](README.tr.md) · [فارسی](README.fa.md) · [हिन्दी](README.hi.md) · **Bahasa Indonesia**

---

## Surat untuk pembaca

Nama saya **Bekzodjon Xudoyberdiyev**. Saya peneliti independen dari Uzbekistan, tanpa
afiliasi universitas. Semua yang ada di repositori ini adalah karya saya sendiri: teori,
kode, pengukuran, dan buku-bukunya.

Saya mencari profesor dan kelompok riset yang bersedia membaca materi ini secara kritis,
mengulang pengukuran di perangkat mereka sendiri, dan memberi tahu di mana saya salah. Saya
lebih suka dikoreksi daripada dipercaya.

Buku lengkapnya (181 halaman, edisi ke-6) berbahasa Uzbek. Halaman ini adalah ringkasan
materi yang sama dalam bahasa Indonesia; semua angka diambil dari kode dan catatan
pengukuran di repositori ini.

---

## 1. Masalah

Sistem besar menyimpan bilangan sebagai teks. ID pesanan 13 digit, cap waktu, harga, atau ID
transaksi memakan **13,89 byte** dalam JSON. Pada 10¹² catatan itu menjadi **13,89 TB**
muatan, dan sebagian besar byte-nya tidak membawa informasi apa pun.

Jawaban yang lazim adalah kompresor generik (gzip 6,72 B; xz 6,25 B) atau kode panjang
variabel (varint 6,56 B; Elias delta 6,53 B; Golomb-Rice 5,62 B). Semuanya memperlakukan
bilangan sebagai rangkaian byte dan mengabaikan **apa** bilangan itu.

## 2. Gagasannya

Saya tidak menyimpan digitnya. Saya menyimpan **posisi** bilangan itu.

Sebuah bilangan ditulis sebagai **inti + cincin**: indeks inti dan cincin yang mengodekan
seberapa dekat bilangan itu ke batas berikutnya (`0,99 → 0,999 → 0,9999`). Ketika cincin
menutup, inti baru dimulai. Dengan begitu satu sel — satu token, satu indeks — mengalamatkan
seluruh jendela bilangan:

```
100 000 000 000 .. 1 999 999 999 999  =  1,9·10¹² nilai  →  41 bit
```

Jadi satu sel 64-bit mengalamatkan **9,7 juta** jendela semacam itu. Di atas gagasan ini ada
tiga lapisan:

| Lapisan | Apa itu | Di mana |
|---|---|---|
| **B-codec** | pemadatan bit tanpa rugi untuk bilangan bulat sembarang | `impl/bcodec.py` |
| **B-bilangan / B-sel / B-token** | notasi: satu bilangan = satu sel = satu token pendek | `impl/notation.py` |
| **BZT-R32 / BZT-F** | **format** numerik 32-bit, bukan kompresor | `v2-yadro-halqa/`, buku bab 4 |

## 3. Apa yang terbukti, terukur, dan masih hipotesis

Saya membagi klaim menjadi empat kelas. Ini bagian terpenting halaman ini, karena di sinilah
sebuah tinjauan seharusnya dimulai.

| Kelas | Contoh | Status |
|---|---|---|
| **Terbukti** | batas bawah 44 bit untuk bilangan acak 13 digit (Shannon); jaminan BZT-R32 `\|d̂ − d\| ≤ 2⁻²⁴·d` (d ≥ 2⁻¹²⁶); perpotongan fixed32 dan BZT-R32 pada `d ≈ 0,002` | dengan pembuktian di buku |
| **Terukur di sini** | 13,89 → 5,50 B (2,53×); ID berurutan 11,0×; kardinalitas rendah 8,71×; BZT-30 3,75 B/nilai; inti C 95,2 juta tulis/dtk, 84,6 juta baca/dtk | catatan di `experiments/` |
| **Hipotesis** | «10× pada data sembarang»; kenaikan akurasi Neuro-BZT untuk bobot neural | **tidak diklaim sebagai hasil** |
| **Terbantah** | klaim 10×/1000× dari «paket BZT 1.0» sebelumnya | terbantah di `docs/15` |

Saya juga menerbitkan apa yang **tidak** berhasil: race data di `pack30` (ditemukan dan
diperbaiki), garis dasar yang tidak konsisten pada audit pertama, dan prototipe Python yang
15× lebih lambat daripada inti C.

## 4. Hasil terukur

### Dibandingkan algoritma yang ada (bilangan acak 13 digit)

| Metode | byte/catatan | Penghematan | Baca |
|---|---|---|---|
| text / json | 13,89 | 1,00× | — |
| gzip | 6,72 | 2,07× | — |
| xz | 6,25 | 2,22× | — |
| varint | 6,56 | 2,12× | 893 rb/dtk |
| Elias delta | 6,53 | 2,13× | 85 rb/dtk |
| Golomb-Rice | 5,62 | 2,47× | 97 rb/dtk |
| **B-codec (bit-pack)** | **5,50** | **2,53×** | **1 394 rb/dtk** |

Batas teori informasi adalah 5,40 byte (43,2 bit); kodek ini berada di 44 bit. Ia sekaligus
yang **terkecil** dan **tercepat** di antara metode yang dibandingkan.

### Ketika data punya struktur

| Data | Teks | B-codec | Penghematan |
|---|---|---|---|
| ID berurutan | 11,00 | **1,00** | **11,0×** |
| Cap waktu (60 dtk) | 11,00 | **1,00** | **11,0×** |
| Harga (2 desimal) | 6,00 | **1,75** | **3,43×** |
| 200 ribu catatan, 1000 nilai berbeda | 10,88 | **1,25** | **8,71×** |
| 10 bilangan → 1 B-bilangan | 108 | **42** | **2,57×** |

### Format jendela tetap (BZT-30) dan model terlatih

| Metode | byte/nilai | Tulis | Baca |
|---|---|---|---|
| `uint32` (struct) | 4,00 | 48,4 jt/dtk | 28,4 jt/dtk |
| BZT-30 (Python) | 3,75 | 1,58 jt/dtk | 1,83 jt/dtk |
| **BZT-30 (inti C)** | **3,75** | **95,2 jt/dtk** | **84,6 jt/dtk** |

BZT-30 6,25 % lebih kecil daripada `uint32` dan sekitar 3× lebih kecil daripada teks/JSON;
inti C 2–3× **lebih cepat** daripada garis dasar `uint32`. Pengode aritmetik sederhana dengan
model terlatih mencapai entropi empiris dalam 1–3 % (`impl/model.py`).

## 5. BZT-R32 — hal baru di edisi ke-6

BZT-R32 adalah format numerik 32-bit yang bit tandanya menjadi **bendera sisi**:

- untuk `x ≤ 0,5` ia berperilaku persis seperti float32 (`s = 0`, `d = x`);
- untuk `x > 0,5` ia menyimpan **jarak ke 1**, yaitu `d = 1 − x`, alih-alih `x`.

Konsekuensinya, semuanya dibuktikan di buku:

- galat relatif dibatasi oleh `|d̂ − d| ≤ 2⁻²⁴ · d` (d ≥ 2⁻¹²⁶), seragam di seluruh domain;
- untuk nilai dekat 1, BZT-R32 **22× lebih teliti** daripada fixed32;
- untuk nilai tersebar seragam, fixed32 **86× lebih teliti** daripada BZT-R32;
- tidak ada bit tambahan yang terpakai: jumlah kode tetap 2³¹.

Kompromi ini disengaja dan dinyatakan terbuka: format untuk besaran yang hidup dekat batas
(residu, probabilitas, rasio ternormalisasi), **bukan** pengganti universal float32.
`BZT-F` menggeneralisasi konstruksi yang sama ke interval bilangan bulat sembarang
(frame-of-reference).

## 6. Di mana ini bisa berarti

Saya tidak mengklaim ini menggantikan kompresi sebagai bidang. Ini titik-titik yang menurut
saya layak diuji secara independen:

1. **Rekayasa data.** ID pesanan dan transaksi, cap waktu, harga, dan hash justru data yang
   punya struktur: penyimpanan 2,5–11× lebih kecil dan pengiriman lebih cepat, dengan
   perjalanan pulang-pergi tanpa rugi yang dijamin oleh tes.
2. **Data ilmiah.** Larik dan aliran sensor sering berada dalam interval sempit; format
   frame-of-reference (BZT-F) adalah pengodean alaminya. Namun ini butuh pembandingan adil
   dengan ZFP/SZ3 pada larik nyata: protokolnya sudah saya tulis, belum saya jalankan.
3. **Komputasi numerik.** Format dengan galat **relatif** seragam di dekat 1 berguna untuk
   residu dan probabilitas, di mana float32 kehilangan presisi tepat ketika nilai paling
   penting.
4. **Pengajaran.** Notasi inti-cincin menjelaskan sistem posisional, batas galat, dan entropi
   dalam satu gambar.

## 7. Batas yang jujur

- **2,5× adalah batas fisik.** Bilangan acak 13 digit membawa 43,2 bit; tidak ada algoritma
  yang bisa melampaui itu. Saya di 44 bit.
- **10× menuntut struktur.** Nyata untuk ID berurutan, cap waktu, dan kolom berkardinalitas
  rendah — mustahil untuk data acak. Klaim «10× untuk segalanya» adalah salah.
- **Tanpa verifikasi formal, tanpa tinjauan sejawat, tanpa eksekusi klaster.** Pengukuran
  dilakukan di VPS 4 inti dan sandbox kecil; tidak ada eksperimen HPC maupun QPU di baliknya.
- **Neuro-BZT adalah hipotesis.** Kode konsep sebelumnya kehilangan tanda lewat `abs()` dan
  membuang nilai di atas 1. Sampai itu diperbaiki, tidak ada klaim akurasi untuk bobot neural.

## 8. Tes dan reproduksibilitas

```bash
git clone https://github.com/bekzodjhan/Bekzodjon-Teoriyasi.git
cd Bekzodjon-Teoriyasi
./verify.sh          # semuanya: tes Python, notasi, C++, glif
```

- 58 tes dalam rangkaian tes milik repositori; paket edisi ke-6 menjalankan ulang **27 tes
  (13 inti + 14 kodek/QHCP) — semua PASS**.
- CI menjalankan `./verify.sh` pada setiap push, ditambah uji asap kodek pada tiga kumpulan data.
- Setiap angka benchmark di halaman ini punya catatan atau CSV di `experiments/`.
- Python murni + satu berkas C kecil; tanpa modul native, juga berjalan di Termux/Android.

## 9. Yang saya minta dari Anda

1. **Tinjau matematikanya.** Pembuktian ada di bab 3–5 buku. Jika ada yang salah, saya ingin
   tahu lebih dulu.
2. **Ulangi pengukurannya** di perangkat dan data Anda. Saya menerima hasil apa pun, termasuk
   yang negatif.
3. **Kritik spesifikasi format** (BZT-R32 / BZT-F) dan sebutkan domain yang tidak bisa
   dilayaninya.
4. **Berkolaborasi.** Pembandingan bersama dengan ZFP/SZ3/zstd pada larik ilmiah nyata, atau
   pengajuan akses HPC, adalah tepat langkah berikutnya dalam rencana 90 hari saya.
5. **Katakan di mana ini patah.** Jika sebuah klaim gugur, saya cabut di edisi berikutnya.

## 10. Struktur repositori

```
docs/                20 bab: gagasan, tujuan, entropi, tipe bilangan baru, pembuktian,
                     algoritma, skala triliun, benchmark, audit independen, GPU
impl/                kodek acuan (B-bilangan, B-sel, B-token), benchmark, 58 tes
hpc/                 inti C++/OpenMP + acuan Python, perbandingan dengan zstd/lz4/gzip
glyph/               YGÖABT: bilangan sebagai lambang geometris (SVG/PNG) + tes
expert/race_demo.cpp demonstrasi deterministik race data yang ditemukan di pack30
v2-yadro-halqa/      edisi ke-2: buku, kode (bzt2/, bzt3/), gambar
v6-kitob/            edisi ke-6: jilid tunggal (181 hlm.) + paket lengkap
experiments/         protokol pengukuran, catatan lingkungan, hasil mentah
```

## 11. Edisi

| Edisi | Tahun | Isi | Di mana |
|---|---|---|---|
| **6** | 2026 | «Jilid tunggal» — 181 hlm., edisi 1–5 dalam satu buku + paket lengkap | [`v6-kitob/`](v6-kitob/) · [release v6.0](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/releases/tag/v6.0) |
| 5 | 2026 | «Inti dan cincin» — 42 hlm. | [release v5.0](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/releases/tag/v5.0) |
| 2 | 2026 | «Inti dan cincin-cincin» (BZT-R) — 49 hlm. | [`v2-yadro-halqa/book/`](v2-yadro-halqa/book/) |
| 1 | 2026 | B-bilangan, B-sel, B-token | [`docs/`](docs/) |

Metadata sitasi ada di [`CITATION.cff`](CITATION.cff). Buku-bukunya berbahasa Uzbek; kode,
catatan, dan halaman ini tidak bergantung bahasa.

## Kontak

- GitHub Issues repositori ini — saluran utama untuk kritik teknis.
- Email: **bekzodjhan@gmail.com**

Jika Anda profesor atau kelompok riset dan melihat cara menguji ini dengan benar, tulislah
kepada saya. Saya menjawab setiap pesan.

*Bekzodjon Xudoyberdiyev, Uzbekistan, 2026.*

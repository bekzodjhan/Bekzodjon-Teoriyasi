# Bekzodjon Teorisi

[![CI](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/actions/workflows/ci.yml/badge.svg)](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/actions/workflows/ci.yml)

**Çok basamaklı sayıları tek bir hücreye sığdırma teorisi ve çalışan uygulaması.**

**Diller:** [O'zbekcha](README.md) · [English](README.en.md) · [Русский](README.ru.md) · [中文](README.zh.md) · [日本語](README.ja.md) · [Deutsch](README.de.md) · [Español](README.es.md) · [Français](README.fr.md) · [Português](README.pt.md) · [Italiano](README.it.md) · [한국어](README.ko.md) · [العربية](README.ar.md) · **Türkçe** · [فارسی](README.fa.md) · [हिन्दी](README.hi.md) · [Bahasa Indonesia](README.id.md)

---

## Okuyucuya mektup

Adım **Bekzodjon Xudoyberdiyev**. Özbekistanlı bağımsız bir araştırmacıyım, bir üniversiteye
bağlı değilim. Bu depodaki her şey kendi çalışmamdır: teori, kod, ölçümler ve kitaplar.

Bu materyali eleştirel biçimde okumaya, ölçümleri kendi donanımlarında yinelemeye ve nerede
yanıldığımı söylemeye istekli profesörler ve araştırma grupları arıyorum. Bana inanılmasını
değil, düzeltilmeyi tercih ederim.

Tam kitap (181 sayfa, 6. baskı) Özbekçedir. Bu sayfa aynı içeriğin Türkçe özetidir; bütün
sayılar bu depodaki koddan ve ölçüm kayıtlarından alınmıştır.

---

## 1. Problem

Büyük sistemler sayıları metin olarak saklar. 13 basamaklı bir sipariş numarası, bir zaman
damgası, bir fiyat veya bir işlem kimliği JSON içinde **13,89 bayt** yer kaplar. 10¹² kayıtta
bu **13,89 TB** yüktür ve bu baytların çoğu hiçbir bilgi taşımaz.

Alışılmış yanıtlar genel sıkıştırıcılar (gzip 6,72 B; xz 6,25 B) veya değişken uzunluklu
kodlardır (varint 6,56 B; Elias delta 6,53 B; Golomb-Rice 5,62 B). Hepsi sayıyı bir bayt
dizisi olarak ele alır ve sayının **ne olduğunu** görmezden gelir.

## 2. Fikir

Basamakları saklamıyorum. Sayının **konumunu** saklıyorum.

Bir sayı **çekirdek + halka** olarak yazılır: bir çekirdek indeksi ve sayının bir sonraki
sınıra ne kadar yakın olduğunu kodlayan bir halka (`0,99 → 0,999 → 0,9999`). Halka kapandığında
yeni bir çekirdek başlar. Böylece tek bir hücre — tek bir token, tek bir indeks — bütün bir
sayı penceresini adresler:

```
100 000 000 000 .. 1 999 999 999 999  =  1,9·10¹² değer  →  41 bit
```

Yani 64 bitlik bir hücre **9,7 milyon** böyle pencereyi adresler. Bu fikrin üzerinde üç katman
vardır:

| Katman | Nedir | Nerede |
|---|---|---|
| **B-codec** | rastgele tam sayıların kayıpsız bit paketlemesi | `impl/bcodec.py` |
| **B-sayı / B-hücre / B-token** | gösterim: bir sayı = bir hücre = kısa bir token | `impl/notation.py` |
| **BZT-R32 / BZT-F** | 32 bitlik bir sayı **biçimi**, sıkıştırıcı değil | `v2-yadro-halqa/`, kitap böl. 4 |

## 3. Neyin kanıtlandığı, neyin ölçüldüğü, neyin varsayım olduğu

İddialarımı dört sınıfa ayırıyorum. Bu, sayfanın en önemli bölümü; bir hakem buradan başlamalı.

| Sınıf | Örnek | Durum |
|---|---|---|
| **Kanıtlandı** | rastgele 13 basamaklı sayı için 44 bit alt sınır (Shannon); BZT-R32 garantisi `\|d̂ − d\| ≤ 2⁻²⁴·d` (d ≥ 2⁻¹²⁶); fixed32 ile BZT-R32'nin `d ≈ 0,002`'de kesişmesi | kitapta kanıtlarla |
| **Burada ölçüldü** | 13,89 → 5,50 B (2,53×); sıralı kimlikler 11,0×; düşük kardinalite 8,71×; BZT-30 3,75 B/değer; C çekirdeği 95,2 M yazma/s, 84,6 M okuma/s | `experiments/` kayıtları |
| **Varsayım** | «rastgele veride 10×»; Neuro-BZT'nin sinir ağırlıkları için doğruluk kazancı | **sonuç olarak iddia edilmiyor** |
| **Çürütüldü** | eski «BZT 1.0 paketi»nin 10×/1000× iddiaları | `docs/15`'te çürütüldü |

**İşe yaramayanları** da yayımlıyorum: `pack30` içinde bir veri yarışı (bulundu ve düzeltildi),
ilk denetimde tutarsız bir referans çizgisi ve C çekirdeğinden 15× yavaş bir Python prototipi.

## 4. Ölçülen sonuçlar

### Mevcut algoritmalarla karşılaştırma (rastgele 13 basamaklı sayılar)

| Yöntem | bayt/kayıt | Kazanç | Okuma |
|---|---|---|---|
| text / json | 13,89 | 1,00× | — |
| gzip | 6,72 | 2,07× | — |
| xz | 6,25 | 2,22× | — |
| varint | 6,56 | 2,12× | 893 bin/s |
| Elias delta | 6,53 | 2,13× | 85 bin/s |
| Golomb-Rice | 5,62 | 2,47× | 97 bin/s |
| **B-codec (bit-pack)** | **5,50** | **2,53×** | **1 394 bin/s** |

Bilgi kuramsal sınır 5,40 bayt (43,2 bit); kodek 44 bittedir. Karşılaştırılan yöntemler
arasında hem **en küçük** hem **en hızlı** olanıdır.

### Veride yapı olduğunda

| Veri | Metin | B-codec | Kazanç |
|---|---|---|---|
| Sıralı kimlikler | 11,00 | **1,00** | **11,0×** |
| Zaman damgaları (60 s) | 11,00 | **1,00** | **11,0×** |
| Fiyatlar (2 ondalık) | 6,00 | **1,75** | **3,43×** |
| 200 bin kayıt, 1000 farklı değer | 10,88 | **1,25** | **8,71×** |
| 10 sayı → 1 B-sayı | 108 | **42** | **2,57×** |

### Sabit pencere biçimi (BZT-30) ve öğrenen model

| Yöntem | bayt/değer | Yazma | Okuma |
|---|---|---|---|
| `uint32` (struct) | 4,00 | 48,4 M/s | 28,4 M/s |
| BZT-30 (Python) | 3,75 | 1,58 M/s | 1,83 M/s |
| **BZT-30 (C çekirdeği)** | **3,75** | **95,2 M/s** | **84,6 M/s** |

BZT-30, `uint32`'den %6,25 daha küçük ve metin/JSON'dan yaklaşık 3× daha küçüktür; C çekirdeği
ise `uint32` referansından 2–3× **daha hızlıdır**. Öğrenen modelli basit bir aritmetik kodlayıcı,
görgül entropiye %1–3 yaklaşır (`impl/model.py`).

## 5. BZT-R32 — 6. baskının yeniliği

BZT-R32, işaret bitinin bir **yan bayrağına** dönüştüğü 32 bitlik bir sayı biçimidir:

- `x ≤ 0,5` için float32 ile tamamen aynı davranır (`s = 0`, `d = x`);
- `x > 0,5` için `x` yerine **1'e olan uzaklığı**, yani `d = 1 − x` saklar.

Kitapta kanıtlanan sonuçlar:

- göreli hata `|d̂ − d| ≤ 2⁻²⁴ · d` (d ≥ 2⁻¹²⁶) ile tüm tanım kümesinde düzgün biçimde sınırlıdır;
- 1'e yakın değerlerde BZT-R32, fixed32'den **22× daha duyarlıdır**;
- düzgün dağılmış değerlerde fixed32, BZT-R32'den **86× daha duyarlıdır**;
- ek bit harcanmaz: kod sayısı yine 2³¹'dir.

Bu ödünç bilinçlidir ve açıkça belirtilir: sınıra yakın büyüklükler (artıklar, olasılıklar,
normalleştirilmiş oranlar) için bir biçimdir, float32'nin evrensel yerine geçişi **değildir**.
`BZT-F` aynı kurulumu rastgele bir tam sayı aralığına genelleştirir (frame-of-reference).

## 6. Nerede önemli olabilir

Bunun sıkıştırma alanının yerini aldığını iddia etmiyorum. Bağımsız bir sınamayı hak ettiğini
düşündüğüm noktalar şunlar:

1. **Veri mühendisliği.** Sipariş ve işlem kimlikleri, zaman damgaları, fiyatlar ve hash'ler tam
   olarak yapılı veridir: 2,5–11× daha az depolama ve daha hızlı aktarım; kayıpsız gidiş-dönüş
   testlerle garantilidir.
2. **Bilimsel veri.** Diziler ve sensör akışları çoğu zaman dar bir aralıkta yaşar;
   frame-of-reference biçimi (BZT-F) onların doğal kodlamasıdır. Ancak gerçek dizilerde ZFP/SZ3
   ile adil bir karşılaştırma gerekir: protokolü yazdım, henüz çalıştırmadım.
3. **Sayısal hesaplama.** 1 yakınında düzgün **göreli** hata veren bir biçim, artıklar ve
   olasılıklar için yararlıdır; float32 tam da değerin en önemli olduğu yerde duyarlılık yitirir.
4. **Eğitim.** Çekirdek-halka gösterimi konumsal sayı sistemlerini, hata sınırlarını ve
   entropiyi tek bir resimde açıklar.

## 7. Dürüst sınırlar

- **2,5× fiziksel bir sınırdır.** Rastgele 13 basamaklı bir sayı 43,2 bit taşır; hiçbir algoritma
  bunun altına inemez. Ben 44 bittedeyim.
- **10× yapı gerektirir.** Sıralı kimlikler, zaman damgaları ve düşük kardinaliteli sütunlar için
  gerçektir; rastgele veri için imkânsızdır. «Her şeyde 10×» iddiası yanlıştır.
- **Biçimsel doğrulama yok, hakem değerlendirmesi yok, küme çalıştırması yok.** Ölçümler 4
  çekirdekli bir VPS'te ve küçük bir sandbox'ta yapıldı; arkasında HPC ya da QPU deneyi yok.
- **Neuro-BZT bir varsayımdır.** Önceki kavram kodu `abs()` ile işareti kaybeder ve 1'den büyük
  değerleri atar. Bu düzeltilene kadar sinir ağırlıklarının doğruluğu hakkında hiçbir iddia
  yoktur.

## 8. Testler ve yeniden üretilebilirlik

```bash
git clone https://github.com/bekzodjhan/Bekzodjon-Teoriyasi.git
cd Bekzodjon-Teoriyasi
./verify.sh          # hepsi: Python testleri, gösterim, C++, glifler
```

- Deponun kendi test kümesinde 58 test var; 6. baskı paketi **27 testi (13 çekirdek + 14
  kodek/QHCP) yeniden çalıştırdı — hepsi PASS**.
- CI her push'ta `./verify.sh` çalıştırır, ayrıca üç veri kümesinde kodek duman testi yapar.
- Bu sayfadaki her ölçüm sayısının `experiments/` altında bir kaydı veya CSV'si vardır.
- Saf Python + küçük bir C dosyası; yerel modül yok, Termux/Android'de de çalışır.

## 9. Sizden ricam

1. **Matematiği gözden geçirin.** Kanıtlar kitabın 3–5. bölümlerinde. Yanlış bir kanıt varsa
   bunu ilk ben bilmek isterim.
2. **Ölçümleri yineleyin** kendi donanımınızda ve verinizle. Olumsuz sonuç dahil her sonucu kabul
   ederim.
3. **Biçim belirtimini eleştirin** (BZT-R32 / BZT-F) ve hangi alana hizmet edemediğini söyleyin.
4. **İşbirliği yapın.** Gerçek bilimsel dizilerde ZFP/SZ3/zstd ile ortak bir karşılaştırma ya da
   bir HPC erişim başvurusu, 90 günlük planımın tam olarak sonraki adımıdır.
5. **Nerede kırıldığını söyleyin.** Bir iddia düşerse, sonraki baskıda geri çekerim.

## 10. Depo yapısı

```
docs/                20 bölüm: fikir, hedefler, entropi, yeni sayı türleri, kanıtlar,
                     algoritmalar, trilyon ölçeği, karşılaştırmalar, bağımsız denetim, GPU
impl/                referans kodek (B-sayı, B-hücre, B-token), karşılaştırmalar, 58 test
hpc/                 C++/OpenMP çekirdeği + Python referansı, zstd/lz4/gzip karşılaştırması
glyph/               YGÖABT: sayının geometrik simge olarak gösterimi (SVG/PNG) + testler
expert/race_demo.cpp pack30'da bulunan veri yarışının belirlenimci gösterimi
v2-yadro-halqa/      2. baskı: kitap, kod (bzt2/, bzt3/), şekiller
v6-kitob/            6. baskı: tek cilt (181 s.) + tam paket
experiments/         ölçüm protokolü, ortam kayıtları, ham sonuçlar
```

## 11. Baskılar

| Baskı | Yıl | İçerik | Nerede |
|---|---|---|---|
| **6** | 2026 | «Tek cilt» — 181 s., 1–5. baskılar tek kitapta + tam paket | [`v6-kitob/`](v6-kitob/) · [release v6.0](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/releases/tag/v6.0) |
| 5 | 2026 | «Çekirdek ve halka» — 42 s. | [release v5.0](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/releases/tag/v5.0) |
| 2 | 2026 | «Çekirdek ve halkalar» (BZT-R) — 49 s. | [`v2-yadro-halqa/book/`](v2-yadro-halqa/book/) |
| 1 | 2026 | B-sayı, B-hücre, B-token | [`docs/`](docs/) |

Atıf bilgileri [`CITATION.cff`](CITATION.cff) içinde. Kitaplar Özbekçe; kod, kayıtlar ve bu sayfa
dilden bağımsızdır.

## İletişim

- Bu deponun GitHub Issues sayfası — teknik eleştiri için tercih edilen kanal.
- E-posta: **bekzodjhan@gmail.com**

Bir profesör ya da araştırma grubuysanız ve bunu düzgün biçimde test etmenin bir yolunu
görüyorsanız, bana yazın. Her mesaja yanıt veriyorum.

*Bekzodjon Xudoyberdiyev, Özbekistan, 2026.*

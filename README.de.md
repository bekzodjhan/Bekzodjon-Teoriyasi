# Bekzodjon-Theorie

[![CI](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/actions/workflows/ci.yml/badge.svg)](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/actions/workflows/ci.yml)

**Eine Theorie, mehrstellige Zahlen in einer einzigen Zelle zu speichern — und ihre lauffähige Umsetzung.**

**Sprachen:** [O'zbekcha](README.md) · [English](README.en.md) · [Русский](README.ru.md) · [中文](README.zh.md) · [日本語](README.ja.md) · **Deutsch** · [Español](README.es.md) · [Français](README.fr.md) · [Português](README.pt.md) · [Italiano](README.it.md) · [한국어](README.ko.md) · [العربية](README.ar.md) · [Türkçe](README.tr.md) · [فارسی](README.fa.md) · [हिन्दी](README.hi.md) · [Bahasa Indonesia](README.id.md)

---

## Ein Brief an die Leserin und den Leser

Mein Name ist **Bekzodjon Xudoyberdiyev**. Ich bin ein unabhängiger Forscher aus
Usbekistan und arbeite außerhalb einer Universität. Alles in diesem Repository ist meine
eigene Arbeit: die Theorie, der Code, die Messungen und die Bücher.

Ich suche Professorinnen, Professoren und Forschungsgruppen, die dieses Material kritisch
lesen, die Messungen auf eigener Hardware wiederholen und mir sagen, wo ich falsch liege.
Ich möchte lieber korrigiert als geglaubt werden.

Das vollständige Buch (181 Seiten, 6. Auflage) ist auf Usbekisch. Diese Seite ist eine
deutschsprachige Zusammenfassung desselben Inhalts; alle Zahlen stammen aus dem Code und
den Messprotokollen dieses Repositories.

---

## 1. Das Problem

Große Systeme speichern Zahlen als Text. Eine 13-stellige Bestellnummer, ein Zeitstempel,
ein Preis oder eine Transaktions-ID belegt in JSON **13,89 Byte**. Bei 10¹² Datensätzen
sind das **13,89 TB** Nutzlast, deren Bytes überwiegend keine Information tragen.

Die üblichen Antworten sind generische Kompressoren (gzip 6,72 B, xz 6,25 B) oder
variable Längencodes (varint 6,56 B, Elias delta 6,53 B, Golomb-Rice 5,62 B). Alle
behandeln die Zahl als Bytefolge und ignorieren, *was die Zahl ist*.

## 2. Die Idee

Ich speichere nicht die Ziffern. Ich speichere die **Position** der Zahl.

Eine Zahl wird als **Kern + Ring** geschrieben: ein Kernindex und ein Ring, der kodiert,
wie nahe die Zahl an der nächsten Grenze liegt (`0,99 → 0,999 → 0,9999`). Schließt sich
der Ring, beginnt ein neuer Kern. So entsteht eine einzige Zelle — ein Token, ein Index —,
die ein ganzes Fenster von Zahlen adressiert:

```
100 000 000 000 .. 1 999 999 999 999  =  1,9·10¹² Werte  →  41 Bit
```

Eine 64-Bit-Zelle adressiert damit **9,7 Millionen** solcher Fenster. Auf dieser Idee
liegen drei Schichten:

| Schicht | Was sie ist | Wo |
|---|---|---|
| **B-Codec** | verlustfreies Bit-Packing beliebiger Ganzzahlen | `impl/bcodec.py` |
| **B-Zahl / B-Zelle / B-Token** | die Notation: eine Zahl = eine Zelle = ein kurzes Token | `impl/notation.py` |
| **BZT-R32 / BZT-F** | ein 32-Bit-**Zahlenformat**, kein Kompressor | `v2-yadro-halqa/`, Buch Kap. 4 |

## 3. Was bewiesen, was gemessen, was Hypothese ist

Ich teile meine Aussagen in vier Klassen. Das ist der wichtigste Abschnitt dieser Seite,
denn hier sollte eine Begutachtung beginnen.

| Klasse | Beispiel | Status |
|---|---|---|
| **Bewiesen** | 44-Bit-Untergrenze für eine zufällige 13-stellige Zahl (Shannon); BZT-R32-Garantie `\|d̂ − d\| ≤ 2⁻²⁴·d` (d ≥ 2⁻¹²⁶); Schnittpunkt von fixed32 und BZT-R32 bei `d ≈ 0,002` | mit Beweisen im Buch |
| **Hier gemessen** | 13,89 → 5,50 B (2,53×); fortlaufende IDs 11,0×; niedrige Kardinalität 8,71×; BZT-30 3,75 B/Wert; C-Kern 95,2 M Schreib-/84,6 M Lesezugriffe pro Sekunde | Protokolle in `experiments/` |
| **Hypothese** | „10× auf beliebigen Daten“; Genauigkeitsgewinne von Neuro-BZT für neuronale Gewichte | **nicht als Ergebnis behauptet** |
| **Widerlegt** | die 10×/1000×-Behauptungen des früheren „BZT-1.0-Pakets“ | widerlegt in `docs/15` |

Ich veröffentliche auch, was **nicht** funktioniert hat: eine Data Race in `pack30`
(gefunden und behoben), eine inkonsistente Baseline in der ersten Prüfung und einen
Python-Prototyp, der 15× langsamer ist als der C-Kern.

## 4. Gemessene Ergebnisse

### Im Vergleich zu bestehenden Verfahren (zufällige 13-stellige Zahlen)

| Verfahren | Byte/Datensatz | Ersparnis | Lesegeschwindigkeit |
|---|---|---|---|
| text / json | 13,89 | 1,00× | — |
| gzip | 6,72 | 2,07× | — |
| xz | 6,25 | 2,22× | — |
| varint | 6,56 | 2,12× | 893k/s |
| Elias delta | 6,53 | 2,13× | 85k/s |
| Golomb-Rice | 5,62 | 2,47× | 97k/s |
| **B-Codec (Bit-Pack)** | **5,50** | **2,53×** | **1 394k/s** |

Die informationstheoretische Grenze liegt bei 5,40 Byte (43,2 Bit); der Codec liegt bei
44 Bit. Er ist gleichzeitig der kleinste **und** der schnellste der verglichenen
Verfahren.

### Wenn die Daten Struktur haben

| Daten | Als Text | B-Codec | Ersparnis |
|---|---|---|---|
| Fortlaufende IDs | 11,00 | **1,00** | **11,0×** |
| Zeitstempel (60 s) | 11,00 | **1,00** | **11,0×** |
| Preise (2 Nachkommastellen) | 6,00 | **1,75** | **3,43×** |
| 200k Datensätze, 1000 verschiedene Werte | 10,88 | **1,25** | **8,71×** |
| 10 Zahlen → 1 B-Zahl | 108 | **42** | **2,57×** |

### Festes Fensterformat (BZT-30) und ein gelerntes Modell

| Verfahren | Byte/Wert | Schreiben | Lesen |
|---|---|---|---|
| `uint32` (struct) | 4,00 | 48,4 M/s | 28,4 M/s |
| BZT-30 (Python) | 3,75 | 1,58 M/s | 1,83 M/s |
| **BZT-30 (C-Kern)** | **3,75** | **95,2 M/s** | **84,6 M/s** |

BZT-30 ist 6,25 % kleiner als `uint32` und etwa 3× kleiner als Text/JSON; der C-Kern ist
2–3× **schneller** als die `uint32`-Baseline. Ein einfacher arithmetischer Codierer mit
gelerntem Modell erreicht die empirische Entropie bis auf 1–3 % (`impl/model.py`).

## 5. BZT-R32 — das Neue der 6. Auflage

BZT-R32 ist ein 32-Bit-Zahlenformat, in dem das Vorzeichenbit zu einem **Seitenflag** wird:

- für `x ≤ 0,5` verhält es sich exakt wie float32 (`s = 0`, `d = x`);
- für `x > 0,5` speichert es den **Abstand zu 1**, also `d = 1 − x`, statt `x`.

Folgerungen, alle im Buch bewiesen:

- der relative Fehler ist durch `|d̂ − d| ≤ 2⁻²⁴ · d` (d ≥ 2⁻¹²⁶) beschränkt — gleichmäßig über den
  gesamten Definitionsbereich;
- für Werte nahe 1 ist BZT-R32 **22× genauer** als fixed32;
- für gleichverteilte Werte ist fixed32 **86× genauer** als BZT-R32;
- es wird kein zusätzliches Bit verbraucht: die Codewortzahl bleibt 2³¹.

Der Kompromiss ist bewusst gewählt und offen benannt: ein Format für Größen nahe einer
Grenze (Residuen, Wahrscheinlichkeiten, normierte Verhältnisse), **kein** universeller
Ersatz für float32. `BZT-F` verallgemeinert dieselbe Konstruktion auf ein beliebiges
ganzzahliges Intervall (Frame-of-Reference).

## 6. Wo das relevant sein kann

Ich behaupte nicht, dass dies das Gebiet der Kompression ersetzt. Das sind die Stellen, an
denen ich eine unabhängige Prüfung für sinnvoll halte:

1. **Datenengineering.** Bestellnummern, Transaktions-IDs, Zeitstempel, Preise und Hashes
   sind genau die Daten mit Struktur: 2,5–11× weniger Speicher und schnellere Übertragung,
   bei verlustfreier Rückgewinnung, die durch Tests garantiert ist.
2. **Wissenschaftliche Daten.** Arrays und Sensorströme liegen oft in einem engen
   Intervall; ein Frame-of-Reference-Format (BZT-F) ist dort die natürliche Kodierung.
   Dafür braucht es einen fairen Benchmark gegen ZFP/SZ3 auf echten Arrays — das Protokoll
   habe ich beschrieben, aber noch nicht ausgeführt.
3. **Numerisches Rechnen.** Ein Format mit gleichmäßigem *relativem* Fehler nahe 1 ist für
   Residuen und Wahrscheinlichkeiten nützlich, wo float32 genau dort Präzision verliert, wo
   der Wert am wichtigsten ist.
4. **Lehre.** Die Kern-und-Ring-Notation erklärt Stellenwertsysteme, Fehlerschranken und
   Entropie in einem einzigen Bild.

## 7. Ehrliche Grenzen

- **Die 2,5× sind eine physikalische Grenze.** Eine zufällige 13-stellige Zahl trägt
  43,2 Bit; kein Algorithmus kann das unterschreiten. Ich liege bei 44 Bit.
- **10× erfordert Struktur.** Real für fortlaufende IDs, Zeitstempel und Spalten mit wenigen
  Werten — unmöglich für Zufallsdaten. Jede Behauptung „10× auf allem“ ist falsch.
- **Keine formale Verifikation, keine Begutachtung, kein Cluster-Lauf.** Die Messungen
  entstanden auf einem 4-Kern-VPS und in einer kleinen Sandbox; dahinter steht kein HPC-
  und kein QPU-Experiment.
- **Neuro-BZT ist eine Hypothese.** Der frühere Konzeptcode verliert das Vorzeichen durch
  `abs()` und verwirft Werte über 1. Bis das behoben ist, wird keine Genauigkeitsaussage
  für neuronale Gewichte gemacht.

## 8. Tests und Reproduzierbarkeit

```bash
git clone https://github.com/bekzodjhan/Bekzodjon-Teoriyasi.git
cd Bekzodjon-Teoriyasi
./verify.sh          # alles: Python-Tests, Notation, C++, Glyphen
```

- 58 Tests in der eigenen Testsuite des Repositories; das Paket der 6. Auflage hat **27
  Tests (13 Kern + 14 Codec/QHCP) erneut ausgeführt — alle PASS**.
- CI führt `./verify.sh` bei jedem Push aus, dazu einen Codec-Smoke-Test auf drei Datensätzen.
- Jede Zahl auf dieser Seite hat ein Protokoll oder eine CSV-Datei unter `experiments/`.
- Reines Python plus eine kleine C-Datei; keine nativen Module, läuft auch auf Termux/Android.

## 9. Worum ich Sie bitte

1. **Prüfen Sie die Mathematik.** Die Beweise stehen in Kapitel 3–5 des Buches. Ist ein
   Beweis falsch, möchte ich es zuerst wissen.
2. **Wiederholen Sie die Messungen** auf Ihrer Hardware und mit Ihren Daten. Ich akzeptiere
   jedes Ergebnis, auch ein negatives.
3. **Kritisieren Sie die Format-Spezifikation** (BZT-R32 / BZT-F) und sagen Sie mir, welches
   Gebiet sie nicht abdeckt.
4. **Kooperieren Sie.** Ein gemeinsamer Benchmark gegen ZFP/SZ3/zstd auf echten
   wissenschaftlichen Arrays oder ein HPC-Zugangsantrag ist genau der nächste Schritt
   meines 90-Tage-Plans.
5. **Sagen Sie mir, wo es bricht.** Wenn eine Behauptung fällt, ziehe ich sie in der
   nächsten Auflage zurück.

## 10. Aufbau des Repositories

```
docs/                20 Kapitel: Idee, Ziele, Entropie, neue Zahlentypen, Beweise,
                     Algorithmen, Billionen-Maßstab, Benchmarks, unabhängige Prüfung, GPU
impl/                Referenz-Codec (B-Zahl, B-Zelle, B-Token), Benchmarks, 58 Tests
hpc/                 C++/OpenMP-Kern + Python-Referenz, Vergleich mit zstd/lz4/gzip
glyph/               YGÖABT: die Zahl als geometrisches Symbol (SVG/PNG) + Tests
expert/race_demo.cpp deterministische Vorführung der in pack30 gefundenen Data Race
v2-yadro-halqa/      2. Auflage: Buch, Code (bzt2/, bzt3/), Abbildungen
v6-kitob/            6. Auflage: einbändiges Buch (181 S.) + vollständiges Paket
experiments/         Messprotokoll, Umgebungsprotokolle, Rohdaten
```

## 11. Auflagen

| Auflage | Jahr | Inhalt | Wo |
|---|---|---|---|
| **6** | 2026 | „Einzelband“ — 181 S., Auflagen 1–5 in einem Buch + vollständiges Paket | [`v6-kitob/`](v6-kitob/) · [Release v6.0](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/releases/tag/v6.0) |
| 5 | 2026 | „Kern und Ring“ — 42 S. | [Release v5.0](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/releases/tag/v5.0) |
| 2 | 2026 | „Kern und Ringe“ (BZT-R) — 49 S. | [`v2-yadro-halqa/book/`](v2-yadro-halqa/book/) |
| 1 | 2026 | B-Zahl, B-Zelle, B-Token | [`docs/`](docs/) |

Zitationsmetadaten stehen in [`CITATION.cff`](CITATION.cff). Die Bücher sind auf Usbekisch;
Code, Protokolle und diese Seite sind sprachunabhängig.

## Kontakt

- GitHub Issues dieses Repositories — der bevorzugte Kanal für technische Kritik.
- E-Mail: **bekzodjhan@gmail.com**

Wenn Sie Professorin, Professor oder eine Forschungsgruppe sind und einen Weg sehen, das
sauber zu testen, schreiben Sie mir. Ich antworte auf jede Nachricht.

*Bekzodjon Xudoyberdiyev, Usbekistan, 2026.*

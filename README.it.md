# Teoria di Bekzodjon

[![CI](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/actions/workflows/ci.yml/badge.svg)](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/actions/workflows/ci.yml)

**Una teoria per impacchettare numeri a più cifre in una sola cella, e la sua implementazione funzionante.**

**Lingue:** [O'zbekcha](README.md) · [English](README.en.md) · [Русский](README.ru.md) · [中文](README.zh.md) · [日本語](README.ja.md) · [Deutsch](README.de.md) · [Español](README.es.md) · [Français](README.fr.md) · [Português](README.pt.md) · **Italiano** · [한국어](README.ko.md) · [العربية](README.ar.md) · [Türkçe](README.tr.md) · [فارسی](README.fa.md) · [हिन्दी](README.hi.md) · [Bahasa Indonesia](README.id.md)

---

## Lettera al lettore

Mi chiamo **Bekzodjon Xudoyberdiyev**. Sono un ricercatore indipendente dell'Uzbekistan,
senza affiliazione universitaria. Tutto ciò che è in questo repository è lavoro mio: la
teoria, il codice, le misure e i libri.

Cerco professori e gruppi di ricerca disposti a leggere questo materiale in modo critico, a
riprodurre le misure sul proprio hardware e a dirmi dove sbaglio. Preferisco essere
corretto piuttosto che creduto.

Il libro completo (181 pagine, 6ª edizione) è in uzbeko. Questa pagina riassume lo stesso
contenuto in italiano; tutti i numeri provengono dal codice e dai registri di misura di
questo repository.

---

## 1. Il problema

I sistemi grandi memorizzano i numeri come testo. Un identificatore d'ordine di 13 cifre,
un timestamp, un prezzo o un identificatore di transazione occupa **13,89 byte** in JSON.
Con 10¹² record sono **13,89 TB** di payload, e la maggior parte di quei byte non trasporta
informazione.

Le risposte abituali sono compressori generici (gzip 6,72 B; xz 6,25 B) o codici a lunghezza
variabile (varint 6,56 B; Elias delta 6,53 B; Golomb-Rice 5,62 B). Tutti trattano il numero
come una sequenza di byte e ignorano *che cosa* il numero è.

## 2. L'idea

Non memorizzo le cifre. Memorizzo la **posizione** del numero.

Un numero si scrive come **nucleo + anello**: un indice di nucleo e un anello che codifica
quanto il numero è vicino al confine successivo (`0,99 → 0,999 → 0,9999`). Quando l'anello si
chiude, inizia un nuovo nucleo. Si ottiene così una sola cella — un token, un indice — che
indirizza un'intera finestra di numeri:

```
100 000 000 000 .. 1 999 999 999 999  =  1,9·10¹² valori  →  41 bit
```

Una cella da 64 bit indirizza quindi **9,7 milioni** di tali finestre. Su questa idea si
appoggiano tre strati:

| Strato | Che cos'è | Dove |
|---|---|---|
| **B-codec** | impacchettamento di bit senza perdita di interi arbitrari | `impl/bcodec.py` |
| **B-numero / B-cella / B-token** | la notazione: un numero = una cella = un token breve | `impl/notation.py` |
| **BZT-R32 / BZT-F** | un **formato** numerico a 32 bit, non un compressore | `v2-yadro-halqa/`, libro cap. 4 |

## 3. Che cosa è dimostrato, misurato o ipotesi

Divido le mie affermazioni in quattro classi. È la sezione più importante di questa pagina,
perché è da qui che deve partire una revisione.

| Classe | Esempio | Stato |
|---|---|---|
| **Dimostrato** | limite inferiore di 44 bit per un numero casuale di 13 cifre (Shannon); garanzia BZT-R32 `\|d̂ − d\| ≤ 2⁻²⁴·d` (d ≥ 2⁻¹²⁶); incrocio tra fixed32 e BZT-R32 in `d ≈ 0,002` | con dimostrazioni nel libro |
| **Misurato qui** | 13,89 → 5,50 B (2,53×); ID sequenziali 11,0×; bassa cardinalità 8,71×; BZT-30 3,75 B/valore; nucleo C 95,2 M scritture/s, 84,6 M letture/s | registri in `experiments/` |
| **Ipotesi** | «10× su dati arbitrari»; guadagni di precisione di Neuro-BZT per pesi neurali | **non rivendicato come risultato** |
| **Confutato** | le affermazioni 10×/1000× del vecchio «pacchetto BZT 1.0» | confutato in `docs/15` |

Pubblico anche ciò che **non** ha funzionato: una corsa critica in `pack30` (trovata e
corretta), una baseline incoerente nella prima revisione e un prototipo Python 15× più lento
del nucleo C.

## 4. Risultati misurati

### Rispetto agli algoritmi esistenti (numeri casuali di 13 cifre)

| Metodo | byte/record | Risparmio | Lettura |
|---|---|---|---|
| text / json | 13,89 | 1,00× | — |
| gzip | 6,72 | 2,07× | — |
| xz | 6,25 | 2,22× | — |
| varint | 6,56 | 2,12× | 893k/s |
| Elias delta | 6,53 | 2,13× | 85k/s |
| Golomb-Rice | 5,62 | 2,47× | 97k/s |
| **B-codec (bit-pack)** | **5,50** | **2,53×** | **1 394k/s** |

Il limite informazionale è 5,40 byte (43,2 bit); il codec sta a 44 bit. È al tempo stesso il
più piccolo **e** il più veloce dei metodi confrontati.

### Quando i dati hanno struttura

| Dati | Testo | B-codec | Risparmio |
|---|---|---|---|
| ID sequenziali | 11,00 | **1,00** | **11,0×** |
| Timestamp (60 s) | 11,00 | **1,00** | **11,0×** |
| Prezzi (2 decimali) | 6,00 | **1,75** | **3,43×** |
| 200k record, 1000 valori distinti | 10,88 | **1,25** | **8,71×** |
| 10 numeri → 1 B-numero | 108 | **42** | **2,57×** |

### Formato a finestra fissa (BZT-30) e modello appreso

| Metodo | byte/valore | Scrittura | Lettura |
|---|---|---|---|
| `uint32` (struct) | 4,00 | 48,4 M/s | 28,4 M/s |
| BZT-30 (Python) | 3,75 | 1,58 M/s | 1,83 M/s |
| **BZT-30 (nucleo C)** | **3,75** | **95,2 M/s** | **84,6 M/s** |

BZT-30 è il 6,25 % più piccolo di `uint32` e circa 3× più piccolo di testo/JSON; il nucleo C
è 2–3× **più veloce** della baseline `uint32`. Un semplice codificatore aritmetico con modello
appreso raggiunge l'entropia empirica entro l'1–3 % (`impl/model.py`).

## 5. BZT-R32: la novità della 6ª edizione

BZT-R32 è un formato numerico a 32 bit in cui il bit di segno diventa un **flag di lato**:

- per `x ≤ 0,5` si comporta esattamente come float32 (`s = 0`, `d = x`);
- per `x > 0,5` memorizza la **distanza da 1**, `d = 1 − x`, invece di `x`.

Conseguenze, tutte dimostrate nel libro:

- l'errore relativo è limitato da `|d̂ − d| ≤ 2⁻²⁴ · d` (d ≥ 2⁻¹²⁶), uniformemente su tutto il dominio;
- per valori vicini a 1, BZT-R32 è **22× più preciso** di fixed32;
- per valori uniformemente distribuiti, fixed32 è **86× più preciso** di BZT-R32;
- non si spende alcun bit aggiuntivo: il numero di codici resta 2³¹.

Il compromesso è deliberato e dichiarato apertamente: è un formato per grandezze che vivono
vicino a un confine (residui, probabilità, rapporti normalizzati), **non** un sostituto
universale di float32. `BZT-F` generalizza la stessa costruzione a un intervallo intero
arbitrario (frame-of-reference).

## 6. Dove può contare

Non affermo che questo sostituisca la compressione come disciplina. Questi sono i punti che,
a mio parere, meritano una verifica indipendente:

1. **Ingegneria dei dati.** ID di ordini e transazioni, timestamp, prezzi e hash sono
   esattamente i dati con struttura: 2,5–11× meno spazio e trasferimento più rapido, con
   andata e ritorno senza perdita garantita dai test.
2. **Dati scientifici.** Array e flussi di sensori vivono spesso in un intervallo stretto; un
   formato frame-of-reference (BZT-F) è la loro codifica naturale. Serve un benchmark equo
   contro ZFP/SZ3 su array reali: ho scritto il protocollo, non l'ho ancora eseguito.
3. **Calcolo numerico.** Un formato con errore *relativo* uniforme vicino a 1 è utile per
   residui e probabilità, dove float32 perde precisione proprio dove il valore conta.
4. **Didattica.** La notazione nucleo-anello spiega sistemi posizionali, limiti d'errore ed
   entropia in un'unica immagine.

## 7. Limiti onesti

- **Il 2,5× è un limite fisico.** Un numero casuale di 13 cifre porta 43,2 bit; nessun
  algoritmo può scendere sotto. Io sono a 44 bit.
- **Il 10× richiede struttura.** È reale per ID sequenziali, timestamp e colonne a bassa
  cardinalità — impossibile su dati casuali. Qualsiasi affermazione di «10× su tutto» è falsa.
- **Nessuna verifica formale, nessuna revisione tra pari, nessun cluster.** Le misure sono
  state fatte su un VPS a 4 core e in una piccola sandbox; non c'è dietro alcun esperimento
  HPC né QPU.
- **Neuro-BZT è un'ipotesi.** Il precedente codice concettuale perde il segno con `abs()` e
  scarta i valori sopra 1. Finché non è corretto, non si afferma nulla sulla precisione dei
  pesi neurali.

## 8. Test e riproducibilità

```bash
git clone https://github.com/bekzodjhan/Bekzodjon-Teoriyasi.git
cd Bekzodjon-Teoriyasi
./verify.sh          # tutto: test Python, notazione, C++, glifi
```

- 58 test nella suite propria del repository; il pacchetto della 6ª edizione ha rieseguito
  **27 test (13 nucleo + 14 codec/QHCP) — tutti PASS**.
- La CI esegue `./verify.sh` a ogni push, più uno smoke test del codec su tre dataset.
- Ogni numero di questa pagina ha un registro o un CSV in `experiments/`.
- Python puro + un piccolo file C; nessun modulo nativo, funziona anche su Termux/Android.

## 9. Che cosa vi chiedo

1. **Rivedete la matematica.** Le dimostrazioni sono nei capitoli 3–5 del libro. Se una è
   sbagliata, voglio saperlo per primo.
2. **Riproducete le misure** sul vostro hardware e con i vostri dati. Accetto qualsiasi
   risultato, anche negativo.
3. **Criticate la specifica del formato** (BZT-R32 / BZT-F) e ditemi quale dominio non copre.
4. **Collaborate.** Un benchmark congiunto contro ZFP/SZ3/zstd su array scientifici reali, o
   una richiesta di accesso HPC, è esattamente il passo successivo del mio piano di 90 giorni.
5. **Ditemi dove si rompe.** Se un'affermazione cade, la ritiro nell'edizione successiva.

## 10. Struttura del repository

```
docs/                20 capitoli: idea, obiettivi, entropia, nuovi tipi di numero,
                     dimostrazioni, algoritmi, scala del trilione, benchmark, audit, GPU
impl/                codec di riferimento (B-numero, B-cella, B-token), benchmark, 58 test
hpc/                 nucleo C++/OpenMP + riferimento Python, confronto con zstd/lz4/gzip
glyph/               YGÖABT: il numero come simbolo geometrico (SVG/PNG) + test
expert/race_demo.cpp dimostrazione deterministica della corsa critica di pack30
v2-yadro-halqa/      2ª edizione: libro, codice (bzt2/, bzt3/), figure
v6-kitob/            6ª edizione: volume unico (181 p.) + pacchetto completo
experiments/         protocollo di misura, registri d'ambiente, risultati grezzi
```

## 11. Edizioni

| Edizione | Anno | Contenuto | Dove |
|---|---|---|---|
| **6** | 2026 | «Volume unico» — 181 p., edizioni 1–5 in un libro + pacchetto completo | [`v6-kitob/`](v6-kitob/) · [release v6.0](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/releases/tag/v6.0) |
| 5 | 2026 | «Nucleo e anello» — 42 p. | [release v5.0](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/releases/tag/v5.0) |
| 2 | 2026 | «Nucleo e anelli» (BZT-R) — 49 p. | [`v2-yadro-halqa/book/`](v2-yadro-halqa/book/) |
| 1 | 2026 | B-numero, B-cella, B-token | [`docs/`](docs/) |

I metadati di citazione sono in [`CITATION.cff`](CITATION.cff). I libri sono in uzbeko; il
codice, i registri e questa pagina sono indipendenti dalla lingua.

## Contatti

- GitHub Issues di questo repository: il canale preferito per la critica tecnica.
- Email: **bekzodjhan@gmail.com**

Se siete professori o un gruppo di ricerca e vedete un modo per testare questo lavoro come
si deve, scrivetemi. Rispondo a ogni messaggio.

*Bekzodjon Xudoyberdiyev, Uzbekistan, 2026.*

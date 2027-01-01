# Théorie de Bekzodjon

[![CI](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/actions/workflows/ci.yml/badge.svg)](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/actions/workflows/ci.yml)

**Une théorie pour ranger des nombres à plusieurs chiffres dans une seule cellule, et son implémentation fonctionnelle.**

**Langues :** [O'zbekcha](README.md) · [English](README.en.md) · [Русский](README.ru.md) · [中文](README.zh.md) · [日本語](README.ja.md) · [Deutsch](README.de.md) · [Español](README.es.md) · **Français** · [Português](README.pt.md) · [Italiano](README.it.md) · [한국어](README.ko.md) · [العربية](README.ar.md) · [Türkçe](README.tr.md) · [فارسی](README.fa.md) · [हिन्दी](README.hi.md) · [Bahasa Indonesia](README.id.md)

---

## Lettre au lecteur

Je m'appelle **Bekzodjon Xudoyberdiyev**. Je suis un chercheur indépendant d'Ouzbékistan,
sans affiliation universitaire. Tout ce que contient ce dépôt est mon propre travail : la
théorie, le code, les mesures et les livres.

Je cherche des professeurs et des équipes de recherche prêts à lire ce matériel de façon
critique, à reproduire les mesures sur leur propre matériel et à me dire où je me trompe.
Je préfère être corrigé qu'être cru.

Le livre complet (181 pages, 6ᵉ édition) est en ouzbek. Cette page en résume le contenu en
français ; tous les chiffres proviennent du code et des journaux de mesure de ce dépôt.

---

## 1. Le problème

Les grands systèmes stockent les nombres sous forme de texte. Un identifiant de commande de
13 chiffres, un horodatage, un prix ou un identifiant de transaction occupe **13,89 octets**
en JSON. Pour 10¹² enregistrements, cela fait **13,89 To** de charge utile, dont la majorité
des octets ne transporte aucune information.

Les réponses habituelles sont des compresseurs génériques (gzip 6,72 o ; xz 6,25 o) ou des
codes à longueur variable (varint 6,56 o ; Elias delta 6,53 o ; Golomb-Rice 5,62 o). Tous
traitent le nombre comme une chaîne d'octets et ignorent *ce qu'est* le nombre.

## 2. L'idée

Je ne stocke pas les chiffres. Je stocke la **position** du nombre.

Un nombre s'écrit **noyau + anneau** : un indice de noyau et un anneau qui code la proximité
du nombre avec la frontière suivante (`0,99 → 0,999 → 0,9999`). Quand l'anneau se referme,
un nouveau noyau commence. On obtient ainsi une seule cellule — un jeton, un indice — qui
adresse toute une fenêtre de nombres :

```
100 000 000 000 .. 1 999 999 999 999  =  1,9·10¹² valeurs  →  41 bits
```

Une cellule de 64 bits adresse donc **9,7 millions** de telles fenêtres. Trois couches
reposent sur cette idée :

| Couche | Ce que c'est | Où |
|---|---|---|
| **B-codec** | empaquetage binaire sans perte d'entiers quelconques | `impl/bcodec.py` |
| **B-nombre / B-cellule / B-jeton** | la notation : un nombre = une cellule = un jeton court | `impl/notation.py` |
| **BZT-R32 / BZT-F** | un **format** numérique de 32 bits, pas un compresseur | `v2-yadro-halqa/`, livre chap. 4 |

## 3. Ce qui est démontré, mesuré ou hypothétique

Je classe mes affirmations en quatre catégories. C'est la section la plus importante de
cette page, car c'est là que doit commencer une évaluation.

| Catégorie | Exemple | Statut |
|---|---|---|
| **Démontré** | borne inférieure de 44 bits pour un nombre aléatoire de 13 chiffres (Shannon) ; garantie BZT-R32 `\|d̂ − d\| ≤ 2⁻²⁴·d` (d ≥ 2⁻¹²⁶) ; croisement de fixed32 et BZT-R32 en `d ≈ 0,002` | démonstrations dans le livre |
| **Mesuré ici** | 13,89 → 5,50 o (2,53×) ; identifiants séquentiels 11,0× ; faible cardinalité 8,71× ; BZT-30 3,75 o/valeur ; noyau C 95,2 M écritures/s, 84,6 M lectures/s | journaux dans `experiments/` |
| **Hypothèse** | « 10× sur des données quelconques » ; gains de précision de Neuro-BZT pour les poids de réseaux | **non revendiqué comme résultat** |
| **Réfuté** | les affirmations 10×/1000× de l'ancien « paquet BZT 1.0 » | réfuté dans `docs/15` |

Je publie aussi ce qui n'a **pas** marché : une course de données dans `pack30` (trouvée et
corrigée), une référence incohérente lors du premier audit, et un prototype Python 15× plus
lent que le noyau C.

## 4. Résultats mesurés

### Face aux algorithmes existants (nombres aléatoires de 13 chiffres)

| Méthode | octets/enregistrement | Gain | Lecture |
|---|---|---|---|
| text / json | 13,89 | 1,00× | — |
| gzip | 6,72 | 2,07× | — |
| xz | 6,25 | 2,22× | — |
| varint | 6,56 | 2,12× | 893k/s |
| Elias delta | 6,53 | 2,13× | 85k/s |
| Golomb-Rice | 5,62 | 2,47× | 97k/s |
| **B-codec (bit-pack)** | **5,50** | **2,53×** | **1 394k/s** |

La limite informationnelle est de 5,40 octets (43,2 bits) ; le codec se situe à 44 bits.
Il est à la fois le plus petit **et** le plus rapide des méthodes comparées.

### Quand les données ont une structure

| Données | Texte | B-codec | Gain |
|---|---|---|---|
| Identifiants séquentiels | 11,00 | **1,00** | **11,0×** |
| Horodatages (60 s) | 11,00 | **1,00** | **11,0×** |
| Prix (2 décimales) | 6,00 | **1,75** | **3,43×** |
| 200k enregistrements, 1000 valeurs | 10,88 | **1,25** | **8,71×** |
| 10 nombres → 1 B-nombre | 108 | **42** | **2,57×** |

### Format à fenêtre fixe (BZT-30) et modèle appris

| Méthode | octets/valeur | Écriture | Lecture |
|---|---|---|---|
| `uint32` (struct) | 4,00 | 48,4 M/s | 28,4 M/s |
| BZT-30 (Python) | 3,75 | 1,58 M/s | 1,83 M/s |
| **BZT-30 (noyau C)** | **3,75** | **95,2 M/s** | **84,6 M/s** |

BZT-30 est 6,25 % plus petit que `uint32` et environ 3× plus petit que texte/JSON ; le noyau
C est 2–3× **plus rapide** que la référence `uint32`. Un codeur arithmétique simple avec
modèle appris atteint l'entropie empirique à 1–3 % près (`impl/model.py`).

## 5. BZT-R32 : la nouveauté de la 6ᵉ édition

BZT-R32 est un format numérique de 32 bits où le bit de signe devient un **drapeau de côté** :

- pour `x ≤ 0,5`, il se comporte exactement comme float32 (`s = 0`, `d = x`) ;
- pour `x > 0,5`, il stocke la **distance à 1**, `d = 1 − x`, au lieu de `x`.

Conséquences, toutes démontrées dans le livre :

- l'erreur relative est bornée par `|d̂ − d| ≤ 2⁻²⁴ · d` (d ≥ 2⁻¹²⁶), uniformément sur tout le domaine ;
- pour les valeurs proches de 1, BZT-R32 est **22× plus précis** que fixed32 ;
- pour des valeurs uniformément réparties, fixed32 est **86× plus précis** que BZT-R32 ;
- aucun bit supplémentaire n'est dépensé : le nombre de codes reste 2³¹.

Le compromis est assumé et annoncé : c'est un format pour des grandeurs proches d'une
frontière (résidus, probabilités, rapports normalisés), **pas** un remplacement universel de
float32. `BZT-F` généralise la même construction à un intervalle entier quelconque
(frame-of-reference).

## 6. Où cela peut compter

Je ne prétends pas remplacer la compression en tant que discipline. Voici les points qui
méritent, à mon avis, un test indépendant :

1. **Ingénierie des données.** Identifiants de commandes et de transactions, horodatages,
   prix et hachages sont précisément les données structurées : 2,5–11× moins de stockage et
   transfert plus rapide, avec un aller-retour sans perte garanti par les tests.
2. **Données scientifiques.** Les tableaux et flux de capteurs tiennent souvent dans un
   intervalle étroit ; un format frame-of-reference (BZT-F) est leur codage naturel. Il faut
   un benchmark équitable face à ZFP/SZ3 sur des tableaux réels : j'ai écrit le protocole,
   je ne l'ai pas encore exécuté.
3. **Calcul numérique.** Un format à erreur *relative* uniforme près de 1 est utile pour les
   résidus et les probabilités, là où float32 perd sa précision précisément quand la valeur
   compte le plus.
4. **Enseignement.** La notation noyau-anneau explique les systèmes positionnels, les bornes
   d'erreur et l'entropie en une seule image.

## 7. Limites honnêtes

- **Le 2,5× est une limite physique.** Un nombre aléatoire de 13 chiffres porte 43,2 bits ;
  aucun algorithme ne peut descendre en dessous. Je suis à 44 bits.
- **Le 10× exige de la structure.** C'est réel pour les identifiants séquentiels, les
  horodatages et les colonnes à faible cardinalité — impossible sur des données aléatoires.
  Toute affirmation de « 10× sur tout » est fausse.
- **Pas de vérification formelle, pas de relecture par les pairs, pas de calcul sur
  cluster.** Les mesures ont été faites sur un VPS à 4 cœurs et un petit bac à sable ;
  il n'y a derrière ni expérience HPC ni QPU.
- **Neuro-BZT est une hypothèse.** Le code conceptuel précédent perd le signe avec `abs()` et
  écarte les valeurs supérieures à 1. Tant que ce n'est pas corrigé, aucune affirmation de
  précision sur les poids de réseaux n'est faite.

## 8. Tests et reproductibilité

```bash
git clone https://github.com/bekzodjhan/Bekzodjon-Teoriyasi.git
cd Bekzodjon-Teoriyasi
./verify.sh          # tout : tests Python, notation, C++, glyphes
```

- 58 tests dans la suite propre du dépôt ; le paquet de la 6ᵉ édition a relancé **27 tests
  (13 noyau + 14 codec/QHCP) — tous PASS**.
- La CI exécute `./verify.sh` à chaque push, plus un test de fumée du codec sur trois jeux.
- Chaque chiffre de cette page a un journal ou un CSV dans `experiments/`.
- Python pur + un petit fichier C ; aucun module natif, fonctionne aussi sur Termux/Android.

## 9. Ce que je vous demande

1. **Relisez les mathématiques.** Les démonstrations sont aux chapitres 3–5 du livre. Si
   l'une est fausse, je veux le savoir en premier.
2. **Reproduisez les mesures** sur votre matériel et vos données. J'accepte tout résultat,
   y compris négatif.
3. **Critiquez la spécification du format** (BZT-R32 / BZT-F) et dites-moi quel domaine il
   ne couvre pas.
4. **Collaborez.** Un benchmark commun face à ZFP/SZ3/zstd sur de vrais tableaux
   scientifiques, ou une demande d'accès HPC, est exactement la prochaine étape de mon plan
   de 90 jours.
5. **Dites-moi où ça casse.** Si une affirmation tombe, je la retire dans l'édition suivante.

## 10. Structure du dépôt

```
docs/                20 chapitres : idée, objectifs, entropie, nouveaux types de nombres,
                     démonstrations, algorithmes, échelle du billion, benchmarks, audit, GPU
impl/                codec de référence (B-nombre, B-cellule, B-jeton), benchmarks, 58 tests
hpc/                 noyau C++/OpenMP + référence Python, comparaison avec zstd/lz4/gzip
glyph/               YGÖABT : le nombre comme symbole géométrique (SVG/PNG) + tests
expert/race_demo.cpp démonstration déterministe de la course de données de pack30
v2-yadro-halqa/      2ᵉ édition : livre, code (bzt2/, bzt3/), figures
v6-kitob/            6ᵉ édition : tome unique (181 p.) + paquet complet
experiments/         protocole de mesure, journaux d'environnement, résultats bruts
```

## 11. Éditions

| Édition | Année | Contenu | Où |
|---|---|---|---|
| **6** | 2026 | « Tome unique » — 181 p., éditions 1–5 en un livre + paquet complet | [`v6-kitob/`](v6-kitob/) · [release v6.0](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/releases/tag/v6.0) |
| 5 | 2026 | « Noyau et anneau » — 42 p. | [release v5.0](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/releases/tag/v5.0) |
| 2 | 2026 | « Noyau et anneaux » (BZT-R) — 49 p. | [`v2-yadro-halqa/book/`](v2-yadro-halqa/book/) |
| 1 | 2026 | B-nombre, B-cellule, B-jeton | [`docs/`](docs/) |

Les métadonnées de citation sont dans [`CITATION.cff`](CITATION.cff). Les livres sont en
ouzbek ; le code, les journaux et cette page sont indépendants de la langue.

## Contact

- GitHub Issues de ce dépôt : le canal privilégié pour la critique technique.
- Courriel : **bekzodjhan@gmail.com**

Si vous êtes professeur ou une équipe de recherche et que vous voyez comment tester cela
correctement, écrivez-moi. Je réponds à chaque message.

*Bekzodjon Xudoyberdiyev, Ouzbékistan, 2026.*

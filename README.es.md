# Teoría de Bekzodjon

[![CI](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/actions/workflows/ci.yml/badge.svg)](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/actions/workflows/ci.yml)

**Una teoría para empaquetar números de varios dígitos en una sola celda, y su implementación funcional.**

**Idiomas:** [O'zbekcha](README.md) · [English](README.en.md) · [Русский](README.ru.md) · [中文](README.zh.md) · [日本語](README.ja.md) · [Deutsch](README.de.md) · **Español** · [Français](README.fr.md) · [Português](README.pt.md) · [Italiano](README.it.md) · [한국어](README.ko.md) · [العربية](README.ar.md) · [Türkçe](README.tr.md) · [فارسی](README.fa.md) · [हिन्दी](README.hi.md) · [Bahasa Indonesia](README.id.md)

---

## Carta al lector

Me llamo **Bekzodjon Xudoyberdiyev**. Soy un investigador independiente de Uzbekistán,
sin afiliación universitaria. Todo lo que hay en este repositorio es trabajo propio: la
teoría, el código, las mediciones y los libros.

Busco profesores y grupos de investigación dispuestos a leer este material de forma
crítica, a reproducir las mediciones con su propio hardware y a decirme dónde me
equivoco. Prefiero que me corrijan a que me crean.

El libro completo (181 páginas, 6.ª edición) está en uzbeko. Esta página resume el mismo
contenido en español; todas las cifras provienen del código y de los registros de medición
de este repositorio.

---

## 1. El problema

Los sistemas grandes guardan números como texto. Un identificador de pedido de 13 dígitos,
una marca de tiempo, un precio o un identificador de transacción ocupa **13,89 bytes** en
JSON. Con 10¹² registros son **13,89 TB** de carga útil, y la mayor parte de esos bytes no
transporta información.

Las respuestas habituales son compresores genéricos (gzip 6,72 B; xz 6,25 B) o códigos de
longitud variable (varint 6,56 B; Elias delta 6,53 B; Golomb-Rice 5,62 B). Todos tratan el
número como una cadena de bytes e ignoran *qué es* el número.

## 2. La idea

No guardo los dígitos. Guardo la **posición** del número.

Un número se escribe como **núcleo + anillo**: un índice de núcleo y un anillo que codifica
qué tan cerca está el número del siguiente límite (`0,99 → 0,999 → 0,9999`). Cuando el
anillo se cierra, empieza un nuevo núcleo. Así se obtiene una sola celda —un token, un
índice— que direcciona toda una ventana de números:

```
100 000 000 000 .. 1 999 999 999 999  =  1,9·10¹² valores  →  41 bits
```

Una celda de 64 bits direcciona por tanto **9,7 millones** de esas ventanas. Sobre esa idea
hay tres capas:

| Capa | Qué es | Dónde |
|---|---|---|
| **B-codec** | empaquetado de bits sin pérdida de enteros arbitrarios | `impl/bcodec.py` |
| **B-número / B-celda / B-token** | la notación: un número = una celda = un token corto | `impl/notation.py` |
| **BZT-R32 / BZT-F** | un **formato** numérico de 32 bits, no un compresor | `v2-yadro-halqa/`, libro cap. 4 |

## 3. Qué está demostrado, qué está medido y qué es hipótesis

Divido mis afirmaciones en cuatro clases. Es la sección más importante de esta página,
porque es donde debe empezar una revisión.

| Clase | Ejemplo | Estado |
|---|---|---|
| **Demostrado** | cota inferior de 44 bits para un número aleatorio de 13 dígitos (Shannon); garantía de BZT-R32 `\|d̂ − d\| ≤ 2⁻²⁴·d` (d ≥ 2⁻¹²⁶); cruce de fixed32 y BZT-R32 en `d ≈ 0,002` | con demostraciones en el libro |
| **Medido aquí** | 13,89 → 5,50 B (2,53×); IDs secuenciales 11,0×; baja cardinalidad 8,71×; BZT-30 3,75 B/valor; núcleo C 95,2 M escrituras/s y 84,6 M lecturas/s | registros en `experiments/` |
| **Hipótesis** | «10× sobre datos arbitrarios»; mejoras de precisión de Neuro-BZT para pesos neuronales | **no se afirma como resultado** |
| **Refutado** | las afirmaciones de 10×/1000× del antiguo «paquete BZT 1.0» | refutado en `docs/15` |

También publico lo que **no** funcionó: una condición de carrera en `pack30` (encontrada y
corregida), una línea base inconsistente en la primera auditoría y un prototipo en Python
15× más lento que el núcleo en C.

## 4. Resultados medidos

### Frente a algoritmos existentes (números aleatorios de 13 dígitos)

| Método | bytes/registro | Ahorro | Lectura |
|---|---|---|---|
| text / json | 13,89 | 1,00× | — |
| gzip | 6,72 | 2,07× | — |
| xz | 6,25 | 2,22× | — |
| varint | 6,56 | 2,12× | 893k/s |
| Elias delta | 6,53 | 2,13× | 85k/s |
| Golomb-Rice | 5,62 | 2,47× | 97k/s |
| **B-codec (bit-pack)** | **5,50** | **2,53×** | **1 394k/s** |

El límite teórico de la información es 5,40 bytes (43,2 bits); el códec está en 44 bits. Es
a la vez el más pequeño **y** el más rápido de los métodos comparados.

### Cuando los datos tienen estructura

| Datos | Texto | B-codec | Ahorro |
|---|---|---|---|
| IDs secuenciales | 11,00 | **1,00** | **11,0×** |
| Marcas de tiempo (60 s) | 11,00 | **1,00** | **11,0×** |
| Precios (2 decimales) | 6,00 | **1,75** | **3,43×** |
| 200k registros, 1000 valores distintos | 10,88 | **1,25** | **8,71×** |
| 10 números → 1 B-número | 108 | **42** | **2,57×** |

### Formato de ventana fija (BZT-30) y modelo aprendido

| Método | bytes/valor | Escritura | Lectura |
|---|---|---|---|
| `uint32` (struct) | 4,00 | 48,4 M/s | 28,4 M/s |
| BZT-30 (Python) | 3,75 | 1,58 M/s | 1,83 M/s |
| **BZT-30 (núcleo C)** | **3,75** | **95,2 M/s** | **84,6 M/s** |

BZT-30 es un 6,25 % más pequeño que `uint32` y unas 3× más pequeño que texto/JSON; el núcleo
en C es 2–3× **más rápido** que la línea base `uint32`. Un codificador aritmético simple con
modelo aprendido alcanza la entropía empírica con un margen del 1–3 % (`impl/model.py`).

## 5. BZT-R32: lo nuevo de la 6.ª edición

BZT-R32 es un formato numérico de 32 bits en el que el bit de signo se convierte en una
**bandera de lado**:

- para `x ≤ 0,5` se comporta exactamente como float32 (`s = 0`, `d = x`);
- para `x > 0,5` guarda la **distancia a 1**, `d = 1 − x`, en lugar de `x`.

Consecuencias, todas demostradas en el libro:

- el error relativo está acotado por `|d̂ − d| ≤ 2⁻²⁴ · d` (d ≥ 2⁻¹²⁶), de forma uniforme en todo el dominio;
- para valores cercanos a 1, BZT-R32 es **22× más preciso** que fixed32;
- para valores uniformemente distribuidos, fixed32 es **86× más preciso** que BZT-R32;
- no se gasta ningún bit extra: el número de códigos sigue siendo 2³¹.

El compromiso es deliberado y se declara abiertamente: es un formato para magnitudes que
viven cerca de un límite (residuos, probabilidades, cocientes normalizados), **no** un
sustituto universal de float32. `BZT-F` generaliza la misma construcción a un intervalo
entero arbitrario (frame-of-reference).

## 6. Dónde puede importar

No afirmo que esto sustituya a la compresión como disciplina. Estos son los puntos donde
creo que merece una prueba independiente:

1. **Ingeniería de datos.** IDs de pedidos y transacciones, marcas de tiempo, precios y
   hashes son exactamente los datos con estructura: 2,5–11× menos almacenamiento y
   transferencia más rápida, con ida y vuelta sin pérdida garantizada por tests.
2. **Datos científicos.** Los arreglos y flujos de sensores suelen vivir en un intervalo
   estrecho; un formato frame-of-reference (BZT-F) es su codificación natural. Hace falta un
   benchmark justo contra ZFP/SZ3 sobre arreglos reales: he escrito el protocolo, aún no lo
   he ejecutado.
3. **Cálculo numérico.** Un formato con error *relativo* uniforme cerca de 1 es útil para
   residuos y probabilidades, donde float32 pierde precisión justo donde el valor importa.
4. **Docencia.** La notación núcleo-anillo explica sistemas posicionales, cotas de error y
   entropía en una sola imagen.

## 7. Límites honestos

- **El 2,5× es un límite físico.** Un número aleatorio de 13 dígitos transporta 43,2 bits;
  ningún algoritmo puede superarlo. Yo estoy en 44 bits.
- **El 10× exige estructura.** Es real para IDs secuenciales, marcas de tiempo y columnas de
  baja cardinalidad, e imposible para datos aleatorios. Cualquier afirmación de «10× en todo»
  es falsa.
- **Sin verificación formal, sin revisión por pares, sin clúster.** Las mediciones se hicieron
  en un VPS de 4 núcleos y un sandbox pequeño; no hay detrás experimento HPC ni QPU.
- **Neuro-BZT es una hipótesis.** El código conceptual anterior pierde el signo con `abs()` y
  descarta valores mayores que 1. Mientras eso no se corrija, no se afirma nada sobre la
  precisión de pesos neuronales.

## 8. Tests y reproducibilidad

```bash
git clone https://github.com/bekzodjhan/Bekzodjon-Teoriyasi.git
cd Bekzodjon-Teoriyasi
./verify.sh          # todo: tests de Python, notación, C++, glifos
```

- 58 tests en la suite propia del repositorio; el paquete de la 6.ª edición volvió a ejecutar
  **27 tests (13 núcleo + 14 códec/QHCP) — todos PASS**.
- CI ejecuta `./verify.sh` en cada push, más una prueba de humo del códec en tres conjuntos.
- Cada cifra de esta página tiene un registro o CSV en `experiments/`.
- Python puro + un pequeño archivo C; sin módulos nativos, funciona también en Termux/Android.

## 9. Qué le pido

1. **Revise las matemáticas.** Las demostraciones están en los capítulos 3–5 del libro. Si una
   es falsa, quiero saberlo primero.
2. **Reproduzca las mediciones** con su hardware y sus datos. Acepto cualquier resultado,
   incluido el negativo.
3. **Critique la especificación del formato** (BZT-R32 / BZT-F) y dígame qué dominio no cubre.
4. **Colabore.** Un benchmark conjunto contra ZFP/SZ3/zstd sobre arreglos científicos reales,
   o una solicitud de acceso a HPC, es exactamente el siguiente paso de mi plan de 90 días.
5. **Dígame dónde se rompe.** Si una afirmación cae, la retiro en la siguiente edición.

## 10. Estructura del repositorio

```
docs/                20 capítulos: idea, objetivos, entropía, nuevos tipos de número,
                     demostraciones, algoritmos, escala del billón, benchmarks, auditoría, GPU
impl/                códec de referencia (B-número, B-celda, B-token), benchmarks, 58 tests
hpc/                 núcleo C++/OpenMP + referencia en Python, comparación con zstd/lz4/gzip
glyph/               YGÖABT: el número como símbolo geométrico (SVG/PNG) + tests
expert/race_demo.cpp demostración determinista de la condición de carrera de pack30
v2-yadro-halqa/      2.ª edición: libro, código (bzt2/, bzt3/), figuras
v6-kitob/            6.ª edición: tomo único (181 p.) + paquete completo
experiments/         protocolo de medición, registros de entorno, resultados crudos
```

## 11. Ediciones

| Edición | Año | Contenido | Dónde |
|---|---|---|---|
| **6** | 2026 | «Tomo único» — 181 p., ediciones 1–5 en un libro + paquete completo | [`v6-kitob/`](v6-kitob/) · [release v6.0](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/releases/tag/v6.0) |
| 5 | 2026 | «Núcleo y anillo» — 42 p. | [release v5.0](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/releases/tag/v5.0) |
| 2 | 2026 | «Núcleo y anillos» (BZT-R) — 49 p. | [`v2-yadro-halqa/book/`](v2-yadro-halqa/book/) |
| 1 | 2026 | B-número, B-celda, B-token | [`docs/`](docs/) |

Los metadatos de citación están en [`CITATION.cff`](CITATION.cff). Los libros están en
uzbeko; el código, los registros y esta página son independientes del idioma.

## Contacto

- GitHub Issues de este repositorio: el canal preferido para la crítica técnica.
- Correo: **bekzodjhan@gmail.com**

Si usted es profesor o forma parte de un grupo de investigación y ve una forma de probar
esto correctamente, escríbame. Respondo a todos los mensajes.

*Bekzodjon Xudoyberdiyev, Uzbekistán, 2026.*

# Teoria de Bekzodjon

[![CI](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/actions/workflows/ci.yml/badge.svg)](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/actions/workflows/ci.yml)

**Uma teoria para empacotar números de vários dígitos em uma única célula, e sua implementação funcional.**

**Idiomas:** [O'zbekcha](README.md) · [English](README.en.md) · [Русский](README.ru.md) · [中文](README.zh.md) · [日本語](README.ja.md) · [Deutsch](README.de.md) · [Español](README.es.md) · [Français](README.fr.md) · **Português** · [Italiano](README.it.md) · [한국어](README.ko.md) · [العربية](README.ar.md) · [Türkçe](README.tr.md) · [فارسی](README.fa.md) · [हिन्दी](README.hi.md) · [Bahasa Indonesia](README.id.md)

---

## Carta ao leitor

Meu nome é **Bekzodjon Xudoyberdiyev**. Sou um pesquisador independente do Uzbequistão,
sem vínculo universitário. Tudo neste repositório é trabalho próprio: a teoria, o código,
as medições e os livros.

Procuro professores e grupos de pesquisa dispostos a ler este material de forma crítica,
reproduzir as medições em seu próprio hardware e dizer onde estou errado. Prefiro ser
corrigido a ser acreditado.

O livro completo (181 páginas, 6ª edição) está em uzbeque. Esta página resume o mesmo
conteúdo em português; todos os números vêm do código e dos registros de medição deste
repositório.

---

## 1. O problema

Sistemas grandes guardam números como texto. Um identificador de pedido de 13 dígitos, um
timestamp, um preço ou um identificador de transação ocupa **13,89 bytes** em JSON. Com 10¹²
registros são **13,89 TB** de carga útil, e a maior parte desses bytes não carrega informação.

As respostas usuais são compressores genéricos (gzip 6,72 B; xz 6,25 B) ou códigos de
comprimento variável (varint 6,56 B; Elias delta 6,53 B; Golomb-Rice 5,62 B). Todos tratam o
número como uma cadeia de bytes e ignoram *o que* o número é.

## 2. A ideia

Não guardo os dígitos. Guardo a **posição** do número.

Um número é escrito como **núcleo + anel**: um índice de núcleo e um anel que codifica quão
perto o número está da próxima fronteira (`0,99 → 0,999 → 0,9999`). Quando o anel se fecha,
começa um novo núcleo. Assim obtém-se uma única célula — um token, um índice — que endereça
uma janela inteira de números:

```
100 000 000 000 .. 1 999 999 999 999  =  1,9·10¹² valores  →  41 bits
```

Uma célula de 64 bits endereça, portanto, **9,7 milhões** dessas janelas. Sobre essa ideia
há três camadas:

| Camada | O que é | Onde |
|---|---|---|
| **B-codec** | empacotamento de bits sem perda de inteiros arbitrários | `impl/bcodec.py` |
| **B-número / B-célula / B-token** | a notação: um número = uma célula = um token curto | `impl/notation.py` |
| **BZT-R32 / BZT-F** | um **formato** numérico de 32 bits, não um compressor | `v2-yadro-halqa/`, livro cap. 4 |

## 3. O que é provado, medido e hipótese

Divido minhas afirmações em quatro classes. É a seção mais importante desta página, porque é
onde uma revisão deve começar.

| Classe | Exemplo | Estado |
|---|---|---|
| **Provado** | limite inferior de 44 bits para um número aleatório de 13 dígitos (Shannon); garantia do BZT-R32 `\|d̂ − d\| ≤ 2⁻²⁴·d` (d ≥ 2⁻¹²⁶); cruzamento de fixed32 e BZT-R32 em `d ≈ 0,002` | com demonstrações no livro |
| **Medido aqui** | 13,89 → 5,50 B (2,53×); IDs sequenciais 11,0×; baixa cardinalidade 8,71×; BZT-30 3,75 B/valor; núcleo C 95,2 M escritas/s, 84,6 M leituras/s | registros em `experiments/` |
| **Hipótese** | «10× em dados arbitrários»; ganhos de precisão do Neuro-BZT para pesos neurais | **não é afirmado como resultado** |
| **Refutado** | as afirmações de 10×/1000× do antigo «pacote BZT 1.0» | refutado em `docs/15` |

Também publico o que **não** funcionou: uma condição de corrida em `pack30` (encontrada e
corrigida), uma linha de base inconsistente na primeira auditoria e um protótipo em Python
15× mais lento que o núcleo em C.

## 4. Resultados medidos

### Contra algoritmos existentes (números aleatórios de 13 dígitos)

| Método | bytes/registro | Economia | Leitura |
|---|---|---|---|
| text / json | 13,89 | 1,00× | — |
| gzip | 6,72 | 2,07× | — |
| xz | 6,25 | 2,22× | — |
| varint | 6,56 | 2,12× | 893k/s |
| Elias delta | 6,53 | 2,13× | 85k/s |
| Golomb-Rice | 5,62 | 2,47× | 97k/s |
| **B-codec (bit-pack)** | **5,50** | **2,53×** | **1 394k/s** |

O limite teórico da informação é 5,40 bytes (43,2 bits); o codec está em 44 bits. É ao mesmo
tempo o menor **e** o mais rápido dos métodos comparados.

### Quando os dados têm estrutura

| Dados | Texto | B-codec | Economia |
|---|---|---|---|
| IDs sequenciais | 11,00 | **1,00** | **11,0×** |
| Timestamps (60 s) | 11,00 | **1,00** | **11,0×** |
| Preços (2 casas) | 6,00 | **1,75** | **3,43×** |
| 200k registros, 1000 valores distintos | 10,88 | **1,25** | **8,71×** |
| 10 números → 1 B-número | 108 | **42** | **2,57×** |

### Formato de janela fixa (BZT-30) e modelo aprendido

| Método | bytes/valor | Escrita | Leitura |
|---|---|---|---|
| `uint32` (struct) | 4,00 | 48,4 M/s | 28,4 M/s |
| BZT-30 (Python) | 3,75 | 1,58 M/s | 1,83 M/s |
| **BZT-30 (núcleo C)** | **3,75** | **95,2 M/s** | **84,6 M/s** |

O BZT-30 é 6,25 % menor que `uint32` e cerca de 3× menor que texto/JSON; o núcleo em C é
2–3× **mais rápido** que a linha de base `uint32`. Um codificador aritmético simples com
modelo aprendido alcança a entropia empírica com margem de 1–3 % (`impl/model.py`).

## 5. BZT-R32: a novidade da 6ª edição

BZT-R32 é um formato numérico de 32 bits no qual o bit de sinal se torna uma **bandeira de
lado**:

- para `x ≤ 0,5` comporta-se exatamente como float32 (`s = 0`, `d = x`);
- para `x > 0,5` guarda a **distância até 1**, `d = 1 − x`, em vez de `x`.

Consequências, todas demonstradas no livro:

- o erro relativo é limitado por `|d̂ − d| ≤ 2⁻²⁴ · d` (d ≥ 2⁻¹²⁶), uniformemente em todo o domínio;
- para valores próximos de 1, o BZT-R32 é **22× mais preciso** que o fixed32;
- para valores uniformemente distribuídos, o fixed32 é **86× mais preciso** que o BZT-R32;
- nenhum bit extra é gasto: o número de códigos continua sendo 2³¹.

O compromisso é deliberado e declarado abertamente: é um formato para grandezas que vivem
perto de uma fronteira (resíduos, probabilidades, razões normalizadas), **não** um substituto
universal do float32. O `BZT-F` generaliza a mesma construção para um intervalo inteiro
arbitrário (frame-of-reference).

## 6. Onde isso pode importar

Não afirmo que isto substitua a compressão como área. Estes são os pontos que, na minha
opinião, merecem um teste independente:

1. **Engenharia de dados.** IDs de pedidos e transações, timestamps, preços e hashes são
   exatamente os dados com estrutura: 2,5–11× menos armazenamento e transferência mais
   rápida, com ida e volta sem perda garantida por testes.
2. **Dados científicos.** Arrays e fluxos de sensores costumam viver em um intervalo
   estreito; um formato frame-of-reference (BZT-F) é sua codificação natural. Isso exige um
   benchmark justo contra ZFP/SZ3 em arrays reais: escrevi o protocolo, ainda não o executei.
3. **Computação numérica.** Um formato com erro *relativo* uniforme perto de 1 é útil para
   resíduos e probabilidades, onde o float32 perde precisão exatamente onde o valor importa.
4. **Ensino.** A notação núcleo-anel explica sistemas posicionais, limites de erro e entropia
   em uma única imagem.

## 7. Limites honestos

- **O 2,5× é um limite físico.** Um número aleatório de 13 dígitos carrega 43,2 bits; nenhum
  algoritmo pode superar isso. Estou em 44 bits.
- **O 10× exige estrutura.** É real para IDs sequenciais, timestamps e colunas de baixa
  cardinalidade — e impossível para dados aleatórios. Qualquer afirmação de «10× em tudo» é
  falsa.
- **Sem verificação formal, sem revisão por pares, sem cluster.** As medições foram feitas em
  um VPS de 4 núcleos e um sandbox pequeno; não há experimento HPC nem QPU por trás.
- **Neuro-BZT é hipótese.** O código conceitual anterior perde o sinal com `abs()` e descarta
  valores acima de 1. Enquanto isso não for corrigido, nenhuma afirmação de precisão para
  pesos neurais é feita.

## 8. Testes e reprodutibilidade

```bash
git clone https://github.com/bekzodjhan/Bekzodjon-Teoriyasi.git
cd Bekzodjon-Teoriyasi
./verify.sh          # tudo: testes Python, notação, C++, glifos
```

- 58 testes na suíte própria do repositório; o pacote da 6ª edição reexecutou **27 testes
  (13 núcleo + 14 codec/QHCP) — todos PASS**.
- A CI executa `./verify.sh` em cada push, mais um smoke test do codec em três conjuntos.
- Cada número desta página tem um registro ou CSV em `experiments/`.
- Python puro + um pequeno arquivo C; sem módulos nativos, funciona também no Termux/Android.

## 9. O que peço a você

1. **Revise a matemática.** As demonstrações estão nos capítulos 3–5 do livro. Se uma estiver
   errada, quero saber primeiro.
2. **Reproduza as medições** no seu hardware e com seus dados. Aceito qualquer resultado,
   inclusive negativo.
3. **Critique a especificação do formato** (BZT-R32 / BZT-F) e diga qual domínio ele não cobre.
4. **Colabore.** Um benchmark conjunto contra ZFP/SZ3/zstd em arrays científicos reais, ou um
   pedido de acesso a HPC, é exatamente o próximo passo do meu plano de 90 dias.
5. **Diga onde quebra.** Se uma afirmação cair, eu a retiro na próxima edição.

## 10. Estrutura do repositório

```
docs/                20 capítulos: ideia, objetivos, entropia, novos tipos de número,
                     demonstrações, algoritmos, escala do trilhão, benchmarks, auditoria, GPU
impl/                codec de referência (B-número, B-célula, B-token), benchmarks, 58 testes
hpc/                 núcleo C++/OpenMP + referência em Python, comparação com zstd/lz4/gzip
glyph/               YGÖABT: o número como símbolo geométrico (SVG/PNG) + testes
expert/race_demo.cpp demonstração determinística da condição de corrida do pack30
v2-yadro-halqa/      2ª edição: livro, código (bzt2/, bzt3/), figuras
v6-kitob/            6ª edição: tomo único (181 p.) + pacote completo
experiments/         protocolo de medição, registros de ambiente, resultados brutos
```

## 11. Edições

| Edição | Ano | Conteúdo | Onde |
|---|---|---|---|
| **6** | 2026 | «Tomo único» — 181 p., edições 1–5 em um livro + pacote completo | [`v6-kitob/`](v6-kitob/) · [release v6.0](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/releases/tag/v6.0) |
| 5 | 2026 | «Núcleo e anel» — 42 p. | [release v5.0](https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/releases/tag/v5.0) |
| 2 | 2026 | «Núcleo e anéis» (BZT-R) — 49 p. | [`v2-yadro-halqa/book/`](v2-yadro-halqa/book/) |
| 1 | 2026 | B-número, B-célula, B-token | [`docs/`](docs/) |

Os metadados de citação estão em [`CITATION.cff`](CITATION.cff). Os livros são em uzbeque; o
código, os registros e esta página são independentes de idioma.

## Contato

- GitHub Issues deste repositório: o canal preferido para crítica técnica.
- E-mail: **bekzodjhan@gmail.com**

Se você é professor ou faz parte de um grupo de pesquisa e vê uma forma de testar isto
adequadamente, escreva para mim. Respondo a todas as mensagens.

*Bekzodjon Xudoyberdiyev, Uzbequistão, 2026.*

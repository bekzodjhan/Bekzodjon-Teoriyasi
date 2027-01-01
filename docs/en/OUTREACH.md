# Outreach pack — where to send, and what to write

> **Audit note (2027-01-01).** Theorem I2 is quoted as `|d̂ − d| ≤ 2⁻²⁴·d` **for
> `d ≥ 2⁻¹²⁶`** throughout the drafts below. As originally written it was stated for every
> `d ∈ (0, 0.5]`; that is false in the binary32 subnormal range. If any of these letters has
> already been sent, the recipient should be told. Corrected statement and counterexamples:
> `docs/en/MATH_CORE_en.md` §I2.

Everything here is ready to send. Replace nothing except your signature line if you wish.
**Always send links, never attachments.**

Canonical links to use in every message:

- Repo: `https://github.com/bekzodjhan/Bekzodjon-Teoriyasi`
- One-page summary: `https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/blob/main/docs/en/SUMMARY_FOR_PROFESSORS.md`
- Mathematical core (12 theorems): `https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/blob/main/docs/en/MATH_CORE_en.md`
- Book (181 pp., PDF): `https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/releases/tag/v6.0`

---

## 1. Order of operations

| Step | When | What |
|---|---|---|
| 1 | today | Register the release on **Zenodo** → get a DOI, put it in `CITATION.cff` |
| 2 | today | Send the five emails below (one at a time, personalised) |
| 3 | +2–3 weeks | One single polite follow-up per person. Never more. |
| 4 | this month | Submit to **ReScience C** (free, open review) or **JOSS** |
| 5 | by Oct 2027 | Submit a paper to **DCC 2028** |
| 6 | 23–26 Mar 2027 | Attend **DCC 2027** as a listener — the fastest way to meet these people |

Rules that matter more than the text: one recipient per email, no mass mail, no ZIP
attachments, one clear ask, and a subject line that says exactly what the work is.

---

## 2. Five tailored emails (English)

### 2.1 Peter Lindstrom — ZFP, Lawrence Livermore National Laboratory

**Subject:** Frame-of-reference integer encoding with a uniform relative-error bound (32-bit format)

> Dear Dr Lindstrom,
>
> I am an independent researcher in Uzbekistan. I have built a 32-bit format, BZT-R32, that
> stores the distance to the nearest boundary (`d = 1 − x`) instead of `x` itself, using the
> float32 sign bit as a side flag. It gives a uniform relative bound `|d̂ − d| ≤ 2⁻²⁴·d` (d ≥ 2⁻¹²⁶) over
> the normal range at no extra bit, and exact recovery for `d < 2⁻²⁹` (Sterbenz).
>
> Your frame-of-reference work is the closest thing I know to this, and it is the comparison I
> most want: I have written the protocol for a fair test against ZFP on real arrays but I have
> not been able to run it.
>
> Would you be willing to look at one theorem (I2, half a page) and tell me whether the bound
> is stated correctly? The proofs are here:
> https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/blob/main/docs/en/MATH_CORE_en.md
>
> I would rather be corrected than believed. Any negative result is welcome.
>
> Bekzodjon Xudoyberdiyev — bekzodjhan@gmail.com

### 2.2 Franck Cappello / Sheng Di — SZ3, Argonne National Laboratory

**Subject:** Request for a fair benchmark: error-bounded encoding vs SZ3 on real arrays

> Dear Dr Cappello,
>
> I am an independent researcher working on number representation and lossless encoding. My
> work is in two parts: a lossless bit-packing codec (2.53× on random 14-digit integers, 11× on
> sequential IDs) and a 32-bit format, BZT-R32, with a proved uniform relative-error bound
> `|d̂ − d| ≤ 2⁻²⁴·d` (d ≥ 2⁻¹²⁶) near 1.
>
> SZ3 is the baseline I respect most, and it is the one I cannot test properly on my own: I
> only have a 4-core VPS, no HPC allocation and no representative scientific arrays.
>
> Two questions, either of which would help me a lot:
> 1. Is my benchmark protocol (lossless round-trip, fixed-error, ≥30 repetitions, median and
>    5–95 % interval, identical I/O accounting) fair for a comparison with SZ3?
> 2. Would a joint test on a public array be of interest to your group?
>
> Protocol and code: https://github.com/bekzodjhan/Bekzodjon-Teoriyasi
> Summary: https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/blob/main/docs/en/SUMMARY_FOR_PROFESSORS.md
>
> Bekzodjon Xudoyberdiyev — bekzodjhan@gmail.com

### 2.3 Xin Liang — University of California, Riverside

**Subject:** A 32-bit format with a uniform relative error bound near 1 — is the framing useful for error-bounded compression?

> Dear Dr Liang,
>
> I am an independent researcher in Uzbekistan. I have written a 32-bit numeric format,
> BZT-R32, that spends the unused float32 sign bit as a "side" flag and stores the distance to
> 1 rather than the value. The result is a uniform relative-error bound, `|d̂ − d| ≤ 2⁻²⁴·d` (d ≥ 2⁻¹²⁶),
> over the normal range, plus exact recovery for `d < 2⁻²⁹`.
>
> I am not claiming a better compressor. My question is narrower: in error-bounded lossy
> compression, would a format with a *uniform relative* bound near a boundary (residuals,
> normalised quantities) be useful as the stored representation, or does it buy nothing over
> fixed-point plus a per-block scale factor?
>
> The 12 theorems are short (half a page each) and use only IEEE-754 rounding rules:
> https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/blob/main/docs/en/MATH_CORE_en.md
>
> If the answer is "nothing", that is the most useful answer I can get.
>
> Bekzodjon Xudoyberdiyev — bekzodjhan@gmail.com

### 2.4 Yann Collet — zstd

**Subject:** Benchmark question: my bit-packing codec claims 2.53× on 14-digit integers — is my baseline fair?

> Hello Yann,
>
> I am an independent researcher. I wrote a lossless bit-packing codec for integers and
> compared it with text/JSON, gzip, xz, varint, Elias delta and Golomb-Rice: 13.89 → 5.50
> bytes per record, 1.39 M values/s in pure Python, and 11× on sequential IDs.
>
> zstd is the reference everyone trusts, and I would rather fix my benchmark than publish a
> flattering one. Two things I would value:
> 1. Is comparing against `zstd -19` on the *text* representation the right baseline for an
>    integer codec, or should the baseline be zstd over a packed binary stream?
> 2. Where would you expect my numbers to collapse?
>
> Code and logs: https://github.com/bekzodjhan/Bekzodjon-Teoriyasi
> (the benchmark is `impl/`, the raw results are in `experiments/`).
>
> Thank you for zstd — it is the standard I am measuring myself against.
>
> Bekzodjon Xudoyberdiyev — bekzodjhan@gmail.com

### 2.5 Andrew Trotman — University of Otago (compression benchmarking)

**Subject:** Request for a critique of a compression benchmark methodology

> Dear Dr Trotman,
>
> I am an independent researcher in Uzbekistan working on integer encoding. I have written a
> benchmark protocol and I would like it attacked before I publish any numbers.
>
> The protocol: identical input and output semantics, header/index/checksum and I/O cost
> accounted equally, ≥30 repetitions, median with a 5–95 % interval, machine description and
> commit hash stored with every result, correctness tested before speed, and a failure policy
> for a mismatch.
>
> Is this sufficient to make a claim like "2.53× smaller than JSON and the fastest decoder of
> the compared methods" defensible? What would you add or remove?
>
> Protocol: https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/blob/main/docs/en/SUMMARY_FOR_PROFESSORS.md
> Code: https://github.com/bekzodjhan/Bekzodjon-Teoriyasi
>
> Bekzodjon Xudoyberdiyev — bekzodjhan@gmail.com

---

## 3. Russian-language template

For ИППИ РАН (Kharkevich Institute), МГУ ВМК, and Russian-speaking groups.

**Тема:** Формат 32-битных чисел с равномерной относительной погрешностью — просьба о рецензии

> Уважаемый (ая) …,
>
> Меня зовут Бекзоджон Худойбердиев, я независимый исследователь из Узбекистана, работаю вне
> университета. Прошу у вас не поддержки, а критики.
>
> Я построил 32-битный формат BZT-R32: знаковый бит float32 используется как флаг «стороны»,
> а хранится не само число, а расстояние до 1 (`d = 1 − x`). Это даёт равномерную
> относительную погрешность `|d̂ − d| ≤ 2⁻²⁴·d` (d ≥ 2⁻¹²⁶) на всей области определения без
> дополнительного бита, а при `d < 2⁻²⁹` — точное восстановление (лемма Стербенза).
> Всего в работе 12 теорем, доказательства короткие и опираются только на правила округления
> IEEE-754.
>
> Не могли бы вы посмотреть одну теорему (I2, половина страницы) и сказать, корректна ли
> формулировка границы? Доказательства здесь:
> https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/blob/main/docs/en/MATH_CORE_en.md
>
> Краткое резюме (1 страница, английский):
> https://github.com/bekzodjhan/Bekzodjon-Teoriyasi/blob/main/docs/en/SUMMARY_FOR_PROFESSORS.md
>
> Я предпочитаю быть исправленным, чем принятым на веру. Любой отрицательный результат для
> меня полезен.
>
> С уважением,
> Бекзоджон Худойбердиев — bekzodjhan@gmail.com

---

## 4. Venues, with what each one actually gives you

| Venue | What you get | Deadline / timing | Cost | Fit |
|---|---|---|---|---|
| **Zenodo** (zenodo.org) | DOI, versioning, citation | any time | free | immediate |
| **arXiv** cs.IT / cs.DS | audience, priority date | any time | free | needs endorsement for a new author — ask a professor |
| **DCC 2028** (Data Compression Conference) | the main peer-reviewed venue for this field | submission ≈ **Oct 2027** (DCC 2027 closed on 9 Oct 2026) | registration fee | high |
| **DCC 2027**, 23–26 March 2027 | attend, meet the reviewers in person | register now | fee | highest value per hour |
| **ReScience C** | peer-reviewed replication, open review on GitHub | rolling | free | very high |
| **JOSS** (joss.theoj.org) | software paper, needs tests + docs (you have 58 tests) | rolling | free | high |
| **SoftwareX** (Elsevier) | software + short paper | rolling | free (OA option paid) | medium |
| **ACM J. Experimental Algorithmics** | experimental methodology | rolling | free to submit | medium |
| **Entropy** (MDPI) | open access journal | rolling | APC (paid) | medium |
| **IEEE Trans. Information Theory** | highest prestige | rolling | free | low for now — needs a full theory paper |
| **ICTP** (Trieste) | associateship / conferences for developing-country researchers | periodic calls | free | good for mobility |
| **O'zR FA Matematika instituti / TATU / O'zMU** | official review letter (отзыв) | any time | free | needed locally |

---

## 5. What to fix before the first email

1. **Add the DOI.** Register `v6.0` on Zenodo, then put the DOI in `CITATION.cff` and in the
   summary. A DOI is the difference between "a repository" and "a citable work".
2. **State the domain of every theorem.** Already done in `MATH_CORE_en.md` — keep it.
3. **Have one number ready per claim.** If someone asks "what exactly is 2.53×?", the answer
   must be one line with a link to the log.
4. **Never send the 9.8 MB ZIP unsolicited.** Link to the release page instead.

---

## 6. Realistic expectations

- Response rate for cold academic email is roughly 10–20 %. Eight well-targeted messages are
  worth more than eighty generic ones.
- Silence is not rejection; most professors are simply saturated. One follow-up after 2–3
  weeks is polite, a third message is not.
- A reply saying "this is already known, see X" is a success: it tells you exactly what to
  cite and what to drop.
- Nothing here replaces peer review. Until a paper is accepted, the honest formulation remains:
  *a tested approach, with proofs inside a stated domain, awaiting independent replication.*

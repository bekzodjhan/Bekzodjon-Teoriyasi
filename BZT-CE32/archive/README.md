# Archive — the prior art, frozen

These files are **verbatim copies** of the existing BZT work, kept so that every claim in
`docs/findings.md` can be checked without cloning another repository. They are not imported
by `bzt_ce32/` and they are not edited. The originals remain in place in the repository
root (`v2-yadro-halqa/`, `bench/`, `codecs/`).

| file | original path | sha256 |
|---|---|---|
| `bzt3_ring.py` | `v2-yadro-halqa/bzt3/ring.py` | `fcd3c9fc8a48d92ff80db9d3ce7e8649d94612370faf98e75293e5924bc76dd0` |
| `bench_formats.py` | `bench/formats.py` | `8b2b7b47794b112e07aaac33a819a3096f78bea82a848261a3580422b3dfd174` |
| `bzt30.py` | `codecs/bzt30.py` | `bb98697cca7789a0fc991d7f06793979bbaed5a54f96a2a048f1e552f8845932` |

## Why these three

* `bzt3_ring.py` is the most complete form of the nucleus–ring codec. `tests/test_prior_art_bugs.py`
  loads it by path and reproduces F-02, F-03 and F-04 against it.
* `bench_formats.py` holds the repository's posit encoder, whose sign bug (F-01) invalidates
  every negative posit measurement made with it. The same test file asserts the bug.
* `bzt30.py` is the 0.9-trigger V3-era codec; it is the closest thing in the repository to
  the V3 layout the handoff document describes, and it is *not* the same design (F-06).

## What is not here

The handoff document's `V3a 1|3|6|12|10`, `V3 1|4|6|11|10` and `V3b 1|5|6|10|10` files do
not exist in the repository, so they could not be archived. Their documented behaviour is
discussed from the layout arithmetic in `docs/findings.md` F-05/F-06 and reproduced from the
document's own description in `tests/test_prior_art_bugs.py`, not from code.

## Do not "fix" these files

They are the baseline. Any improvement belongs in `bzt_ce32/`, with a measurement in
`results/` and a test in `tests/`. Editing the archive would destroy the evidence.

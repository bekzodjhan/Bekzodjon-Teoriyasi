# Self-contained codecs (BZT-30, BZT-L, BZT-QHCP)

Three small, dependency-light codecs that were written as standalone experiments. Each one
defines a wire format with a header and an integrity check, so a decoder can reject malformed
or corrupted input instead of guessing.

| File | What it is | Container |
|---|---|---|
| `bzt30.py` | BZT-30: exact packing of an integer offset `0 … 999 999 999` into 30 bits | magic `BZT3`, version, CRC-32 |
| `bztl.py` | BZT-L: lossless codec for binary64 values restricted to finite `[0.5, 1)` | magic `BTL1`, item limit |
| `bzt_qhcp.py` | BZT-QHCP: bounded, integrity-checked message framing (not a transport, not encryption, not ECC, not a quantum protocol) | magic, version, sequence, length, CRC-32 + SHA-256 |

`test_codecs.py` and `test_bzt_qhcp.py` are the tests for the first two and the framing layer.

## Run

```bash
python3 -m pytest codecs/ -q          # 14 tests
python3 codecs/bzt30.py               # demo / self-check
```

`bztl.py` and `test_codecs.py` need NumPy; `bzt_qhcp.py` uses only the standard library.

## Honest scope

- BZT-30 is offset-plus-bit-packing. For the stated range 30 bits are sufficient and the saving
  is 6.25 % against a 32-bit container, **before** headers and alignment. It is not a new
  compression algorithm (see theorem I6: `log₂10⁹ = 29.9` bits is the bound).
- BZT-L only accepts values in `[0.5, 1)`; outside that domain it must refuse input rather than
  produce a wrong number.
- QHCP is a framing exercise. A CRC detects corruption; it does **not** authenticate the sender.
  For authenticity you need an HMAC or a signature on top.

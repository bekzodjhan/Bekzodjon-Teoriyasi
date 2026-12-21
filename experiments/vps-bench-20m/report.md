# Eksperiment: vps-bench-20m

**Natija:** `PASS` · **davomiyligi:** 39s · **kod:** 0

## Buyruq
```bash
./hpc/run_local.sh 20000000 3
```

## Muhit
```
sana: 2026-12-21T16:24:55Z
host: v2202611461107561720
OS: Linux 6.12.118+deb13-amd64 x86_64
CPU: 4 ta
QEMU Virtual CPU version 2.5+
RAM: 7,8 GB
python: Python 3.13.5
g++: g++ (Debian 14.2.0-19) 14.2.0
buyruq: ./hpc/run_local.sh 20000000 3
```

## Tekshiruvlar
| ko'rsatkich | qiymat |
|---|---|
| muvaffaqiyatli qatorlar (✓/OK/PASS) | 3 |
| xato qatorlari (✗/FAIL/XATO) | 0 |

## Natija (oxirgi 25 qator)
```
| uniform | bzt30_scalar | 1 | 3.750 | 3.750 | 1.067x | 244.3 | 204.7 | 308.7 | yes |
| uniform | uint32_memcpy | 1 | 4.000 | 4.000 | 1.000x | 679.0 | 858.9 | 308.8 | yes |
| uniform | uint32_memcpy | 4 | 4.000 | 4.000 | 1.000x | 823.4 | 822.1 | 308.7 | yes |
| uniform | uint32_scalar | 1 | 4.000 | 4.000 | 1.000x | 313.2 | 423.0 | 308.8 | yes |
| uniform | uint32_scalar | 4 | 4.000 | 4.000 | 1.000x | 264.5 | 588.6 | 308.7 | yes |
| uniform | delta_varint | 1 | 4.747 | 4.747 | 0.843x | 44.5 | 90.4 | 420.8 | yes |
| uniform | delta_varint | 1 | 4.747 | 4.747 | 0.843x | 53.1 | 104.7 | 420.3 | yes |

## Winners per dataset

| Dataset | Smallest payload | Fastest encode | Fastest decode |
|---|---|---|---|
| clustered | bzt30_scalar (3.75 B) | uint32_memcpy (655 M/s) | uint32_memcpy (641 M/s) |
| lowcard | bzt30_scalar (3.75 B) | uint32_memcpy (831 M/s) | uint32_memcpy (748 M/s) |
| sequential | delta_varint (1.00 B) | uint32_memcpy (659 M/s) | uint32_memcpy (741 M/s) |
| sparse | delta_varint (1.08 B) | uint32_memcpy (930 M/s) | uint32_memcpy (908 M/s) |
| uniform | bzt30_scalar (3.75 B) | uint32_memcpy (823 M/s) | uint32_memcpy (859 M/s) |

## Correctness

All runs exact: **yes**

Largest encode-rate spread across repeated CSVs: sparse/delta_varint (12.9% CV).

== wrote results/summary.md ==
```

## Benchmark xulosasi
## Winners per dataset

| Dataset | Smallest payload | Fastest encode | Fastest decode |
|---|---|---|---|
| clustered | bzt30_scalar (3.75 B) | uint32_memcpy (655 M/s) | uint32_memcpy (641 M/s) |
| lowcard | bzt30_scalar (3.75 B) | uint32_memcpy (831 M/s) | uint32_memcpy (748 M/s) |
| sequential | delta_varint (1.00 B) | uint32_memcpy (659 M/s) | uint32_memcpy (741 M/s) |
| sparse | delta_varint (1.08 B) | uint32_memcpy (930 M/s) | uint32_memcpy (908 M/s) |
| uniform | bzt30_scalar (3.75 B) | uint32_memcpy (823 M/s) | uint32_memcpy (859 M/s) |

## Correctness

## Xulosa
Testlar o'tdi. Raqamlar yuqorida; ular o'zgarmagan bo'lsa, natija tasdiqlanadi.

_To'liq log: `experiments/vps-bench-20m/run.log` · muhit: `experiments/vps-bench-20m/env.txt`_

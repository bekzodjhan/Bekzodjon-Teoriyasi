# BZT-30 benchmark summary

Runs: 45 rows from 10 CSV file(s).

| Dataset | Method | Threads | Bytes/value | Total/value | vs uint32 | Encode Mval/s | Decode Mval/s | Peak RSS MB | Exact |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| clustered | bzt30_omp | 4 | 3.750 | 3.750 | 1.067x | 531.4 | 355.9 | 308.7 | yes |
| clustered | bzt30_scalar | 1 | 3.750 | 3.750 | 1.067x | 216.4 | 188.4 | 308.7 | yes |
| clustered | bzt30_scalar | 1 | 3.750 | 3.750 | 1.067x | 268.6 | 211.9 | 308.7 | yes |
| clustered | uint32_memcpy | 1 | 4.000 | 4.000 | 1.000x | 619.3 | 626.7 | 308.7 | yes |
| clustered | uint32_memcpy | 4 | 4.000 | 4.000 | 1.000x | 654.6 | 641.0 | 308.7 | yes |
| clustered | uint32_scalar | 1 | 4.000 | 4.000 | 1.000x | 240.5 | 420.9 | 308.7 | yes |
| clustered | uint32_scalar | 4 | 4.000 | 4.000 | 1.000x | 270.8 | 553.6 | 308.7 | yes |
| clustered | delta_varint | 1 | 4.578 | 4.578 | 0.874x | 53.5 | 107.1 | 416.8 | yes |
| clustered | delta_varint | 1 | 4.578 | 4.578 | 0.874x | 51.6 | 99.0 | 416.9 | yes |
| lowcard | bzt30_omp | 4 | 3.750 | 3.750 | 1.067x | 494.2 | 524.1 | 308.8 | yes |
| lowcard | bzt30_scalar | 1 | 3.750 | 3.750 | 1.067x | 270.3 | 204.8 | 308.7 | yes |
| lowcard | bzt30_scalar | 1 | 3.750 | 3.750 | 1.067x | 211.6 | 172.0 | 308.8 | yes |
| lowcard | uint32_memcpy | 1 | 4.000 | 4.000 | 1.000x | 830.9 | 747.8 | 308.7 | yes |
| lowcard | uint32_memcpy | 4 | 4.000 | 4.000 | 1.000x | 698.6 | 718.4 | 308.8 | yes |
| lowcard | uint32_scalar | 1 | 4.000 | 4.000 | 1.000x | 232.9 | 469.0 | 308.7 | yes |
| lowcard | uint32_scalar | 4 | 4.000 | 4.000 | 1.000x | 297.1 | 422.5 | 308.8 | yes |
| lowcard | delta_varint | 1 | 4.744 | 4.744 | 0.843x | 55.2 | 105.6 | 419.4 | yes |
| lowcard | delta_varint | 1 | 4.744 | 4.744 | 0.843x | 61.9 | 113.8 | 420.1 | yes |
| sequential | delta_varint | 1 | 1.000 | 1.000 | 4.000x | 279.5 | 321.0 | 308.6 | yes |
| sequential | delta_varint | 1 | 1.000 | 1.000 | 4.000x | 325.4 | 283.2 | 308.6 | yes |
| sequential | bzt30_omp | 4 | 3.750 | 3.750 | 1.067x | 468.9 | 473.3 | 308.6 | yes |
| sequential | bzt30_scalar | 1 | 3.750 | 3.750 | 1.067x | 255.0 | 198.6 | 308.6 | yes |
| sequential | bzt30_scalar | 1 | 3.750 | 3.750 | 1.067x | 274.7 | 207.2 | 308.6 | yes |
| sequential | uint32_memcpy | 1 | 4.000 | 4.000 | 1.000x | 640.3 | 741.2 | 308.6 | yes |
| sequential | uint32_memcpy | 4 | 4.000 | 4.000 | 1.000x | 659.0 | 627.8 | 308.6 | yes |
| sequential | uint32_scalar | 1 | 4.000 | 4.000 | 1.000x | 245.5 | 490.3 | 308.6 | yes |
| sequential | uint32_scalar | 4 | 4.000 | 4.000 | 1.000x | 239.3 | 528.5 | 308.6 | yes |
| sparse | delta_varint | 1 | 1.077 | 1.077 | 3.715x | 243.9 | 302.0 | 308.7 | yes |
| sparse | delta_varint | 1 | 1.077 | 1.077 | 3.715x | 316.2 | 289.9 | 308.7 | yes |
| sparse | bzt30_omp | 4 | 3.750 | 3.750 | 1.067x | 372.5 | 389.6 | 308.7 | yes |
| sparse | bzt30_scalar | 1 | 3.750 | 3.750 | 1.067x | 271.4 | 212.7 | 308.7 | yes |
| sparse | bzt30_scalar | 1 | 3.750 | 3.750 | 1.067x | 286.3 | 228.3 | 308.7 | yes |
| sparse | uint32_memcpy | 1 | 4.000 | 4.000 | 1.000x | 859.5 | 846.1 | 308.7 | yes |
| sparse | uint32_memcpy | 4 | 4.000 | 4.000 | 1.000x | 929.8 | 907.8 | 308.7 | yes |
| sparse | uint32_scalar | 1 | 4.000 | 4.000 | 1.000x | 269.5 | 539.6 | 308.7 | yes |
| sparse | uint32_scalar | 4 | 4.000 | 4.000 | 1.000x | 269.0 | 474.6 | 308.7 | yes |
| uniform | bzt30_omp | 4 | 3.750 | 3.750 | 1.067x | 426.9 | 468.1 | 308.7 | yes |
| uniform | bzt30_scalar | 1 | 3.750 | 3.750 | 1.067x | 253.7 | 227.5 | 308.8 | yes |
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

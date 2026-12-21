# BZT-30 benchmark summary

Runs: 45 rows from 10 CSV file(s).

| Dataset | Method | Threads | Bytes/value | Total/value | vs uint32 | Encode Mval/s | Decode Mval/s | Peak RSS MB | Exact |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| clustered | bzt30_omp | 4 | 3.750 | 3.750 | 1.067x | 355.3 | 328.2 | 41.7 | yes |
| clustered | bzt30_scalar | 1 | 3.750 | 3.750 | 1.067x | 477.9 | 446.2 | 41.7 | yes |
| clustered | bzt30_scalar | 1 | 3.750 | 3.750 | 1.067x | 508.4 | 448.8 | 41.7 | yes |
| clustered | uint32_memcpy | 1 | 4.000 | 4.000 | 1.000x | 457.4 | 516.0 | 41.7 | yes |
| clustered | uint32_memcpy | 4 | 4.000 | 4.000 | 1.000x | 475.4 | 518.5 | 41.7 | yes |
| clustered | uint32_scalar | 1 | 4.000 | 4.000 | 1.000x | 625.2 | 2118.2 | 41.7 | yes |
| clustered | uint32_scalar | 4 | 4.000 | 4.000 | 1.000x | 610.3 | 2138.6 | 41.7 | yes |
| clustered | delta_varint | 1 | 4.578 | 4.578 | 0.874x | 121.3 | 200.8 | 59.2 | yes |
| clustered | delta_varint | 1 | 4.578 | 4.578 | 0.874x | 117.3 | 201.8 | 59.1 | yes |
| lowcard | bzt30_omp | 4 | 3.750 | 3.750 | 1.067x | 355.1 | 328.3 | 41.8 | yes |
| lowcard | bzt30_scalar | 1 | 3.750 | 3.750 | 1.067x | 498.5 | 451.1 | 41.9 | yes |
| lowcard | bzt30_scalar | 1 | 3.750 | 3.750 | 1.067x | 484.6 | 456.3 | 41.8 | yes |
| lowcard | uint32_memcpy | 1 | 4.000 | 4.000 | 1.000x | 473.4 | 518.5 | 41.9 | yes |
| lowcard | uint32_memcpy | 4 | 4.000 | 4.000 | 1.000x | 472.4 | 464.1 | 41.8 | yes |
| lowcard | uint32_scalar | 1 | 4.000 | 4.000 | 1.000x | 654.9 | 2435.1 | 41.9 | yes |
| lowcard | uint32_scalar | 4 | 4.000 | 4.000 | 1.000x | 613.2 | 2109.8 | 41.8 | yes |
| lowcard | delta_varint | 1 | 4.744 | 4.744 | 0.843x | 117.8 | 206.0 | 59.9 | yes |
| lowcard | delta_varint | 1 | 4.744 | 4.744 | 0.843x | 112.2 | 202.9 | 60.0 | yes |
| sequential | delta_varint | 1 | 1.000 | 1.000 | 4.000x | 757.0 | 816.2 | 41.7 | yes |
| sequential | delta_varint | 1 | 1.000 | 1.000 | 4.000x | 745.9 | 833.4 | 41.9 | yes |
| sequential | bzt30_omp | 4 | 3.750 | 3.750 | 1.067x | 399.2 | 259.9 | 41.9 | yes |
| sequential | bzt30_scalar | 1 | 3.750 | 3.750 | 1.067x | 480.6 | 451.8 | 41.7 | yes |
| sequential | bzt30_scalar | 1 | 3.750 | 3.750 | 1.067x | 485.3 | 450.0 | 41.9 | yes |
| sequential | uint32_memcpy | 1 | 4.000 | 4.000 | 1.000x | 457.3 | 505.7 | 41.7 | yes |
| sequential | uint32_memcpy | 4 | 4.000 | 4.000 | 1.000x | 462.4 | 517.0 | 41.9 | yes |
| sequential | uint32_scalar | 1 | 4.000 | 4.000 | 1.000x | 650.5 | 2268.2 | 41.7 | yes |
| sequential | uint32_scalar | 4 | 4.000 | 4.000 | 1.000x | 606.8 | 2037.5 | 41.9 | yes |
| sparse | delta_varint | 1 | 1.077 | 1.077 | 3.714x | 664.2 | 759.5 | 41.9 | yes |
| sparse | delta_varint | 1 | 1.077 | 1.077 | 3.714x | 667.0 | 771.3 | 41.9 | yes |
| sparse | bzt30_omp | 4 | 3.750 | 3.750 | 1.067x | 305.6 | 285.7 | 41.9 | yes |
| sparse | bzt30_scalar | 1 | 3.750 | 3.750 | 1.067x | 504.7 | 440.0 | 41.9 | yes |
| sparse | bzt30_scalar | 1 | 3.750 | 3.750 | 1.067x | 484.1 | 444.0 | 41.9 | yes |
| sparse | uint32_memcpy | 1 | 4.000 | 4.000 | 1.000x | 419.9 | 517.5 | 41.9 | yes |
| sparse | uint32_memcpy | 4 | 4.000 | 4.000 | 1.000x | 452.1 | 506.4 | 41.9 | yes |
| sparse | uint32_scalar | 1 | 4.000 | 4.000 | 1.000x | 625.9 | 2133.3 | 41.9 | yes |
| sparse | uint32_scalar | 4 | 4.000 | 4.000 | 1.000x | 654.6 | 2163.4 | 41.9 | yes |
| uniform | bzt30_omp | 4 | 3.750 | 3.750 | 1.067x | 374.2 | 327.7 | 41.9 | yes |
| uniform | bzt30_scalar | 1 | 3.750 | 3.750 | 1.067x | 504.8 | 456.4 | 41.9 | yes |
| uniform | bzt30_scalar | 1 | 3.750 | 3.750 | 1.067x | 490.0 | 450.9 | 41.9 | yes |
| uniform | uint32_memcpy | 1 | 4.000 | 4.000 | 1.000x | 443.9 | 517.5 | 41.9 | yes |
| uniform | uint32_memcpy | 4 | 4.000 | 4.000 | 1.000x | 467.1 | 520.0 | 41.9 | yes |
| uniform | uint32_scalar | 1 | 4.000 | 4.000 | 1.000x | 661.9 | 2756.6 | 41.9 | yes |
| uniform | uint32_scalar | 4 | 4.000 | 4.000 | 1.000x | 627.9 | 2736.2 | 41.9 | yes |
| uniform | delta_varint | 1 | 4.747 | 4.748 | 0.843x | 112.4 | 153.1 | 60.0 | yes |
| uniform | delta_varint | 1 | 4.747 | 4.748 | 0.843x | 116.5 | 206.2 | 60.1 | yes |

## Winners per dataset

| Dataset | Smallest payload | Fastest encode | Fastest decode |
|---|---|---|---|
| clustered | bzt30_scalar (3.75 B) | uint32_scalar (625 M/s) | uint32_scalar (2139 M/s) |
| lowcard | bzt30_scalar (3.75 B) | uint32_scalar (655 M/s) | uint32_scalar (2435 M/s) |
| sequential | delta_varint (1.00 B) | delta_varint (757 M/s) | uint32_scalar (2268 M/s) |
| sparse | delta_varint (1.08 B) | delta_varint (667 M/s) | uint32_scalar (2163 M/s) |
| uniform | bzt30_scalar (3.75 B) | uint32_scalar (662 M/s) | uint32_scalar (2757 M/s) |

## Correctness

All runs exact: **yes**

Largest encode-rate spread across repeated CSVs: clustered/bzt30_scalar (3.1% CV).

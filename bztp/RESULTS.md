| tol | codec | ratio (all data) | enc MB/s | dec MB/s | bound kept |
|---|---|---|---|---|---|
| 0.01 | BZT-P lzma | 48.67 | 19.4 | 156.6 | yes |
| 0.01 | BZT-P zstd | 50.21 | 69.2 | 174.7 | yes |
| 0.01 | BZT-2L | 16.31 | 0.2 | 96.7 | yes |
| 0.01 | SZ3 | 46.67 | 35.9 | 81.6 | yes |
| 0.01 | ZFP | 7.40 | 202.7 | 228.1 | yes |
| 0.01 | ZFP tuned | 8.38 | 210.5 | 271.1 | yes |
| 0.0001 | BZT-P lzma | 13.09 | 10.2 | 105.0 | yes |
| 0.0001 | BZT-P zstd | 12.98 | 44.8 | 182.6 | yes |
| 0.0001 | BZT-2L | 6.33 | 0.1 | 70.8 | yes |
| 0.0001 | SZ3 | 12.13 | 29.2 | 53.9 | yes |
| 0.0001 | ZFP | 4.38 | 215.3 | 207.1 | yes |
| 0.0001 | ZFP tuned | 4.75 | 228.8 | 218.0 | yes |
| 1e-06 | BZT-P lzma | 7.80 | 11.1 | 96.0 | yes |
| 1e-06 | BZT-P zstd | 7.43 | 50.9 | 180.4 | yes |
| 1e-06 | BZT-2L | 3.95 | 0.1 | 57.8 | yes |
| 1e-06 | SZ3 | 9.41 | 18.0 | 42.9 | yes |
| 1e-06 | ZFP | 3.05 | 176.3 | 159.9 | yes |
| 1e-06 | ZFP tuned | 3.27 | 177.1 | 167.7 | yes |
| 0 | BZT-P lzma | 3.63 | 6.0 | 36.0 | yes |
| 0 | BZT-P zstd | 3.13 | 32.1 | 54.8 | yes |
| 0 | shuffle+zstd19 | 2.26 | 6.3 | 499.4 | yes |
| 0 | shuffle+lzma | 2.28 | 4.4 | 57.6 | yes |
| 0 | ZFP reversible | 1.28 | 101.6 | 81.3 | yes |

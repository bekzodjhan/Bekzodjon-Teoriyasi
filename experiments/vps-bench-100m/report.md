# Eksperiment: vps-bench-100m

**Natija:** `PASS` · **davomiyligi:** 67s · **kod:** 0

## Buyruq
```bash
bash -lc cd hpc && make -s && for th in 1 2 4; do ./build/bzt_hpc --n 100000000 --reps 3 --dataset uniform --threads $th; done
```

## Muhit
```
sana: 2026-12-21T16:26:22Z
host: v2202611461107561720
OS: Linux 6.12.118+deb13-amd64 x86_64
CPU: 4 ta
QEMU Virtual CPU version 2.5+
RAM: 7,8 GB
python: Python 3.13.5
g++: g++ (Debian 14.2.0-19) 14.2.0
buyruq: bash -lc cd hpc && make -s && for th in 1 2 4; do ./build/bzt_hpc --n 100000000 --reps 3 --dataset uniform --threads $th; done
```

## Tekshiruvlar
| ko'rsatkich | qiymat |
|---|---|
| muvaffaqiyatli qatorlar (✓/OK/PASS) | 0 |
| xato qatorlari (✗/FAIL/XATO) | 0 |

## Natija (oxirgi 25 qator)
```
dataset,method,threads,n,payload_bytes,total_bytes,enc_med_s,dec_med_s,enc_Mvals_s,dec_Mvals_s,peak_rss_mb,exact
uniform,uint32_memcpy,1,100000000,400000000,400000032,0.272806,0.284504,366.561,351.488,1529.46,yes
uniform,uint32_scalar,1,100000000,400000000,400000032,0.50411,0.319769,198.369,312.726,1529.46,yes
uniform,bzt30_scalar,1,100000000,375000000,375000032,0.4644,0.564966,215.332,177.002,1529.46,yes
uniform,delta_varint,1,100000000,474747479,474747511,1.92035,0.794987,52.0738,125.788,1985.55,yes
dataset,method,threads,n,payload_bytes,total_bytes,enc_med_s,dec_med_s,enc_Mvals_s,dec_Mvals_s,peak_rss_mb,exact
uniform,uint32_memcpy,2,100000000,400000000,400000032,0.136131,0.11974,734.589,835.143,1529.43,yes
uniform,uint32_scalar,2,100000000,400000000,400000032,0.404357,0.220555,247.306,453.401,1529.43,yes
uniform,bzt30_scalar,1,100000000,375000000,375000032,0.325339,0.428291,307.372,233.486,1529.43,yes
uniform,bzt30_omp,2,100000000,375000000,375000032,0.201917,0.246045,495.253,406.43,1529.43,yes
uniform,delta_varint,1,100000000,474747479,474747511,2.23007,0.814892,44.8416,122.716,1985.22,yes
dataset,method,threads,n,payload_bytes,total_bytes,enc_med_s,dec_med_s,enc_Mvals_s,dec_Mvals_s,peak_rss_mb,exact
uniform,uint32_memcpy,4,100000000,400000000,400000032,0.108962,0.118776,917.747,841.924,1529.34,yes
uniform,uint32_scalar,4,100000000,400000000,400000032,0.344709,0.173312,290.1,576.993,1529.34,yes
uniform,bzt30_scalar,1,100000000,375000000,375000032,0.309458,0.419376,323.145,238.45,1529.34,yes
uniform,bzt30_omp,4,100000000,375000000,375000032,0.163439,0.193032,611.85,518.049,1529.34,yes
uniform,delta_varint,1,100000000,474747479,474747511,2.0511,0.789462,48.7543,126.669,1984.9,yes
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

_To'liq log: `experiments/vps-bench-100m/run.log` · muhit: `experiments/vps-bench-100m/env.txt`_

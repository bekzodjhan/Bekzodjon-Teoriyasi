# Eksperiment: vps-codecs-20m

**Natija:** `PASS` · **davomiyligi:** 48s · **kod:** 0

## Buyruq
```bash
bash -lc cd hpc && make -s clean && make -s && for d in uniform sequential clustered lowcard sparse timestamps ids categorical; do ./build/bzt_hpc --n 20000000 --reps 3 --dataset $d --threads 4; done
```

## Muhit
```
sana: 2026-12-21T17:03:40Z
host: v2202611461107561720
OS: Linux 6.12.118+deb13-amd64 x86_64
CPU: 4 ta
QEMU Virtual CPU version 2.5+
RAM: 7,8 GB
python: Python 3.13.5
g++: g++ (Debian 14.2.0-19) 14.2.0
buyruq: bash -lc cd hpc && make -s clean && make -s && for d in uniform sequential clustered lowcard sparse timestamps ids categorical; do ./build/bzt_hpc --n 20000000 --reps 3 --dataset $d --threads 4; done
```

## Tekshiruvlar
| ko'rsatkich | qiymat |
|---|---|
| muvaffaqiyatli qatorlar (✓/OK/PASS) | 0 |
| xato qatorlari (✗/FAIL/XATO) | 0 |

## Natija (oxirgi 25 qator)
```
timestamps,bzt30_fast,1,20000000,75000000,75000032,0.0290682,0.0557057,688.038,359.029,308.77,no
timestamps,bzt30_fast_omp,4,20000000,75000000,75000032,0.0182208,0.0314268,1097.65,636.399,308.77,no
timestamps,dict,4,20000000,80000004,80000036,0.0250641,0.0198088,797.954,1009.65,311.586,yes
timestamps,adaptive,4,20000000,1406250,1406282,0.0175076,0.0262897,1142.36,760.754,311.586,yes
timestamps,delta_varint,1,20000000,20000004,20000036,0.0668578,0.0728921,299.142,274.378,311.586,yes
dataset,method,threads,n,payload_bytes,total_bytes,enc_med_s,dec_med_s,enc_Mvals_s,dec_Mvals_s,peak_rss_mb,exact
ids,uint32_memcpy,4,20000000,80000000,80000032,0.0297267,0.0198988,672.797,1005.08,308.781,yes
ids,uint32_scalar,4,20000000,80000000,80000032,0.0626551,0.0404344,319.208,494.629,308.781,yes
ids,bzt30_scalar,1,20000000,75000000,75000032,0.0588014,0.0879039,340.128,227.521,308.781,yes
ids,bzt30_omp,4,20000000,75000000,75000032,0.0341283,0.0433157,586.023,461.726,308.781,yes
ids,bzt30_fast,1,20000000,75000000,75000032,0.0293253,0.0540992,682.005,369.691,308.781,yes
ids,bzt30_fast_omp,4,20000000,75000000,75000032,0.0261563,0.0219566,764.635,910.89,308.781,yes
ids,dict,4,20000000,80000004,80000036,0.0277049,0.0183457,721.894,1090.17,311.566,yes
ids,adaptive,4,20000000,1406250,1406282,0.0216871,0.0259755,922.208,769.955,311.566,yes
ids,delta_varint,1,20000000,20000000,20000032,0.0701041,0.0628355,285.29,318.292,311.566,yes
dataset,method,threads,n,payload_bytes,total_bytes,enc_med_s,dec_med_s,enc_Mvals_s,dec_Mvals_s,peak_rss_mb,exact
categorical,uint32_memcpy,4,20000000,80000000,80000032,0.0232481,0.0193444,860.284,1033.89,308.699,yes
categorical,uint32_scalar,4,20000000,80000000,80000032,0.0589807,0.0411251,339.094,486.321,308.699,yes
categorical,bzt30_scalar,1,20000000,75000000,75000032,0.0770131,0.0892918,259.696,223.985,308.699,yes
categorical,bzt30_omp,4,20000000,75000000,75000032,0.0302957,0.0330191,660.16,605.71,308.699,yes
categorical,bzt30_fast,1,20000000,75000000,75000032,0.0275014,0.0553789,727.237,361.148,308.699,yes
categorical,bzt30_fast_omp,4,20000000,75000000,75000032,0.0179068,0.0320507,1116.9,624.012,308.699,yes
categorical,dict,4,20000000,7500037,7500069,0.224871,0.0441702,88.94,452.794,308.699,yes
categorical,adaptive,4,20000000,8906250,8906282,0.0421403,0.0460172,474.605,434.62,308.699,yes
categorical,delta_varint,1,20000000,20000000,20000032,0.0503018,0.0630911,397.6,317.002,308.699,yes
```

## Xulosa
Testlar o'tdi. Raqamlar yuqorida; ular o'zgarmagan bo'lsa, natija tasdiqlanadi.

_To'liq log: `experiments/vps-codecs-20m/run.log` · muhit: `experiments/vps-codecs-20m/env.txt`_

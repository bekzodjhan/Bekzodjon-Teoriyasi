# Eksperiment: vps-fast-100m

**Natija:** `PASS` · **davomiyligi:** 77s · **kod:** 0

## Buyruq
```bash
bash -lc cd hpc && make -s clean && make -s && for th in 1 2 4; do ./build/bzt_hpc --n 100000000 --reps 3 --dataset uniform --threads $th; done
```

## Muhit
```
sana: 2026-12-21T16:44:16Z
host: v2202611461107561720
OS: Linux 6.12.118+deb13-amd64 x86_64
CPU: 4 ta
QEMU Virtual CPU version 2.5+
RAM: 7,8 GB
python: Python 3.13.5
g++: g++ (Debian 14.2.0-19) 14.2.0
buyruq: bash -lc cd hpc && make -s clean && make -s && for th in 1 2 4; do ./build/bzt_hpc --n 100000000 --reps 3 --dataset uniform --threads $th; done
```

## Tekshiruvlar
| ko'rsatkich | qiymat |
|---|---|
| muvaffaqiyatli qatorlar (✓/OK/PASS) | 0 |
| xato qatorlari (✗/FAIL/XATO) | 0 |

## Natija (oxirgi 25 qator)
```
dataset,method,threads,n,payload_bytes,total_bytes,enc_med_s,dec_med_s,enc_Mvals_s,dec_Mvals_s,peak_rss_mb,exact
uniform,uint32_memcpy,1,100000000,400000000,400000032,0.105706,0.105413,946.022,948.648,1529.45,yes
uniform,uint32_scalar,1,100000000,400000000,400000032,0.32933,0.170526,303.647,586.421,1529.45,yes
uniform,bzt30_scalar,1,100000000,375000000,375000032,0.322766,0.446464,309.822,223.982,1529.45,yes
uniform,bzt30_fast,1,100000000,375000000,375000032,0.161865,0.257766,617.8,387.948,1529.45,yes
uniform,delta_varint,1,100000000,474747479,474747511,2.24593,0.805676,44.5249,124.119,1984.62,yes
dataset,method,threads,n,payload_bytes,total_bytes,enc_med_s,dec_med_s,enc_Mvals_s,dec_Mvals_s,peak_rss_mb,exact
uniform,uint32_memcpy,2,100000000,400000000,400000032,0.116035,0.105645,861.812,946.57,1529.42,yes
uniform,uint32_scalar,2,100000000,400000000,400000032,0.33526,0.174685,298.276,572.458,1529.42,yes
uniform,bzt30_scalar,1,100000000,375000000,375000032,0.332563,0.455628,300.695,219.477,1529.42,yes
uniform,bzt30_omp,2,100000000,375000000,375000032,0.223545,0.252488,447.337,396.058,1529.42,yes
uniform,bzt30_fast,1,100000000,375000000,375000032,0.160498,0.249607,623.06,400.63,1529.42,yes
uniform,bzt30_fast_omp,2,100000000,375000000,375000032,0.114747,0.162492,871.48,615.416,1529.42,yes
uniform,delta_varint,1,100000000,474747479,474747511,2.39798,0.854248,41.7017,117.062,1985.69,yes
dataset,method,threads,n,payload_bytes,total_bytes,enc_med_s,dec_med_s,enc_Mvals_s,dec_Mvals_s,peak_rss_mb,exact
uniform,uint32_memcpy,4,100000000,400000000,400000032,0.108403,0.106868,922.485,935.734,1529.41,yes
uniform,uint32_scalar,4,100000000,400000000,400000032,0.353663,0.172848,282.755,578.544,1529.41,yes
uniform,bzt30_scalar,1,100000000,375000000,375000032,0.324372,0.464928,308.288,215.087,1529.41,yes
uniform,bzt30_omp,4,100000000,375000000,375000032,0.138673,0.183487,721.118,544.997,1529.41,yes
uniform,bzt30_fast,1,100000000,375000000,375000032,0.167983,0.266612,595.298,375.077,1529.41,yes
uniform,bzt30_fast_omp,4,100000000,375000000,375000032,0.11171,0.133953,895.177,746.53,1529.41,yes
uniform,delta_varint,1,100000000,474747479,474747511,2.26027,0.927482,44.2424,107.819,1985.71,yes
```

## Xulosa
Testlar o'tdi. Raqamlar yuqorida; ular o'zgarmagan bo'lsa, natija tasdiqlanadi.

_To'liq log: `experiments/vps-fast-100m/run.log` · muhit: `experiments/vps-fast-100m/env.txt`_

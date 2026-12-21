# Eksperiment: vps-verify-01

**Natija:** `PASS` · **davomiyligi:** 6s · **kod:** 0

## Buyruq
```bash
./verify.sh
```

## Muhit
```
sana: 2026-12-21T16:24:49Z
host: v2202611461107561720
OS: Linux 6.12.118+deb13-amd64 x86_64
CPU: 4 ta
QEMU Virtual CPU version 2.5+
RAM: 7,8 GB
python: Python 3.13.5
g++: g++ (Debian 14.2.0-19) 14.2.0
buyruq: ./verify.sh
```

## Tekshiruvlar
| ko'rsatkich | qiymat |
|---|---|
| muvaffaqiyatli qatorlar (✓/OK/PASS) | 14 |
| xato qatorlari (✗/FAIL/XATO) | 0 |

## Natija (oxirgi 25 qator)
```
== 3. Son → belgi → son (qo'lda tekshiruv) ==
                  0  halqa=0000000000  nur=-  qaytdi=0  OK
                  7  halqa=7000000000  nur=-  qaytdi=7  OK
                 42  halqa=2400000000  nur=-  qaytdi=42  OK
               2026  halqa=6202000000  nur=-  qaytdi=2026  OK
        10123456789  halqa=9876543210  nur=1  qaytdi=10123456789  OK
   1000000000000001  halqa=1000000000  nur=000001  qaytdi=1000000000000001  OK
== 4. BZT-30 bit hisobi ==

1000 ta son: 3750 bayt = 3.75 bayt/son (matn: 11.00 bayt/son, 2.93x)
belgi matni: N=10123456789;R0=9;R1=8;R2=7;R3=6;R4=5;R5=4;R6=3;R7=2;R8=1;R9=0;Y10=1
== 5. Rasm generatsiyasi ==
  [32m✓[0m belgilar + poster chizildi (/tmp/ygoabt_img)
== 6. C++ yadro (ixtiyoriy) ==
dumped 1000 values to results/dump
dataset,method,threads,n,payload_bytes,total_bytes,enc_med_s,dec_med_s,enc_Mvals_s,dec_Mvals_s,peak_rss_mb,exact
uniform,uint32_memcpy,1,1000,4000,4032,2.565e-06,3.61e-07,389.864,2770.08,3.66406,yes
uniform,uint32_scalar,1,1000,4000,4032,2.053e-06,9.31e-07,487.092,1074.11,3.66406,yes
uniform,bzt30_scalar,1,1000,3750,3782,2.605e-06,3.356e-06,383.877,297.974,3.66406,yes
uniform,delta_varint,1,1000,4730,4762,1.2123e-05,5.24e-06,82.4878,190.84,3.78906,yes
BZT-30 reference: 6 test groups PASS
cross-check: 1000 values, 3750 bytes, byte-exact PASS
  [32m✓[0m C++ bayt-aniqligi (yangi build)

HAMMASI O'TDI ✓
```

## Xulosa
Testlar o'tdi. Raqamlar yuqorida; ular o'zgarmagan bo'lsa, natija tasdiqlanadi.

_To'liq log: `experiments/vps-verify-01/run.log` · muhit: `experiments/vps-verify-01/env.txt`_

# Eksperiment: local-verify-01

**Natija:** `PASS` · **davomiyligi:** 3s · **kod:** 0

## Buyruq
```bash
./verify.sh
```

## Muhit
```
sana: 2026-12-21T15:44:54Z
host: runtime-prpzyztrpodffgsz-5d6b64bcdf-nnt2h
OS: Linux 6.8.0-1055-gke x86_64
CPU: 4 ta
AMD EPYC 9B14
RAM: 15.6 GB
python: Python 3.13.15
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
  Pillow 13.0.0
  [32m✓[0m Pillow tayyor
  pytest 9.2.0
  [32m✓[0m pytest tayyor
== 2. YGÖABT testlari ==
  [32m✓[0m 22 passed in 0.72s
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
BZT-30 reference: 6 test groups PASS
cross-check: 1000 values, 3750 bytes, byte-exact PASS
  [32m✓[0m C++ bayt-aniqligi

HAMMASI O'TDI ✓
```

## Benchmark xulosasi
## Winners per dataset

| Dataset | Smallest payload | Fastest encode | Fastest decode |
|---|---|---|---|
| clustered | bzt30_scalar (3.75 B) | uint32_scalar (625 M/s) | uint32_scalar (2139 M/s) |
| lowcard | bzt30_scalar (3.75 B) | uint32_scalar (655 M/s) | uint32_scalar (2435 M/s) |
| sequential | delta_varint (1.00 B) | delta_varint (757 M/s) | uint32_scalar (2268 M/s) |
| sparse | delta_varint (1.08 B) | delta_varint (667 M/s) | uint32_scalar (2163 M/s) |
| uniform | bzt30_scalar (3.75 B) | uint32_scalar (662 M/s) | uint32_scalar (2757 M/s) |

## Correctness

## Xulosa
Testlar o'tdi. Raqamlar yuqorida; ular o'zgarmagan bo'lsa, natija tasdiqlanadi.

_To'liq log: `experiments/local-verify-01/run.log` · muhit: `experiments/local-verify-01/env.txt`_

# 17 · VPS tajribasi (2026-12-21)

Birinchi marta **boshqa mashinada** to‘liq sikl yurgizildi: o‘rnatish → tekshiruv →
benchmark → xato topish → tuzatish → qayta tekshiruv.

## 1. Muhit

| Parametr | Qiymat |
|---|---|
| OS | Debian 13 (kernel 6.12.118) |
| CPU | QEMU Virtual CPU version 2.5+ (KVM), **4 vCPU** |
| RAM | 7.8 GB (6.0 GB bo‘sh) |
| Disk | 157 GB (137 GB bo‘sh) |
| g++ | 14.2.0 |
| Python | 3.13.5 (venv) |
| Tarmoq | IPv4 62.83.128.93, port 22 |

## 2. Yugurishlar

| # | Eksperiment | Natija | Vaqt |
|---|---|---|---|
| 1 | `vps-verify-01` (`./verify.sh`) | **PASS** · 22 test, 14 ✓, 0 xato | 6 s |
| 2 | `vps-bench-20m` (5 dataset, 3 reps) | **PASS** | 39 s |
| 3 | `vps-bench-100m` (uniform, 1/2/4 thread) | **PASS** | 67 s |

Hisobotlar: `experiments/vps-verify-01/`, `experiments/vps-bench-20m/`,
`experiments/vps-bench-100m/`.

## 3. Natijalar — N = 100 000 000, uniform (median, 3 reps)

| Usul | Thread | Yozish M/s | O‘qish M/s | Bayt/qiymat |
|---|---:|---:|---:|---:|
| `uint32_memcpy` | 1 | 367 | 351 | 4.00 |
| `uint32_memcpy` | 4 | **918** | **842** | 4.00 |
| `bzt30_scalar` | 1 | 323 | 238 | 3.75 |
| `bzt30_omp` | 2 | 495 | 406 | 3.75 |
| `bzt30_omp` | 4 | **612** | **518** | 3.75 |
| `delta_varint` | 1 | 49 | 127 | 4.75 |

- **Hajm:** 3.75 / 4.00 = **6.25% kam** — tasdiqlandi.
- **Tezlik:** 612/918 = **0.67x** yozish, 518/842 = **0.62x** o‘qish.
- **OpenMP:** 1→2 thread **1.6x**, 1→4 thread **1.9x** (yozish), **2.2x** (o‘qish).
- **Xotira:** peak RSS **1.53 GB** = 15.3 bayt/qiymat (bashorat 15.5 ga mos).

N = 20 mln (uniform): `bzt30_scalar` 249/216, `bzt30_omp(4)` 427/468,
`uint32_memcpy` 679/859 (1) va 823/822 (4). Xulosa bir xil.

## 4. Topilgan xatolar (VPS tufayli)

### 4.1 Boshqa mashinada qurilgan binary → SIGILL

```
make: *** [Makefile:19: check] Ungültiger Maschinenbefehl
```

**Sabab:** yuklangan arxiv ichida sandbox’da (`-march=native`, AVX-512) qurilgan
`hpc/build/bzt_hpc` bor edi. QEMU CPU da AVX-512 yo‘q → illegal instruction.
`make` esa faylni «yangi» deb hisoblab qayta qurmadi.

**Tuzatish** (`2002e4e`):

- `verify.sh` — har safar `make clean && make`;
- `.gitignore` — `build/`, `*.o`;
- `experiments/upload.sh` — `git archive` (faqat kuzatiladigan fayllar);
- `Makefile` — `ARCH` parametri: VM uchun `make ARCH=x86-64-v2`.

### 4.2 `verify.sh` yolg‘on PASS berdi

```bash
make -s check 2>&1 | tail -2   # quvur exit kodini yutdi → ✓ deb yozdi
```

**Tuzatish:** `set -o pipefail` + aniq `if ... then ok else bad`.

Bu ikkisi — aynan shu turdagi tajriba uchun kerak bo‘lgan natija: **boshqa
mashina boshqa xatolarni ko‘rsatadi.**

## 5. Xulosa

| Da’vo | VPS natijasi |
|---|---|
| 30 bit / 6.25% tejash | ✅ tasdiqlandi |
| Son → belgi → son aynan | ✅ 22 test, cross-check |
| BZT-30 tezligi | ⚠️ memcpy dan 1.5–1.6x sekin (0.62–0.67x) |
| OpenMP masshtabi | ✅ 4 vCPU da 1.9x |
| N = 10⁹ | ❌ bu VPS da sig‘maydi (15.3 GB kerak, 7.8 GB bor) |
| 10x / 1000x | ❌ hech qanday o‘lchovda yo‘q |

## 6. Keyingi qadamlar

1. **SIMD-BP128 / FastPFor** bilan solishtirish — bir xil hajm, tezroq bo‘lishi mumkin.
2. **I/O-bound test** — sekin disk/tarmoqda BZT-30 yutadigan nuqtani topish.
3. **N = 10⁹** — 16 GB+ RAM li mashinada (yoki `--shard` bilan bo‘laklab).
4. **Langar jadvali** (`impl/notation.py`) ni BZT-30 bilan bir xil testda solishtirish.

## 7. Qanday takrorlash

```bash
export VPS_HOST=62.83.128.93 VPS_USER=bzt VPS_KEY=~/.ssh/bzt_vps
./experiments/upload.sh
python3 experiments/vps.py -- "cd ~/bzt && source ~/venv/bin/activate && ./verify.sh"
python3 experiments/vps.py -- "cd ~/bzt && source ~/venv/bin/activate && \
  ./experiments/run_experiment.sh vps-bench-100m -- bash -lc 'cd hpc && make -s && \
  for th in 1 2 4; do ./build/bzt_hpc --n 100000000 --reps 3 --dataset uniform --threads \$th; done'"
```

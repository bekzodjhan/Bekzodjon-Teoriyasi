# HPC / SLURM qo‘llanmasi

## Talablar

- Linux x86-64 (yoki mos C++17 kompilyatorli tizim)
- `g++` yoki boshqa C++17 compiler
- OpenMP
- SLURM (faqat klasterda)

## Lokal kompilyatsiya

```bash
g++ -O3 -march=native -std=c++17 -fopenmp src/bzt_hpc.cpp -o bzt_hpc
./bzt_hpc 10000000 5
```

Argumentlar: elementlar soni va takrorlar soni. 10 milliondan boshlang. 100 million va 1 milliard sinovlari RAMga qarab ishga tushiriladi.

## SLURM

1. Paketni klasterga ko‘chiring.
2. `scripts/run_slurm.sh` ichidagi partition, account va CPU/RAM talablarini klaster qoidalariga moslang.
3. `sbatch scripts/run_slurm.sh` buyrug‘ini yuboring.
4. `squeue -u "$USER"` bilan holatini tekshiring.
5. Tugagach `slurm-*.out` loglarni va natijalarni saqlang.

## Xotira bo‘yicha ogohlantirish

1 milliard `uint32_t` qiymatining o‘zi taxminan 4 GB. Bunga packed buffer, dekodlangan buffer, generator va runtime overhead qo‘shiladi. 1B test bir necha GBdan ancha ko‘p RAM talab qilishi mumkin. Job memory limitini administrator bilan kelishmasdan oshirmang. Avval 10M, keyin 100M sinang.

## Natijalarni e’lon qilishdan oldin

- CPU/GPU modelini yozing.
- Compiler va flagsni yozing.
- Thread soni va job limitlarini yozing.
- Har bir dataset uchun N va seedni yozing.
- To‘liq fayl hajmini, metadata bilan hisoblang.
- Loglarni saqlang.

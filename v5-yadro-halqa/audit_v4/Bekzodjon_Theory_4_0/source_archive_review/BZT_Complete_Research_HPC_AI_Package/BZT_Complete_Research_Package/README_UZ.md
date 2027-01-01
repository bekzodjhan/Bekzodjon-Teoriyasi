# Bekzodjon Theory (BZT) — to‘liq tadqiqot va HPC sinov paketi

**Versiya:** 1.0-draft  
**Maqom:** eksperimental tadqiqot konsepsiyasi; ilmiy yangilik va samaradorlik hali isbotlanmagan.

## Paket nimani o‘z ichiga oladi?

- `AI_CONTEXT.md` — boshqa AI tizimiga bir martada berish uchun loyiha konteksti va aniq topshiriq.
- `docs/BZT_THEORY.md` — konsepsiya, matematik ta’riflar, taxminlar va chegaralar.
- `docs/RESEARCH_PROTOCOL.md` — mustaqil, takrorlanadigan ilmiy sinov rejasi.
- `docs/HPC_GUIDE.md` — Linux/HPC/SLURM tizimida kompilyatsiya va ishga tushirish.
- `src/bzt_hpc.cpp` — C++17/OpenMP benchmark: UINT32 baseline va BZT-30 bit-packing.
- `src/bzt_reference.py` — Python etalon implementatsiya va testlar.
- `scripts/run_local.sh` — lokal sinov.
- `scripts/run_slurm.sh` — SLURM job array orqali HPC sinovi.
- `results/` — natijalarni saqlash uchun bo‘sh papka.

## Eng muhim ilmiy ogohlantirish

BZT-30 bu yerda `0 ... 999,999,999` diapazonidagi offsetlarni 30 bitda saqlash usuli sifatida berilgan. Bu diapazon uchun 30 bit yetishi matematik jihatdan to‘g‘ri, lekin **30-bit packingning o‘zi yangi algoritm yoki yangi kashfiyot emas**. 5×6 geometrik glyph — bitlarni ko‘rsatish vizualizatsiyasi; u alohida fizik kodlash yoki qo‘shimcha siqish bermaydi.

Haqiqiy ilmiy natija faqat BZT algoritmi bir xil sharoitda mos kuchli baseline’lardan yaxshiroq natija ko‘rsatsa yuzaga keladi. Hozirgi paket tezlik yoki 1000× siqish da’vosini qilmaydi.

## Tez boshlash

Linux/macOS (g++ va OpenMP kerak):

```bash
chmod +x scripts/run_local.sh
./scripts/run_local.sh
```

Python etalon:

```bash
python3 src/bzt_reference.py
```

HPC uchun `docs/HPC_GUIDE.md` va `scripts/run_slurm.sh` ni o‘qing. 1 milliard elementli sinov ko‘p RAM talab qiladi; klaster limitlariga moslang.

## Natijalarni talqin qilish

Benchmark faqat test qilingan apparat, kompilyator, flaglar, thread soni, dataset va takrorlar uchun xulosa beradi. Tezlik, xotira va fayl hajmini alohida o‘lchang. Faqat payload bitlarini hisoblab, metadata/paddingni tashlab ketmang.

## CSC bilan yozishma

Goethe Universität Frankfurt CSC ticket:
`Ticket#2026122110000022`

Kelgusidagi xatlarda ticket raqamini subject yoki xat matnida ko‘rsating. Ushbu paketning mavjudligi HPC ruxsati yoki ilmiy tasdiq olinganini anglatmaydi.

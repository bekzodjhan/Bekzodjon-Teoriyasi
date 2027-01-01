# Arxiv: HPC paketi va nazariy hujjatlar

Bu papkada 2025–2026-yillarda yozilgan mustaqil paket va nazariy hujjatlar saqlanadi. Ular
**arxiv** sifatida turadi: matnlardagi yo'llar (`src/`, `scripts/`, `docs/`) o'sha paytdagi
alohida paketga tegishli. Repozitoriydagi **joriy** kod boshqa joyda:

| Hujjat | Nima | Joriy holat |
|---|---|---|
| `README_UZ.md` | HPC/tadqiqot paketining o'zbekcha tavsifi | paketning 1.0-draft varianti |
| `README.txt` | o'sha paketning inglizcha qisqa tavsifi | 1.0-draft |
| `BZT_THEORY.md` | konsepsiya, ta'riflar, taxminlar | nazariy qoralama |
| `PRIOR_ART.md` | oldingi ishlar bilan solishtirish | qoralama |
| `RESEARCH_PROTOCOL.md` | mustaqil sinov rejasi (inglizcha) | amaldagi protokol |
| `bzt_research_protocol.md` | o'sha protokolning qisqa varianti | qoralama |
| `HPC_GUIDE.md` | Linux/SLURM da kompilyatsiya va ishga tushirish | amaliy qo'llanma |
| `BZT_HPC_README_UZ.txt` | HPC paketi uchun qisqa o'zbekcha yo'riqnoma | 1.0-draft |
| `CSC_EMAIL_EN.txt` | Goethe Universität CSC ga yozilgan xat | yuborilgan |

**Muhim:** bu papkadagi `bzt_hpc.cpp`, `bzt_reference.py`, `run_local.sh`, `run_slurm.sh` ning
eski nusxalari **qo'shilmadi** — ular `hpc/` dagi tuzatilgan versiyalardan pastroq (eski
nusxada `pack30` da ma'lumot poygasi bor edi). Joriy kod uchun:

- `hpc/bzt_hpc.cpp` — bayt-aniq, poygasiz C++ yadro, `make check` bilan
- `hpc/bzt_reference.py` — formatning me'yoriy ta'rifi
- `impl/` — Python kodek va 58 test

Bu hujjatlardagi da'volar ham o'sha tamoyilga bo'ysunadi: **isbotlangan / o'lchangan / gipoteza**
ajratiladi, 10× va 1000× da'volari hech qayerda natija sifatida berilmaydi.

# Eksperiment protokoli

Maqsad: **har bir natija o'lchangan, takrorlanadigan va hisobotli** bo'lsin.
Har bir yugurish `experiments/<id>/` papkasida qoladi: muhit, log, hisobot.

## Yugurish

```bash
./experiments/run_experiment.sh <id> -- <buyruq...>
./experiments/run_experiment.sh <id> --commit -- <buyruq...>   # + git commit
```

Misollar:

```bash
./experiments/run_experiment.sh vps-verify-01 -- ./verify.sh
./experiments/run_experiment.sh vps-bench-50m -- ./hpc/run_local.sh 50000000 5
./experiments/run_experiment.sh vps-hour-01 -- python3 impl/bzt_benchmark.py --seconds 3600
```

Natija:

```
experiments/<id>/
  env.txt      # host, CPU, RAM, python, g++
  run.log      # to'liq chiqish
  report.md    # natija, buyruq, jadval, xulosa
  results/     # hpc CSV + summary.md (bo'lsa)
```

## Hisobot formati

| Bo'lim | Nima yoziladi |
|---|---|
| Natija | `PASS` / `FAIL`, davomiylik, exit kod |
| Buyruq | aynan nima yurgizildi |
| Muhit | host, CPU modeli, RAM, versiyalar |
| Tekshiruvlar | ✓/OK qatorlar soni, xato qatorlari soni |
| Natija | oxirgi 25 qator |
| Benchmark | `hpc/results/summary.md` dan g'oliblar jadvali |
| Xulosa | nima tasdiqlandi / nima yiqildi |

## VPS talablari

| Resurs | Minimal | Tavsiya |
|---|---|---|
| OS | Ubuntu 22.04 / Debian 12 | shu |
| CPU | 2 vCPU | 4–8 vCPU (OpenMP masshtabi) |
| RAM | 4 GB | 16 GB (N=10⁹ uchun) |
| Disk | 10 GB | 40 GB (loglar + CSV) |
| Paketlar | `g++ make python3 python3-pip` | + `git` |

```bash
sudo apt update && sudo apt install -y build-essential python3 python3-pip git
python3 -m pip install --upgrade pillow pytest
```

## Xavfsiz ulanish

1. **Alohida foydalanuvchi** — `bzt` (root emas), `sudo` faqat paket o'rnatishga.
2. **Kalit** — parol emas; kalitni ish tugagach `authorized_keys` dan olib tashlash.
3. **Port** — 22 emas, boshqa port + `fail2ban`.
4. **Hech qachon** asosiy akkaunt parolini chatga yozmang.

## VPS tayyorlash (bir marta)

```bash
sudo bash vps_setup.sh "ssh-ed25519 AAAA... bzt-vps"
```

Skript: `bzt` foydalanuvchisi, faqat apt uchun sudo, SSH kalit, build-essential,
python3-venv, venv ichida pillow/pytest/paramiko, repo kloni va `./verify.sh`.

## VPS ga ulanish (paramiko)

Parol chatga yozilmaydi — muhit o'zgaruvchilari orqali beriladi: `VPS_HOST`, `VPS_USER`,
`VPS_PASSWORD` (yoki `VPS_KEY`) ni ro'yxatdan o'tkazing.

```bash
# tekshirish
python3 experiments/vps.py -- "uname -a && nproc && free -h | head -2"

# repo + tekshiruv (bir yugurishda)
python3 experiments/vps.py -- "git clone https://github.com/bekzodjhan/Bekzodjon-Teoriyasi.git bzt 2>/dev/null; cd bzt && ./verify.sh"

# hisobotli eksperiment
python3 experiments/vps.py -- "cd bzt && ./experiments/run_experiment.sh vps-50m -- ./hpc/run_local.sh 50000000 5"
```

`--upload fayl:/masofa` bilan lokal faylni yuborish mumkin.

## Ish tartibi (har safar)

1. `./verify.sh` — hammasi o'tdimi? (PASS bo'lmasa, keyingi qadam yo'q)
2. `./experiments/run_experiment.sh vps-baseline -- ./hpc/run_local.sh 10000000 3`
3. Asosiy tajriba (kattaroq N, ko'proq thread).
4. Kamchilik topilsa — **alohida commit**: kod + test + hisobot.
5. Hisobot commitga qo'shiladi (`--commit`).
6. Yangi ish — `experiments/<date>` branch + PR; `main` ga faqat tasdiqdan keyin.

## Nima "tasdiqlangan" hisoblanadi

- Son → belgi → son aynan qaytsa;
- BZT-30 hajmi 3.75 bayt/son bo'lsa (±0);
- Tezlik o'lchangan bo'lsa va **raqam bilan** yozilgan bo'lsa;
- Har bir da'vo yonida manba: `docs/14`, `docs/15` yoki shu papkadagi log.

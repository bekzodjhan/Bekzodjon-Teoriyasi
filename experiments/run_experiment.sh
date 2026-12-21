#!/usr/bin/env bash
# Bitta eksperiment: muhit + buyruq + natija + hisobot.
#
#   ./experiments/run_experiment.sh <id> -- <buyruq...>
#   ./experiments/run_experiment.sh <id> --commit -- <buyruq...>
#
# Natija: experiments/<id>/{env.txt,run.log,report.md,results/}
set -u
cd "$(dirname "$0")/.."

id=""
commit=0
while [ $# -gt 0 ]; do
  case "$1" in
    --commit) commit=1; shift ;;
    --) shift; break ;;
    *) id="$1"; shift ;;
  esac
done
if [ -z "$id" ] || [ $# -eq 0 ]; then
  echo "ishlatish: $0 <id> [--commit] -- <buyruq...>" >&2
  exit 2
fi

dir="experiments/$id"
rm -rf "$dir"
mkdir -p "$dir"

{
  echo "sana: $(date -u +%FT%TZ)"
  echo "host: $(hostname)"
  echo "OS: $(uname -srm)"
  echo "CPU: $(nproc) ta"
  grep -m1 "model name" /proc/cpuinfo 2>/dev/null | sed 's/.*: //'
  echo "RAM: $(awk '/MemTotal/{printf "%.1f GB", $2/1048576}' /proc/meminfo)"
  echo "python: $(python3 -V 2>&1)"
  echo "g++: $(g++ --version 2>/dev/null | head -1)"
  echo "buyruq: $*"
} > "$dir/env.txt"

rm -rf hpc/results
echo "== $id =="
start=$(date +%s)
set +e
"$@" 2>&1 | tee "$dir/run.log"
status=${PIPESTATUS[0]}
set -e
dur=$(( $(date +%s) - start ))

if [ -d hpc/results ]; then
  mkdir -p "$dir/results"
  cp hpc/results/*.csv hpc/results/summary.md "$dir/results/" 2>/dev/null
fi

if [ "$status" -eq 0 ]; then verdict="PASS"; else verdict="FAIL"; fi
fail_lines=$(grep -c -E "✗|FAIL|XATO|Traceback" "$dir/run.log" 2>/dev/null || true)
checks=$(grep -c -E "✓|OK|PASS" "$dir/run.log" 2>/dev/null || true)

{
  echo "# Eksperiment: $id"
  echo
  echo "**Natija:** \`$verdict\` · **davomiyligi:** ${dur}s · **kod:** $status"
  echo
  echo "## Buyruq"
  echo '```bash'
  echo "$*"
  echo '```'
  echo
  echo "## Muhit"
  echo '```'
  cat "$dir/env.txt"
  echo '```'
  echo
  echo "## Tekshiruvlar"
  echo "| ko'rsatkich | qiymat |"
  echo "|---|---|"
  echo "| muvaffaqiyatli qatorlar (✓/OK/PASS) | $checks |"
  echo "| xato qatorlari (✗/FAIL/XATO) | $fail_lines |"
  echo
  echo "## Natija (oxirgi 25 qator)"
  echo '```'
  tail -25 "$dir/run.log"
  echo '```'
  echo
  if [ -f "$dir/results/summary.md" ]; then
    echo "## Benchmark xulosasi"
    sed -n '/## Winners/,/## Correctness/p' "$dir/results/summary.md" | head -20
    echo
  fi
  echo "## Xulosa"
  if [ "$verdict" = "PASS" ]; then
    echo "Testlar o'tdi. Raqamlar yuqorida; ular o'zgarmagan bo'lsa, natija tasdiqlanadi."
  else
    echo "Test yiqildi — \`run.log\` ni ko'ring; sabab topilgach tuzatish alohida commit bo'ladi."
  fi
  echo
  echo "_To'liq log: \`$dir/run.log\` · muhit: \`$dir/env.txt\`_"
} > "$dir/report.md"

echo
echo "hisobot: $dir/report.md"

if [ "$commit" -eq 1 ]; then
  git add -f "$dir" >/dev/null 2>&1
  if git commit -q -m "experiment $id: $verdict (${dur}s)

$*
log: $dir/run.log"; then
    echo "commit: $(git rev-parse --short HEAD)"
  else
    echo "commit qilinmadi (o'zgarish yo'q)"
  fi
fi
exit "$status"

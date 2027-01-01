#!/usr/bin/env bash
# YGÖABT + BZT-30 to'liq tekshiruv. Har qanday mashinada ishlaydi.
#
# Usage: ./verify.sh [--strict] [--fail-fast]
#   --strict      a missing optional tool (g++, ruff, numpy) fails instead of skipping.
#                 Auto-enabled when CI=true.
#   --fail-fast   stop at the first failure instead of running every section.
set -u
set -o pipefail
cd "$(dirname "$0")"
fail=0
strict=0
fail_fast=0
[ "${CI:-}" = "true" ] && strict=1
for arg in "$@"; do
  case "$arg" in
    --strict)    strict=1 ;;
    --fail-fast) fail_fast=1 ;;
    *) printf "unknown argument: %s\n" "$arg" >&2; exit 2 ;;
  esac
done

tmpfiles=()
cleanup() { [ ${#tmpfiles[@]} -eq 0 ] || rm -rf "${tmpfiles[@]}"; }
trap cleanup EXIT

ok()  { printf "  \033[32m✓\033[0m %s\n" "$1"; }
bad() { printf "  \033[31m✗\033[0m %s\n" "$1"; fail=1; [ "$fail_fast" -eq 1 ] && finish; }
skip() {
  if [ "$strict" -eq 1 ]; then bad "$1 (strict mode: skipping is not allowed)"; else printf "  — %s\n" "$1"; fi
}
finish() {
  echo
  if [ "$fail" -eq 0 ]; then echo "HAMMASI O'TDI ✓"; else echo "XATOLAR BOR ✗ — yuqoridagi qatorlarni ko'ring"; fi
  exit "$fail"
}

# Gate on pytest's EXIT STATUS, never on the text "passed": a run that prints
# "1 failed, 9 passed" contains the word "passed" and would otherwise pass.
run_pytest() {
  local label="$1" dir="$2"; shift 2
  local out; out=$(mktemp); tmpfiles+=("$out")
  ( cd "$dir" && python3 -m pytest -q "$@" ) >"$out" 2>&1
  local rc=$?
  if [ "$rc" -eq 0 ]; then
    ok "$label: $(tail -1 "$out")"
  else
    bad "$label: $(tail -1 "$out")"
    tail -40 "$out"
  fi
  return "$rc"
}

echo "== 1. Python va kutubxonalar =="
python3 -c "import sys; print('  python', sys.version.split()[0])" || bad "python3 yo'q"
missing=""
python3 -c "import PIL" 2>/dev/null || missing="$missing pillow"
python3 -c "import pytest" 2>/dev/null || missing="$missing pytest"
if [ -n "$missing" ]; then
  echo "  o'rnatilmoqda:$missing"
  if python3 -m pip install --quiet --upgrade $missing 2>/dev/null \
     || python3 -m pip install --quiet --upgrade --break-system-packages $missing 2>/dev/null \
     || python3 -m pip install --quiet --user $missing 2>/dev/null; then
    ok "o'rnatildi:$missing"
  else
    bad "o'rnatib bo'lmadi:$missing (qo'lda: pip install $missing)"
  fi
fi
python3 -c "import PIL; print('  Pillow', PIL.__version__)" 2>/dev/null && ok "Pillow tayyor"
python3 -c "import pytest; print('  pytest', pytest.__version__)" 2>/dev/null && ok "pytest tayyor"

echo "== 2. YGÖABT testlari =="
run_pytest "YGÖABT" glyph

echo "== 3. Son → belgi → son (qo'lda tekshiruv) =="
(cd glyph && python3 - <<'PY'
import ygoabt as y
cases = [0, 7, 42, 2026, 10_123_456_789, 10**15 + 1]
for n in cases:
    sp = y.spec(n)
    back = y.to_number(sp)
    rings = "".join(str(m.digit) for m in sp.rings())
    rays = "".join(str(m.digit) for m in sp.rays()) or "-"
    print(f"  {n:>17}  halqa={rings}  nur={rays}  qaytdi={back}  "
          f"{'OK' if back == n else 'XATO'}")
PY
) || bad "belgi hisobi yiqildi"

echo "== 4. BZT-30 bit hisobi =="
(cd glyph && python3 demo_bzt.py | tail -3) || bad "BZT-30 demo yiqildi"

echo "== 5. Rasm generatsiyasi =="
imgdir=$(mktemp -d); tmpfiles+=("$imgdir")
(cd glyph && python3 ygoabt.py --out-dir "$imgdir" >/dev/null \
  && python3 poster.py --out "$imgdir/poster.png" >/dev/null) \
  && ok "belgilar + poster chizildi ($imgdir)" || bad "rasm chizilmadi"

echo "== 6. C++ yadro (ixtiyoriy) =="
if command -v g++ >/dev/null 2>&1; then
  # har doim qayta qurish: boshqa mashinada qurilgan binary SIGILL beradi
  if (cd hpc && make -s clean && make -s && make -s check); then
    ok "C++ bayt-aniqligi (yangi build)"
  else
    bad "C++ tekshiruv yiqildi"
  fi
else
  skip "g++ yo'q"
fi

echo "== 6b. Format benchmark (bench/) =="
run_pytest "bench" . bench/test_formats.py
if python3 -m bench.run --quick >/dev/null 2>&1; then
  ok "bench quick run -> bench/results/results_quick.json"
else
  bad "bench quick run yiqildi"
fi

echo "== 6c. BZT-X (bztx/) =="
run_pytest "bztx" . bztx/tests
if python3 -m bztx.run_all --quick >/dev/null 2>&1; then
  ok "bztx P0 run (natijalar yozilmaydi: --write kerak)"
else
  bad "bztx run_all --quick yiqildi"
fi
if python3 -m bztx.render_tables --check >/dev/null 2>&1; then
  ok "jadval bloklari JSON bilan mos (render_tables --check)"
else
  bad "jadval bloklari eskirgan: python3 -m bztx.render_tables"
fi

echo "== 6d. Ruff (bztx/) =="
if python3 -m ruff --version >/dev/null 2>&1; then
  if python3 -m ruff check bztx >/dev/null 2>&1; then
    ok "ruff check bztx toza"
  else
    bad "ruff: python3 -m ruff check bztx"
  fi
else
  skip "ruff yo'q"
fi

echo "== 7. Kodeklar va GNS =="
if python3 -c "import numpy" 2>/dev/null; then
  run_pytest "codecs" codecs
  if python3 gns/bzt_gns.py test >/dev/null 2>&1; then
    ok "GNS: chegaraviy holatlar + 500 arifmetik test"
  else
    bad "GNS testi yiqildi"
  fi
else
  skip "numpy yo'q"
fi

finish

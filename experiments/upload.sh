#!/usr/bin/env bash
# Repo ni VPS ga yuborish: git archive (faqat kuzatiladigan fayllar).
set -euo pipefail
cd "$(dirname "$0")/.."
tar=/tmp/bzt-upload.tar.gz
git archive --format=tar.gz -o "$tar" HEAD
echo "paket: $tar ($(du -h "$tar" | cut -f1))"
python3 experiments/vps.py --upload "$tar:/home/bzt/bzt.tar.gz" -- \
  "mkdir -p ~/bzt && rm -rf ~/bzt/hpc/build ~/bzt/hpc/results && tar xzf ~/bzt.tar.gz -C ~/bzt && rm ~/bzt.tar.gz && ls ~/bzt"

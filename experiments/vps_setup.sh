#!/usr/bin/env bash
# VPS tayyorlash: bzt foydalanuvchisi, SSH kalit, paketlar, venv.
#
#   sudo bash vps_setup.sh "ssh-ed25519 AAAA... izoh"
#
# Root sifatida yurgiziladi. Repo private bo'lsa, klon keyin SFTP bilan yuklanadi.
set -uo pipefail

PUBKEY="${1:-}"
if [ -z "$PUBKEY" ]; then
  echo "ishlatish: sudo bash $0 \"ssh-ed25519 AAAA...\"" >&2
  exit 2
fi
USER_NAME="${BZT_USER:-bzt}"
REPO="${BZT_REPO:-https://github.com/bekzodjhan/Bekzodjon-Teoriyasi.git}"
HOME_DIR="/home/$USER_NAME"

[ "$(id -u)" -eq 0 ] || { echo "root kerak: sudo bash $0 ..." >&2; exit 1; }

echo "== 1. foydalanuvchi: $USER_NAME =="
id "$USER_NAME" >/dev/null 2>&1 || useradd -m -s /bin/bash "$USER_NAME"
usermod -aG sudo "$USER_NAME" 2>/dev/null || true

echo "== 2. sudo: faqat apt =="
cat > /etc/sudoers.d/90-bzt-apt <<EOF
$USER_NAME ALL=(root) NOPASSWD: /usr/bin/apt-get, /usr/bin/apt
EOF
chmod 440 /etc/sudoers.d/90-bzt-apt

echo "== 3. SSH kalit =="
install -d -m 700 -o "$USER_NAME" -g "$USER_NAME" "$HOME_DIR/.ssh"
echo "$PUBKEY" > "$HOME_DIR/.ssh/authorized_keys"
chmod 600 "$HOME_DIR/.ssh/authorized_keys"
chown "$USER_NAME:$USER_NAME" "$HOME_DIR/.ssh/authorized_keys"

echo "== 4. paketlar =="
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq build-essential git python3 python3-venv python3-pip ca-certificates

echo "== 5. venv + python paketlar =="
[ -x "$HOME_DIR/venv/bin/python" ] || sudo -u "$USER_NAME" python3 -m venv "$HOME_DIR/venv"
sudo -u "$USER_NAME" "$HOME_DIR/venv/bin/pip" install -q --upgrade pip
sudo -u "$USER_NAME" "$HOME_DIR/venv/bin/pip" install -q pillow pytest paramiko

echo "== 6. repo =="
if [ ! -d "$HOME_DIR/bzt/.git" ]; then
  sudo -u "$USER_NAME" git clone -q "$REPO" "$HOME_DIR/bzt" \
    || echo "   clone qilinmadi (private repo) — keyin SFTP bilan yuklanadi"
fi

echo "== 7. tekshiruv =="
if [ -d "$HOME_DIR/bzt" ]; then
  sudo -u "$USER_NAME" bash -lc "source ~/venv/bin/activate && cd ~/bzt && ./verify.sh" \
    || echo "   verify hali o'tmadi (repo yo'q bo'lishi mumkin)"
fi

PORT=$(sshd -T 2>/dev/null | awk '/^port /{print $2; exit}')
echo
echo "TAYYOR. SSH: $USER_NAME@<host> -p ${PORT:-22}"
echo "Kalitni bekor qilish: sed -i '/openhands-bzt/d' $HOME_DIR/.ssh/authorized_keys"

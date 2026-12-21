"""VPS da buyruq yurgizish (paramiko). Parol chatga yozilmaydi.

    export VPS_HOST=... VPS_USER=... VPS_PASSWORD=...   # yoki --key
    python3 experiments/vps.py -- "cd Bekzodjon-Teoriyasi && ./verify.sh"
    python3 experiments/vps.py --upload verify.sh:/tmp/verify.sh -- "bash /tmp/verify.sh"

Xavfsizlik: alohida foydalanuvchi (root emas), ish tugagach parolni almashtiring
yoki kalitni authorized_keys dan olib tashlang.
"""
from __future__ import annotations

import argparse
import os
import sys
import time

try:
    import paramiko
except ImportError:  # pragma: no cover
    print("paramiko yo'q:  python3 -m pip install paramiko", file=sys.stderr)
    raise SystemExit(1)


def connect(host: str, user: str, port: int, key: str | None):
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    kw = dict(hostname=host, port=port, username=user, timeout=25,
              banner_timeout=25, auth_timeout=25)
    if key:
        kw["key_filename"] = os.path.expanduser(key)
    else:
        pw = os.environ.get("VPS_PASSWORD")
        if not pw:
            print("VPS_PASSWORD yo'q (yoki --key bering)", file=sys.stderr)
            raise SystemExit(2)
        kw["password"] = pw
    client.connect(**kw)
    return client


def run(client, cmd: str) -> int:
    chan = client.get_transport().open_session()
    chan.get_pty()
    chan.exec_command(cmd)
    while True:
        if chan.recv_ready():
            sys.stdout.write(chan.recv(65536).decode(errors="replace"))
            sys.stdout.flush()
        elif chan.exit_status_ready():
            break
        else:
            time.sleep(0.05)
    while chan.recv_ready():
        sys.stdout.write(chan.recv(65536).decode(errors="replace"))
    rc = chan.recv_exit_status()
    sys.stdout.flush()
    return rc


def upload(client, local: str, remote: str) -> None:
    sftp = client.open_sftp()
    sftp.put(local, remote)
    sftp.close()
    print(f"yuklandi: {local} -> {remote}")


def download(client, remote: str, local: str) -> None:
    sftp = client.open_sftp()
    sftp.get(remote, local)
    sftp.close()
    print(f"olindi: {remote} -> {local}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default=os.environ.get("VPS_HOST"))
    ap.add_argument("--user", default=os.environ.get("VPS_USER", "bzt"))
    ap.add_argument("--port", type=int, default=int(os.environ.get("VPS_PORT", "22")))
    ap.add_argument("--key", default=os.environ.get("VPS_KEY"))
    ap.add_argument("--upload", action="append", default=[], metavar="LOCAL:REMOTE")
    ap.add_argument("--download", action="append", default=[], metavar="REMOTE:LOCAL")
    ap.add_argument("cmd", nargs=argparse.REMAINDER)
    a = ap.parse_args()

    if not a.host:
        print("VPS_HOST yo'q (yoki --host bering)", file=sys.stderr)
        return 2
    cmd = " ".join(a.cmd).lstrip("-").strip()
    if not cmd:
        print("buyruq bering:  -- \"...\"", file=sys.stderr)
        return 2

    client = connect(a.host, a.user, a.port, a.key)
    try:
        for spec in a.upload:
            local, _, remote = spec.partition(":")
            upload(client, local, remote)
        rc = run(client, cmd)
        for spec in a.download:
            remote, _, local = spec.partition(":")
            download(client, remote, local)
    finally:
        client.close()
    print(f"\n[exit {rc}]")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())

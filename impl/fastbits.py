"""fastbits — bpack.c (C) uchun ctypes o'rami.

Birinchi chaqiriqda `libbpack.so` avtomatik kompilyatsiya qilinadi.
Agar gcc bo'lmasa, Python implementatsiyaga qaytadi (graceful fallback).
"""
from __future__ import annotations

import ctypes
import pathlib
import shutil
import subprocess

import bcodec as bc

_HERE = pathlib.Path(__file__).resolve().parent
_SRC = _HERE / "bpack.c"
_LIB = _HERE / "libbpack.so"

_lib = None


def _build() -> bool:
    global _lib
    if _lib is not None:
        return True
    if not _SRC.exists():
        return False
    cc = shutil.which("gcc") or shutil.which("cc") or shutil.which("clang")
    if not cc:
        return False
    if not _LIB.exists() or _LIB.stat().st_mtime < _SRC.stat().st_mtime:
        try:
            subprocess.run(
                [cc, "-O3", "-shared", "-fPIC", "-o", str(_LIB), str(_SRC)],
                check=True, capture_output=True,
            )
        except (subprocess.CalledProcessError, OSError):
            return False
    try:
        lib = ctypes.CDLL(str(_LIB))
    except OSError:
        return False
    lib.bpack_encode.restype = ctypes.c_size_t
    lib.bpack_encode.argtypes = [
        ctypes.POINTER(ctypes.c_uint64), ctypes.c_size_t, ctypes.c_int,
        ctypes.POINTER(ctypes.c_ubyte),
    ]
    lib.bpack_decode.restype = None
    lib.bpack_decode.argtypes = [
        ctypes.POINTER(ctypes.c_ubyte), ctypes.c_size_t, ctypes.c_int,
        ctypes.POINTER(ctypes.c_uint64),
    ]
    _lib = lib
    return True


def available() -> bool:
    return _build()


def encode(values, width: int) -> bytes:
    if not _build():
        return bc.encode_bits_fixed(values, width)
    vals = list(values)
    n = len(vals)
    arr = (ctypes.c_uint64 * n)(*vals)
    out = (ctypes.c_ubyte * ((n * width + 7) // 8))()
    size = _lib.bpack_encode(arr, n, width, out)
    return bytes(out[:size])


def decode(blob: bytes, count: int, width: int) -> list[int]:
    if not _build():
        return bc.decode_bits_fixed(blob, count, width)
    buf = (ctypes.c_ubyte * len(blob)).from_buffer_copy(blob)
    out = (ctypes.c_uint64 * count)()
    _lib.bpack_decode(buf, count, width, out)
    return list(out)

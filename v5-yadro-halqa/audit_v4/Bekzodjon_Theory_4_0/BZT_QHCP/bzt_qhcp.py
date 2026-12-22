#!/usr/bin/env python3
"""BZT-QHCP: bounded, integrity-checked classical message framing.

Wire layout (network byte order):
magic[4], version[u8], msg_type[u8], flags[u16], sequence[u64],
payload_len[u64], crc32[u32], sha256[32], payload[payload_len].
This is a framing layer, not a transport, encryption, ECC, or quantum protocol.
"""
from __future__ import annotations
from dataclasses import dataclass
import hashlib
import json
import struct
import zlib

MAGIC = b"BZQH"
VERSION = 1
MAX_PAYLOAD = 64 * 1024 * 1024
_HEADER = struct.Struct("!4sBBHQ Q I 32s".replace(" ", ""))
HEADER_SIZE = _HEADER.size

class FrameError(ValueError):
    """Malformed or integrity-invalid frame."""

@dataclass(frozen=True)
class Message:
    msg_type: int
    sequence: int
    payload: bytes
    flags: int = 0

def encode(message: Message, *, max_payload: int = MAX_PAYLOAD) -> bytes:
    if not isinstance(message.payload, bytes):
        raise TypeError("payload must be bytes")
    if not 0 <= message.msg_type <= 255:
        raise ValueError("msg_type must be in 0..255")
    if not 0 <= message.flags <= 65535:
        raise ValueError("flags must be in 0..65535")
    if not 0 <= message.sequence < (1 << 64):
        raise ValueError("sequence must be uint64")
    if len(message.payload) > max_payload:
        raise ValueError("payload exceeds configured limit")
    crc = zlib.crc32(message.payload) & 0xffffffff
    digest = hashlib.sha256(message.payload).digest()
    header = _HEADER.pack(MAGIC, VERSION, message.msg_type, message.flags,
                          message.sequence, len(message.payload), crc, digest)
    return header + message.payload

def decode(frame: bytes, *, max_payload: int = MAX_PAYLOAD) -> Message:
    if not isinstance(frame, (bytes, bytearray, memoryview)):
        raise TypeError("frame must be bytes-like")
    frame = bytes(frame)
    if len(frame) < HEADER_SIZE:
        raise FrameError("truncated header")
    magic, version, msg_type, flags, sequence, length, crc, digest = \
        _HEADER.unpack_from(frame)
    if magic != MAGIC:
        raise FrameError("bad magic")
    if version != VERSION:
        raise FrameError("unsupported protocol version")
    if length > max_payload:
        raise FrameError("payload exceeds configured limit")
    if len(frame) != HEADER_SIZE + length:
        raise FrameError("frame length mismatch")
    payload = frame[HEADER_SIZE:]
    if (zlib.crc32(payload) & 0xffffffff) != crc:
        raise FrameError("CRC32 mismatch")
    if not hashlib.sha256(payload).digest() == digest:
        raise FrameError("SHA-256 mismatch")
    return Message(msg_type, sequence, payload, flags)

def encode_json(obj, *, msg_type: int, sequence: int, flags: int = 0) -> bytes:
    """Canonical JSON: stable key order, compact separators, UTF-8, no NaN."""
    payload = json.dumps(obj, ensure_ascii=False, sort_keys=True,
                         separators=(",", ":"), allow_nan=False).encode("utf-8")
    return encode(Message(msg_type, sequence, payload, flags))

def decode_json(frame: bytes):
    message = decode(frame)
    try:
        value = json.loads(message.payload.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise FrameError("payload is not valid UTF-8 JSON") from exc
    return message, value

"""BZT-F: frame-of-reference codec for integer streams.

BZT-30 is the special case of this format with a fixed base of 10_000_000_000
and a width of 30 bits. BZT-F keeps the base in the header (or per block), so
the same codec covers any integer range and the bit width follows the data.

File layout (little endian):

    magic  4s   b"BZT5"
    ver    1B   format version (1)
    flags  1B   bit0: per-block base table
    width  1B   payload width in bits (1..64), 0 in block mode
    pad    1B
    count  8B   number of values
    base   8B   signed base (global mode)
    block  4B   values per block (block mode, 0 otherwise)
    [base table: per block, int64 base + uint8 width]
    payload     count * width bits, little-endian bit order
    crc32  4B   over header + payload
"""

import struct
import zlib

MAGIC = b"BZT5"
VERSION = 1
HEADER = struct.Struct("<4sBBBBQqI")


def bits_for(span):
    """Bits needed to store 0..span-1."""
    return max(1, (span - 1).bit_length())


def _pack_bits(values, width, base):
    out = bytearray((len(values) * width + 7) // 8)
    acc = 0
    nbits = 0
    pos = 0
    for v in values:
        acc |= (v - base) << nbits
        nbits += width
        while nbits >= 8:
            out[pos] = acc & 0xFF
            pos += 1
            acc >>= 8
            nbits -= 8
    if nbits:
        out[pos] = acc & 0xFF
    return bytes(out)


def _unpack_bits(payload, count, width, base):
    out = [0] * count
    acc = 0
    nbits = 0
    pos = 0
    mask = (1 << width) - 1
    for i in range(count):
        while nbits < width:
            acc |= payload[pos] << nbits
            pos += 1
            nbits += 8
        out[i] = (acc & mask) + base
        acc >>= width
        nbits -= width
    return out


def pack(values, block=0):
    """Serialise a non-empty sequence of ints. block>0 enables per-block bases."""
    values = [int(v) for v in values]
    if not values:
        raise ValueError("empty input")
    if block:
        parts = []
        table = bytearray()
        for i in range(0, len(values), block):
            chunk = values[i:i + block]
            base = min(chunk)
            width = bits_for(max(chunk) - base + 1)
            table += struct.pack("<qB", base, width)
            parts.append(_pack_bits(chunk, width, base))
        payload = b"".join(parts)
        header = HEADER.pack(MAGIC, VERSION, 1, 0, 0, len(values), 0, block) + bytes(table)
    else:
        base = min(values)
        width = bits_for(max(values) - base + 1)
        payload = _pack_bits(values, width, base)
        header = HEADER.pack(MAGIC, VERSION, 0, width, 0, len(values), base, 0)
    body = header + payload
    return body + struct.pack("<I", zlib.crc32(body) & 0xFFFFFFFF)


def unpack(blob):
    """Inverse of pack(); raises ValueError on any integrity or shape failure."""
    if len(blob) < HEADER.size + 4:
        raise ValueError("truncated frame")
    magic, ver, flags, width, _pad, count, base, block = HEADER.unpack_from(blob, 0)
    if magic != MAGIC:
        raise ValueError("bad magic")
    if ver != VERSION:
        raise ValueError("unsupported version")
    body, crc = blob[:-4], struct.unpack("<I", blob[-4:])[0]
    if zlib.crc32(body) & 0xFFFFFFFF != crc:
        raise ValueError("crc mismatch")
    off = HEADER.size
    if flags & 1:
        blocks = (count + block - 1) // block
        table = []
        for _ in range(blocks):
            b, w = struct.unpack_from("<qB", body, off)
            off += 9
            table.append((b, w))
        out = []
        for b, w in table:
            n = min(block, count - len(out))
            nbytes = (n * w + 7) // 8
            out += _unpack_bits(body[off:off + nbytes], n, w, b)
            off += nbytes
    else:
        out = _unpack_bits(body[off:], count, width, base)
        off = len(body)
    if len(out) != count:
        raise ValueError("count mismatch")
    return out

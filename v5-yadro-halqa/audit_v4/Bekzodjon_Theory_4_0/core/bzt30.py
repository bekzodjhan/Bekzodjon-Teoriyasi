"""BZT-30 v1: exact fixed-domain integer packing with metadata and CRC."""
from __future__ import annotations
import struct, zlib
MAGIC=b"BZT3"
VERSION=1
BASE=10_000_000_000
RANGE=1_000_000_000
BITS=30
_HEADER=struct.Struct("!4sBQI")
class CodecError(ValueError): pass

def encode(numbers):
    values=list(numbers)
    if len(values) >= 1 << 64: raise ValueError("too many values")
    out=bytearray((len(values)*BITS+7)//8)
    bitpos=0
    for n in values:
        if not isinstance(n,int) or isinstance(n,bool) or not BASE <= n < BASE+RANGE:
            raise ValueError("BZT-30 accepts integers in [10^10, 11*10^9)")
        v=n-BASE
        byte=bitpos>>3; shift=bitpos&7
        word=v<<shift
        for j in range(5):
            k=byte+j
            if k<len(out): out[k] |= (word>>(8*j))&255
        bitpos+=BITS
    crc=zlib.crc32(out)&0xffffffff
    return _HEADER.pack(MAGIC,VERSION,len(values),crc)+out

def decode(blob, *, max_items=100_000_000):
    blob=bytes(blob)
    if len(blob)<_HEADER.size: raise CodecError("truncated BZT-30 header")
    magic,version,count,crc=_HEADER.unpack_from(blob)
    if magic!=MAGIC or version!=VERSION: raise CodecError("unknown BZT-30 format")
    if count>max_items: raise CodecError("item count exceeds safety limit")
    payload=blob[_HEADER.size:]
    expected=(count*BITS+7)//8
    if len(payload)!=expected: raise CodecError("payload length mismatch")
    if zlib.crc32(payload)&0xffffffff != crc: raise CodecError("CRC32 mismatch")
    result=[]
    bitpos=0
    for _ in range(count):
        byte=bitpos>>3; shift=bitpos&7
        word=0
        for j in range(5):
            k=byte+j
            if k<len(payload): word |= payload[k]<<(8*j)
        result.append(BASE+((word>>shift)&((1<<BITS)-1)))
        bitpos+=BITS
    return result

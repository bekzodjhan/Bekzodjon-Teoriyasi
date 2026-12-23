"""BZT-L v1: lossless binary64 codec restricted to finite [0.5, 1)."""
import struct
import numpy as np
MAGIC=b"BTL1"
MAX_ITEMS=100_000_000

def encode(values):
    x=np.asarray(values,dtype=np.float64)
    if x.ndim!=1: raise ValueError("expected one-dimensional float64 array")
    if not np.all(np.isfinite(x)) or np.any(x<0.5) or np.any(x>=1.0):
        raise ValueError("domain is finite binary64 values in [0.5,1)")
    if x.size>MAX_ITEMS: raise ValueError("too many values")
    # Sterbenz lemma: 1-x is exact for x in [0.5,1].
    m=np.rint((1.0-x)*(2.0**53)).astype(np.uint64)
    width=max(int(m.max()).bit_length(),1) if m.size else 1
    shifts=np.arange(width-1,-1,-1,dtype=np.uint64)
    bits=((m[:,None]>>shifts)&1).astype(np.uint8) if m.size else np.empty((0,width),np.uint8)
    body=np.packbits(bits.ravel(),bitorder="big").tobytes()
    return MAGIC+struct.pack("!BQ",width,int(x.size))+body

def decode(blob):
    blob=bytes(blob)
    if len(blob)<13 or blob[:4]!=MAGIC: raise ValueError("invalid BZT-L header")
    width,count=struct.unpack_from("!BQ",blob,4)
    if not 1<=width<=53 or count>MAX_ITEMS: raise ValueError("invalid BZT-L metadata")
    nbits=width*count
    if len(blob)!=13+(nbits+7)//8: raise ValueError("BZT-L payload length mismatch")
    if count==0: return np.empty(0,dtype=np.float64)
    bits=np.unpackbits(np.frombuffer(blob[13:],np.uint8),bitorder="big")[:nbits]
    m=(bits.reshape(count,width).astype(np.uint64)<<np.arange(width-1,-1,-1,dtype=np.uint64)).sum(axis=1)
    if np.any(m>(1<<52)): raise ValueError("mantissa outside BZT-L domain")
    x=1.0-m.astype(np.float64)*(2.0**-53)
    if np.any(x<0.5) or np.any(x>=1.0): raise ValueError("decoded value outside domain")
    return x

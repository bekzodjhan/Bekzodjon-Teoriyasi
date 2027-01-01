"""BHK - BZT dumaloq (halqa) kodi: kodlash va rasmdan o'qish."""
import numpy as np, zlib, lzma, bz2, hashlib, math, cv2
from reedsolo import RSCodec, ReedSolomonError
R0 = 7                               # data rings start here; ring R0+nr holds the rotation pattern
ECC = {'L':0.14,'M':0.30,'H':0.50}   # parity share of each Reed-Solomon block
def cells(r): return int(2*math.pi*(r+0.5))
def capacity(nr, lv):
    if lv not in ECC: raise ValueError('unknown ECC level')
    if not isinstance(nr, int) or nr < 1 or nr > 10000: raise ValueError('invalid ring count')
    total = sum(cells(r) for r in range(R0, R0+nr))//8
    B = math.ceil(total/255); L = total//B; ns = int(round(L*ECC[lv]))
    return B, L, ns, B*(L-ns)
def stream(n, tag):
    out=b''; i=0
    while len(out)<n: out+=hashlib.sha256(tag+i.to_bytes(4,'big')).digest(); i+=1
    return np.frombuffer(out[:n],np.uint8)
METHODS=[(lambda b:b, lambda b:b),(lambda b:zlib.compress(b,9),zlib.decompress),
         (lambda b:lzma.compress(b,preset=9),lzma.decompress),(bz2.compress,bz2.decompress)]
def pack(payload, kind):
    m, body = min(((i,f(payload)) for i,(f,_) in enumerate(METHODS)), key=lambda t:len(t[1]))
    head = b'BZ'+bytes([kind,m])+len(body).to_bytes(4,'big')+hashlib.sha256(payload).digest()[:8]
    return head+body
def sync_bits(nr): return (stream(cells(R0+nr),b'sync')&1).astype(np.uint8)
def encode(payload, kind=1, lv='M'):
    blob = pack(payload, kind); nr=4
    while capacity(nr,lv)[3] < len(blob): nr+=1
    B,L,ns,cap = capacity(nr,lv); data = blob+bytes(cap-len(blob))
    rs = RSCodec(ns); blocks=[bytes(rs.encode(data[i*(L-ns):(i+1)*(L-ns)])) for i in range(B)]
    inter = np.array([blocks[b][j] for j in range(L) for b in range(B)],np.uint8)
    n = sum(cells(r) for r in range(R0,R0+nr))
    bits = np.zeros(n,np.uint8); bits[:8*len(inter)] = np.unpackbits(inter)
    bits ^= stream(n,b'mask')&1
    return dict(nr=nr,lv=lv,bits=bits,blob=len(blob),cap=cap)
def outer(nr): return R0+nr+3          # outer edge of the locator ring, in modules
def render(code, px=8, quiet=4):
    nr=code['nr']; Ro=outer(nr); S=int((Ro+quiet)*2*px)
    y,x=np.mgrid[0:S,0:S]; x=(x+0.5-S/2)/px; y=(y+0.5-S/2)/px
    r=np.hypot(x,y); th=np.mod(np.arctan2(y,x),2*math.pi)
    img=np.full((S,S),255,np.uint8)
    img[(r<2)|((r>=3)&(r<4))]=0
    img[(r>=Ro-1)&(r<Ro)]=0
    off=0
    for ring,bits in [(R0+nr,sync_bits(nr))]+[(R0+i,None) for i in range(nr)]:
        n=cells(ring)
        if bits is None: bits=code['bits'][off:off+n]; off+=n
        sel=(r>=ring)&(r<ring+1); idx=np.minimum((th[sel]/(2*math.pi)*n).astype(int),n-1)
        img[sel]=np.where(bits[idx]==1,0,255)
    return img
def _safe_decompress(method, body, limit=64*1024*1024):
    if method == 0:
        if len(body) > limit: raise ValueError('payload exceeds safety limit')
        return body
    if method == 1:
        obj = zlib.decompressobj()
        out = obj.decompress(body, limit + 1)
        if len(out) > limit or obj.unconsumed_tail: raise ValueError('decompressed payload exceeds safety limit')
        out += obj.flush()
        if len(out) > limit or not obj.eof: raise ValueError('invalid or oversized zlib stream')
        return out
    if method == 2:
        dec = lzma.LZMADecompressor()
        out = dec.decompress(body, max_length=limit + 1)
        if len(out) > limit or not dec.eof: raise ValueError('invalid or oversized LZMA stream')
        return out
    if method == 3:
        dec = bz2.BZ2Decompressor()
        out = dec.decompress(body, max_length=limit + 1)
        if len(out) > limit or not dec.eof: raise ValueError('invalid or oversized bzip2 stream')
        return out
    raise ValueError('unknown compression method')

def decode(img, nr, lv):
    """nr, lv are fixed by the print profile. Returns (kind, payload) or raises."""
    if img is None or not isinstance(img, np.ndarray) or img.ndim != 2 or img.size == 0:
        raise ValueError('expected a non-empty grayscale image')
    if img.dtype != np.uint8 or min(img.shape) < 32 or max(img.shape) > 20000:
        raise ValueError('unsupported image type or dimensions')
    B,L,ns,cap=capacity(nr,lv)
    g=cv2.GaussianBlur(img,(3,3),0)
    _,bw=cv2.threshold(g,0,255,cv2.THRESH_BINARY_INV+cv2.THRESH_OTSU)
    cs,_=cv2.findContours(bw,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    if not cs: raise ValueError('no locator contour found')
    c=max(cs,key=lambda c:cv2.contourArea(cv2.convexHull(c)))
    if len(c) < 5: raise ValueError('locator contour is insufficient for ellipse fitting')
    (cx,cy),(w,h),ang=cv2.fitEllipse(cv2.convexHull(c))
    Ro=outer(nr); a=math.radians(ang); Rm=np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]])
    A=Rm@np.diag([w/2/Ro,h/2/Ro])@Rm.T
    gf=g.astype(np.float32)
    def sample(rad,th):
        p=A@np.vstack([rad*np.cos(th),rad*np.sin(th)])
        mx=(p[0]+cx-0.5).astype(np.float32); my=(p[1]+cy-0.5).astype(np.float32); N=len(mx); pad=(-N)%1024
        mx=np.pad(mx,(0,pad)).reshape(-1,1024); my=np.pad(my,(0,pad)).reshape(-1,1024)
        return cv2.remap(gf,mx,my,cv2.INTER_LINEAR,borderValue=255).ravel()[:N]
    n=cells(R0+nr); ref=1.0-2.0*sync_bits(nr); base=2*math.pi*(np.arange(n)+0.5)/n
    fine=8; ang=2*math.pi*np.arange(n*fine)/(n*fine)
    vals=sample(R0+nr+0.5,(base[0]+ang)).astype(np.float64); vals-=vals.mean()
    grid=vals[(np.arange(n*fine)[:,None]+fine*np.arange(n)[None,:])%(n*fine)]
    score=grid@ref; top=score>=score.max()-0.02*abs(score.max())
    th0=float(np.angle(np.exp(1j*ang[top]).mean()))
    T=cv2.threshold(g,0,255,cv2.THRESH_OTSU)[0]
    bits=[]
    for ring in range(R0,R0+nr):
        m=cells(ring); th=th0+2*math.pi*(np.arange(m)+0.5)/m; dt=0.2*2*math.pi/m
        v=sum(sample(ring+0.5+dr,th+s*dt) for dr,s in [(0,0),(.18,0),(-.18,0),(0,1),(0,-1)])/5
        bits.append((v<T).astype(np.uint8))
    bits=np.concatenate(bits); bits^=stream(len(bits),b'mask')&1
    if len(bits) < 8*B*L: raise ValueError('insufficient sampled data bits')
    inter=np.packbits(bits[:8*B*L]).reshape(L,B)
    rs=RSCodec(ns); data=b''.join(bytes(rs.decode(inter[:,b].tobytes())[0]) for b in range(B))
    if data[:2]!=b'BZ': raise ValueError('header')
    kind,m=data[2],data[3]; ln=int.from_bytes(data[4:8],'big')
    if m >= len(METHODS): raise ValueError('unknown compression method')
    if ln > len(data)-16: raise ValueError('declared body length exceeds decoded data')
    body=data[16:16+ln]
    payload=_safe_decompress(m, body)
    if hashlib.sha256(payload).digest()[:8]!=data[8:16]: raise ValueError('payload hash mismatch')
    return kind,payload
# ---- BZT-L: lossless float64 in [0.5,1): x = 1 - m*2^-53
def bztl_pack(x):
    """Lossless float64 codec for finite values in [0.5, 1)."""
    x = np.asarray(x, dtype=np.float64)
    if x.ndim != 1:
        raise ValueError("BZT-L expects a one-dimensional array")
    if not np.all(np.isfinite(x)) or np.any(x < 0.5) or np.any(x >= 1.0):
        raise ValueError("BZT-L domain is finite float64 values in [0.5, 1)")
    # Sterbenz-exact subtraction on this interval; every binary64 value in
    # [0.5, 1) lies on the 2^-53 grid.
    m = np.rint((1.0 - x) * (2.0**53)).astype(np.uint64)
    width = max(int(m.max()).bit_length(), 1) if m.size else 1
    if width > 53:
        raise AssertionError("internal BZT-L width invariant failed")
    header = b"BTL1" + bytes([width]) + len(x).to_bytes(8, "big")
    if not m.size:
        return header
    shifts = np.arange(width - 1, -1, -1, dtype=np.uint64)
    bits = ((m[:, None] >> shifts) & 1).astype(np.uint8)
    return header + np.packbits(bits.ravel(), bitorder="big").tobytes()

def bztl_unpack(data):
    """Decode BZT-L v1 stream, rejecting malformed or oversized buffers."""
    if not isinstance(data, (bytes, bytearray, memoryview)):
        raise TypeError("BZT-L input must be bytes-like")
    data = bytes(data)
    if len(data) < 13 or data[:4] != b"BTL1":
        raise ValueError("invalid BZT-L header")
    width = data[4]
    n = int.from_bytes(data[5:13], "big")
    if not 1 <= width <= 53:
        raise ValueError("invalid BZT-L bit width")
    if n > 100_000_000:
        raise ValueError("BZT-L element count exceeds safety limit")
    bit_count = n * width
    expected = 13 + (bit_count + 7) // 8
    if len(data) != expected:
        raise ValueError("BZT-L buffer length mismatch")
    if n == 0:
        return np.empty(0, dtype=np.float64)
    raw = np.unpackbits(np.frombuffer(data[13:], np.uint8), bitorder="big")[:bit_count]
    bits = raw.reshape(n, width).astype(np.uint64)
    m = (bits << np.arange(width - 1, -1, -1, dtype=np.uint64)).sum(axis=1)
    if np.any(m > (1 << 52)):
        raise ValueError("BZT-L decoded mantissa outside domain")
    x = 1.0 - m.astype(np.float64) * (2.0**-53)
    if np.any(x < 0.5) or np.any(x >= 1.0):
        raise ValueError("BZT-L decoded value outside domain")
    return x

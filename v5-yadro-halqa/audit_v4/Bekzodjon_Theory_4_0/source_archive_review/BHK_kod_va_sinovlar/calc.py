import numpy as np, json, math, zlib
from decimal import Decimal as D, getcontext
getcontext().prec=60
R={}
# ---- original BZT-R (from the book's definitions), p=6, exact decimal arithmetic
def enc(x,p=6,edge=D('0.1')):
    x=D(x); n=int(x.to_integral_value(rounding='ROUND_FLOOR')); f=x-n; d=1-f
    if d>=edge:
        return (n,0,0,int((f*10**p).to_integral_value()))
    k=-d.adjusted()-1; y=d.scaleb(k+1); m=int(y.scaleb(p).to_integral_value())
    if m>=10**(p+1) and k>0: k-=1; m=10**p
    if k>15: return (n+1,0,0,0)
    return (n,1,k,m)
def dec(c,p=6):
    n,mode,k,m=c
    return n+D(m).scaleb(-p) if mode==0 else n+1-D(m).scaleb(-p).scaleb(-(k+1))
key=lambda c:(c[0],c[1],c[2],-c[3] if c[1] else c[3])
pi=D('3.14159265358979323846264338327950288')
rows=[]
for k in [0,1,2,3,4,5,6,8]:
    x=1-pi.scaleb(-(k+1))
    rows.append([k,str(x.quantize(D('1e-12'))),float(abs(x.quantize(D('1e-6'))-x)),float(abs(dec(enc(x))-x))])
R['t32']=rows
f=np.float32(1)-np.float32(1e-7)
R['f32_1e7']=[float(1-np.float64(f)), float(abs((1-np.float64(np.float32(1-1e-7)))-1e-7)/1e-7*100)]
R['bzt_1e7_exact']=str(1-dec(enc(D(1)-D('1e-7'))))
rng=np.random.default_rng(1)
xs=[D(repr(float(v))) for v in rng.random(10000)]+[1-D(repr(float(u))).scaleb(-int(k)) for u,k in zip(rng.random(10000),rng.integers(1,14,10000))]
s=sorted(xs); cs=[enc(v) for v in s]
R['viol_code']=sum(key(a)>key(b) for a,b in zip(cs,cs[1:]))
tk=lambda c:(c[0],c[1],c[2],c[3])
R['viol_text']=sum(tk(a)>tk(b) for a,b in zip(cs,cs[1:]))
R['max_m']=max(c[3] for c in cs if c[1]); R['m_bits']=R['max_m'].bit_length()
R['bits_real']=dict(core0=1+4+24, full=24+1+4+24)
R['tiny']=str(dec(enc(D('1e-35'))))
R['halfopen']={'H1_book':'[0.99, 0.9)'}
# ---- user's proposal: first ring boundary at 0.999
def worst_rel(edge,lo,hi,N=4000):
    r=np.random.default_rng(5); w=0
    for e in r.uniform(math.log10(lo),math.log10(hi),N):
        d=D(repr(float(10**e))); w=max(w,float(abs((1-dec(enc(1-d,edge=D(edge))))-d)/d))
    return w
bands=[(0.1,0.5),(0.01,0.1),(0.001,0.01),(1e-6,0.001)]
R['edge']={e:[worst_rel(e,*b) for b in bands] for e in ['0.1','0.01','0.001']}
# ---- format shoot-out on [0,1]
def posit_q(v,n=16,es=2):
    if v<=0: return 0.0
    m,e=math.frexp(v); m*=2; e-=1
    k=e>>es; ex=e-(k<<es)
    reg=('1'*(k+1)+'0') if k>=0 else ('0'*(-k)+'1')
    bits=reg+format(ex,'0%db'%es)+format(int((m-1)*2**52),'052b')
    L=n-1
    if len(bits)<=L: bits=bits+'0'*(L-len(bits)+1)
    val=int(bits[:L],2); g=bits[L]=='1'; st='1' in bits[L+1:]
    if g and (st or val&1): val+=1
    val=max(1,min(val,(1<<L)-1))
    s=format(val,'0%db'%L); r=s[0]; run=len(s)-len(s.lstrip(r)); k=run-1 if r=='1' else -run
    rest=s[run+1:]; ex=int((rest[:es]+'0'*es)[:es],2) if es else 0; fr=rest[es:]
    return 2.0**(k*(1<<es)+ex)*(1+(int(fr,2)/2**len(fr) if fr else 0))
def sets():
    r=np.random.default_rng(7); N=20000
    u=r.random(N); side=u>0.5; dU=np.minimum(u,1-u)
    d1=10**r.uniform(-7,-1,N)
    return {'tekis':(side,dU),'1 ga yaqin':(np.ones(N,bool),d1),'0 ga yaqin':(np.zeros(N,bool),d1)}
vec=np.vectorize
def fmts(side,d,x):
    out={}
    def direct(v): return v, 1-v
    out['float32']=direct(x.astype(np.float32).astype(float))
    out['fixed32']=direct(np.round(x*(2**32-1))/(2**32-1))
    out['posit32']=direct(vec(lambda v:posit_q(v,32))(x))
    q=d.astype(np.float32).astype(float); out['BZT-32']=(np.where(side,1-q,q),np.where(side,q,1-q),q)
    out['float16']=direct(x.astype(np.float16).astype(float))
    out['fixed16']=direct(np.round(x*65535)/65535)
    out['posit16']=direct(vec(lambda v:posit_q(v,16))(x))
    q=d.astype(np.float16).astype(float); out['BZT-16']=(np.where(side,1-q,q),np.where(side,q,1-q),q)
    return out
R['shoot']={}
for name,(side,d) in sets().items():
    x=np.where(side,1-d,d); res={}
    for fn,o in fmts(side,d,x).items():
        if fn.startswith('BZT'):
            q=o[2]; rel=np.abs(q-d)/d; ab=np.abs(q-d)
        else:
            dq=np.where(side,1-o[0],o[0]); rel=np.abs(dq-d)/d; ab=np.abs(o[0]-x)
        res[fn]=[float(np.median(rel)),float(rel.max()),float(ab.max())]
    R['shoot'][name]=res
# ---- compression
N=1_000_000; comp={}
data={'Gauss':rng.standard_normal(N),"Og'ir dum":rng.standard_t(3,N),'Tekis':rng.uniform(-1,1,N)}
for nm,a in data.items():
    a=a.astype(np.float32); B=a.reshape(-1,250)
    lo=B.min(1,keepdims=True); hi=B.max(1,keepdims=True); st=(hi-lo)/15
    q=np.round((B-lo)/st).astype(np.uint8); rec=lo+q*st
    pk=(q.ravel()[0::2]<<4|q.ravel()[1::2]).tobytes()
    meta=np.hstack([lo,st]).astype(np.float32).tobytes()
    snr=10*np.log10(np.mean(B**2)/np.mean((rec-B)**2))
    comp[nm]=[a.nbytes/(len(pk)+len(meta)), a.nbytes/(len(zlib.compress(pk,9))+len(meta)), float(snr), a.nbytes/len(zlib.compress(a.tobytes(),9))]
R['comp']=comp
rb=rng.bytes(N); R['random_zlib']=len(zlib.compress(rb,9))/N
# ---- science
f32=lambda v: float(np.float32(v))
S={}
def both(d): 
    return dict(d=d, f32=1-f32(1-d), bzt=f32(d), k=int(-math.floor(math.log10(d)*1))-1 if d<0.1 else 0)
S['Matematika']=both(1e-10)
g=7000/0.93827208816; S['lhc_d']=1/(g*g*(1+math.sqrt(1-1/(g*g)))); S['lhc_g']=g
for nm,d in [('lhc',S['lhc_d']),('grav',3.986004418e14/(6371000*299792458**2))]:
    S[nm]=both(d)
def gam(d): return float('inf') if d==0 else 1/math.sqrt(d*(2-d))
S['gamma']=[gam(S['lhc']['d']),gam(S['lhc']['f32']),gam(S['lhc']['bzt'])]
S['grav_us']=[S['grav'][t]*86400e6 for t in ['d','f32','bzt']]
dd=-math.expm1(-1e-4/1000); S['neuro']=both(dd)
S['neuro_tau']=[1e-4/-math.log1p(-S['neuro'][t]) for t in ['d','f32','bzt']]
S['dna']=both(1e-10); S['dna_mut']=[6.2e9*S['dna'][t] for t in ['d','f32','bzt']]
n=10; M=2**n; a=np.full(M,1/math.sqrt(M))
for _ in range(int(math.pi/4*math.sqrt(M))):
    a[3]*=-1; a=2*a.mean()-a
S['grover']=both(float(np.sum(np.delete(a,3)**2))); S['grover_it']=int(math.pi/4*math.sqrt(M))
z=np.array([20.]+[0.]*9); rest=9*math.exp(-20); S['ai']=both(rest/(1+rest))
S['ai_loss']=[-math.log1p(-S['ai'][t]) for t in ['d','f32','bzt']]
R['sci']=S
json.dump(R,open('results.json','w'),indent=1,default=float)

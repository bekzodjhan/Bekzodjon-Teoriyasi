"""Tarixiy tajriba fragmenti: `calc.py` dan `exec` bilan kod bo'lak oladi.

Mustaqil modul emas (shu katalogdan turib ishga tushiriladi) va `bhk` moduliga tayanadi,
u repoda yo'q. Qayta o'lchash uchun `bztx/` modullaridan foydalaning; bu fayl
natijalarning kelib chiqishini ko'rsatish uchun saqlanadi.
"""
# ruff: noqa: F821
import bhk, numpy as np, cv2, math, json, time, zlib, lzma, bz2, segno, os
exec(open('calc.py').read().split('def sets')[0].split("# ---- format shoot-out on [0,1]")[1])  # posit_q
rng=np.random.default_rng(11); R={}; os.makedirs('fig',exist_ok=True)
# ---- ten intervals
R['rings']=[]
for k in range(1,11):
    d=10**rng.uniform(-(k+1),-k,400); x=1-d
    rel=lambda dq:[float(np.median(np.abs(dq-d)/d)),float(np.max(np.abs(dq-d)/d))]
    pq=np.array([posit_q(v,32) for v in x])
    res=dict(float32=rel(1-x.astype(np.float32).astype(float)),posit32=rel(1-pq),BZT32=rel(d.astype(np.float32).astype(float)))
    ex=[]
    for y in [1,1.5,2,2.5,3,4,5,6,7.5,9]:
        dd=y*10.0**-(k+1); m=round(dd*2**53)
        ex.append([y,dd,float(1-np.float64(np.float32(1-dd))),float(np.float32(dd)),m,m.bit_length()])
    lo=math.ceil(10.0**-(k+1)*2**53); hi=int(10.0**-k*2**53); N=100000
    m=rng.integers(lo,hi,N); xs=1.0-m.astype(float)*2.0**-53
    raw=xs.tobytes(); sh=np.frombuffer(raw,np.uint8).reshape(N,8).T.tobytes(); packed=bhk.bztl_pack(xs)
    ok=bool(np.array_equal(bhk.bztl_unpack(packed).view(np.uint64),xs.view(np.uint64)))
    sizes=dict(raw=len(raw),zlib=len(zlib.compress(raw,9)),lzma=len(lzma.compress(raw,preset=9)),shuffle=len(lzma.compress(sh,preset=9)),bztl=len(packed),limit=math.ceil(N*math.log2(hi-lo)/8))
    R['rings'].append(dict(k=k,res=res,ex=ex,sizes=sizes,ok=ok,N=N))
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    o=np.argsort(d); fig,ax=plt.subplots(figsize=(7,2.9),dpi=170)
    for nm,q,c in [('float32',1-x.astype(np.float32).astype(float),'#8890a8'),('posit32',1-pq,'#3d7be0'),('BZT-32',d.astype(np.float32).astype(float),'#d9a441')]:
        e=np.abs(q-d)/d; ax.loglog(d[o],np.maximum(e[o],1e-12),'.',ms=2.5,color=c,label=nm)
    ax.set_title(f'{k}-oraliq: 400 ta sonda nisbiy xato',fontsize=10); ax.set_xlabel('d = 1 − x'); ax.grid(alpha=.25); ax.legend(fontsize=7,markerscale=3); fig.tight_layout(); fig.savefig(f'fig/ring{k}.png'); plt.close(fig)
# ---- lossless on other data
N=200000
text=open('calc.py','rb').read()+open('bhk.py','rb').read()
data={'Datchik (0.01 qadam)':np.round(20+np.cumsum(rng.normal(0,.02,N)),2).astype(np.float64).tobytes(),
 'Butun sonlar 0…999':rng.integers(0,1000,N).astype(np.int64).tobytes(),'Gauss float32':rng.standard_normal(N).astype(np.float32).tobytes(),
 'Tasodifiy baytlar':rng.bytes(N*8),'Dastur matni':text,'Faqat nollar':bytes(N*8)}
R['other']={}
for nm,b in data.items():
    out=[len(b)]
    for comp,dec in [(lambda b:zlib.compress(b,9),zlib.decompress),(lambda b:lzma.compress(b,preset=9),lzma.decompress),(bz2.compress,bz2.decompress)]:
        c=comp(b); assert dec(c)==b; out.append(len(c))
    R['other'][nm]=out
# ---- capacity against QR (same side in modules)
qr={'L':2953,'M':2331,'H':1273}
R['cap']={lv:[bhk.capacity(78,lv)[3]-16,qr[lv]] for lv in 'LMH'}
R['rawcap']=[sum(bhk.cells(r) for r in range(7,85))//8,3706]
R['sizes']=[]
for n in [50,200,500,1000,1800]:
    p=rng.bytes(n); c=bhk.encode(p,1,'M'); q=segno.make(p,error='m',micro=False,boost_error=False)
    bside=2*(bhk.outer(c['nr'])+4); qside=17+4*q.version+8
    R['sizes'].append([n,bside,qside])
p=rng.bytes(500); c=bhk.encode(p,1,'M'); cv2.imwrite('fig/cmp_bhk.png',bhk.render(c)); segno.make(p,error='m',boost_error=False).save('fig/cmp_qr.png',scale=8,border=4)
# ---- robustness
def warp(im,M,size=None): return cv2.warpAffine(im,M,size or im.shape[::-1],borderValue=255,flags=cv2.INTER_LINEAR)
def rot(im,v,r): h=im.shape[0]; return warp(im,cv2.getRotationMatrix2D((h/2,h/2),v,1))
def scale(im,v,r): return cv2.resize(im,None,fx=v,fy=v,interpolation=cv2.INTER_AREA if v<1 else cv2.INTER_LINEAR)
def blur(im,v,r): return cv2.GaussianBlur(im,(0,0),v)
def noise(im,v,r): return np.clip(im+r.normal(0,v,im.shape),0,255).astype(np.uint8)
def blot(im,v,r):
    h=im.shape[0]; o=im.copy(); Rd=h/2*0.85; rad=Rd*math.sqrt(v/100); a=r.uniform(0,6.28); rr=r.uniform(.3,.6)*Rd
    cv2.circle(o,(int(h/2+rr*math.cos(a)),int(h/2+rr*math.sin(a))),int(rad),128 if r.random()<0.5 else 255,-1); return o
def tilt(im,v,r):
    h=im.shape[0]; return warp(im,np.float32([[1,0,0],[0,v,h*(1-v)/2]]))
def persp(im,v,r):
    h=im.shape[0]; s=np.float32([[0,0],[h,0],[h,h],[0,h]]); dv=h*v/100
    t=np.float32([[dv,0],[h-dv,0],[h,h],[0,h]]); return cv2.warpPerspective(im,cv2.getPerspectiveTransform(s,t),(h,h),borderValue=255)
def jpg(im,v,r): return cv2.imdecode(cv2.imencode('.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,int(v)])[1],0)
tests=[('Burish, gradus',rot,[15,45,90,137,271]),('Masshtab',scale,[0.4,0.5,0.6,0.8,1.5]),('Xiralik (sigma, piksel)',blur,[1,2,3,4,5]),
 ('Shovqin (sigma)',noise,[20,40,60,80,100]),("Dog' (yuzaning %)",blot,[2,5,10,15,20]),('Qiyalik (siqilish)',tilt,[0.9,0.8,0.7,0.6,0.5]),
 ('Perspektiva, %',persp,[1,2,4,6,10]),('JPEG sifati',jpg,[80,50,30,15,5])]
T=30
def one(job):
    lv,ti,v,t=job; f=tests[ti][1]; r=np.random.default_rng(1000+t); p=r.bytes(400); c=bhk.encode(p,1,lv); h=f(bhk.render(c,px=8),v,r)
    if f not in (rot,tilt,persp): h=rot(h,float(r.uniform(0,360)),r)
    if ti==4 and v==10 and lv=='M' and t==0: cv2.imwrite('fig/blot.png',h)
    try: return 1 if bhk.decode(h,c['nr'],lv)[1]==p else -1
    except Exception: return 0
from multiprocessing import Pool
jobs=[(lv,ti,v,t) for lv in 'MH' for ti,(_,_,vals) in enumerate(tests) for v in vals for t in range(T)]
cv2.setNumThreads(1)
with Pool(2) as pool: out=pool.map(one,jobs,chunksize=4)
res=dict(zip(jobs,out)); R['rob']=[[lv,name,[[v,sum(res[(lv,ti,v,t)]==1 for t in range(T))] for v in vals]] for lv in 'MH' for ti,(name,_,vals) in enumerate(tests)]
total=len(jobs); silent=out.count(-1); R['T']=T; R['total']=total; R['silent']=silent
for x in R['rob']: print(x)
r=np.random.default_rng(1); p=("BZT sinovi. "*30).encode(); c=bhk.encode(p,1,'M'); im=bhk.render(c)
for nm,h in [('rot',rot(im,37,r)),('blur',blur(im,3,r)),('noise',noise(im,60,r)),('tilt',tilt(im,.7,r)),('persp',persp(im,6,r)),('orig',im)]: cv2.imwrite(f'fig/d_{nm}.png',h)
# ---- quantum task -> code -> simulate -> result code
def sim(q):
    lines=[l.strip(' ;') for l in q.split('\n')]; n=int([l for l in lines if l.startswith('qreg')][0].split('[')[1].split(']')[0])
    s=np.zeros(2**n,complex); s[0]=1; I=np.arange(2**n)
    for l in lines:
        op=l.split(' ')[0]
        if op not in ('h','x','cx','cz'): continue
        qs=[int(a.split('[')[1].split(']')[0]) for a in l[len(op):].split(',')]
        if op=='h':
            b=1<<qs[0]; i0=I[(I&b)==0]; a0,a1=s[i0].copy(),s[i0|b].copy(); s[i0]=(a0+a1)/math.sqrt(2); s[i0|b]=(a0-a1)/math.sqrt(2)
        elif op=='x': s=s[I^(1<<qs[0])]
        elif op=='cx': s=s[np.where(I>>qs[0]&1, I^(1<<qs[1]), I)]
        elif op=='cz': s=np.where((I>>qs[0]&1)&(I>>qs[1]&1),-s,s)
    return n,np.abs(s)**2
head='OPENQASM 2.0;\ninclude "qelib1.inc";\n'
circ={'Bell':head+'qreg q[2];\nh q[0];\ncx q[0],q[1];','GHZ-5':head+'qreg q[5];\nh q[0];\n'+'\n'.join(f'cx q[{i}],q[{i+1}];' for i in range(4)),
 'Grover-2':head+'qreg q[2];\nh q[0];\nh q[1];\ncz q[0],q[1];\nh q[0];\nh q[1];\nx q[0];\nx q[1];\ncz q[0],q[1];\nx q[0];\nx q[1];\nh q[0];\nh q[1];'}
R['q']=[]
for nm,q in circ.items():
    c=bhk.encode(q.encode(),3,'M'); im=bhk.render(c); cv2.imwrite(f'fig/task_{nm}.png',im)
    kind,got=bhk.decode(im,c['nr'],'M'); n,pr=sim(got.decode())
    cnt=np.random.default_rng(2).multinomial(10000,pr/pr.sum())
    res=json.dumps({'task':nm,'shots':10000,'counts':{format(i,f'0{n}b'):int(v) for i,v in enumerate(cnt) if v}}).encode()
    c2=bhk.encode(res,4,'M'); im2=bhk.render(c2); cv2.imwrite(f'fig/res_{nm}.png',im2)
    assert bhk.decode(im2,c2['nr'],'M')[1]==res
    R['q'].append([nm,q,len(q),c['nr'],res.decode(),len(res)])
# ---- timing
R['time']=[]
for n in [100,500,1000,2000]:
    p=rng.bytes(n); te=[];td=[]
    for _ in range(7):
        a=time.perf_counter(); c=bhk.encode(p,1,'M'); im=bhk.render(c); b=time.perf_counter(); bhk.decode(im,c['nr'],'M'); e=time.perf_counter(); te.append(b-a); td.append(e-b)
    R['time'].append([n,float(np.median(te))*1000,float(np.median(td))*1000,n/12.5e9*1e6])
json.dump(R,open('results2.json','w'),indent=1)
print('silent',silent,'of',total)
for x in R['rings']: print(x['k'],x['res'],x['sizes'],x['ok'])
print(R['other'],R['cap'],R['rawcap'],R['sizes'],R['time'])

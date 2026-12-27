"""3-nashr kitobini yig'adigan tarixiy fragment (reportlab).

Bu fayl mustaqil modul emas: `book.py` dan `exec` bilan bo'lak oladi va shu katalogdan
turib ishga tushirilishi kerak (`book.py`, `results2.json`, `exp.py` yonida). Unda
`cv2`, `reedsolo`, `segno` va repoda mavjud bo'lmagan `bhk` ishlatiladi, shuning uchun
CI uni yurgizmaydi va u toza checkout da ishlamaydi. Raqamlarning manbai — `bztx/`
modullari; bu fayl faqat PDF tarixi uchun saqlanadi.
"""
# ruff: noqa: F821
import json, math, re, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
src=open('book.py').read().split('SimpleDocTemplate(')[0]
exec(src)
from reportlab.platypus import Image as RI
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.graphics.shapes import Drawing
import bhk, cv2
from reedsolo import RSCodec
R2=json.load(open('results2.json'))
# split the 2nd-edition story into pages so checked chapters can be reused
old=[[]]
for f in s:
    if isinstance(f,PageBreak): old.append([])
    else: old[-1].append(f)
def find(title):
    for i,pg in enumerate(old):
        if pg and isinstance(pg[0],Paragraph) and title in pg[0].getPlainText(): return i
    raise KeyError(title)
def reuse(title,new,n=1):
    i=find(title); out=[]
    for j in range(n):
        out+=(H1(new)+old[i][2:]) if j==0 else old[i+j]
        out.append(PageBreak())
    return out
def img(p,w): 
    a=cv2.imread(p,0); return RI(p,width=w,height=w*a.shape[0]/a.shape[1])
def fig(name,f,w=CW):
    f.tight_layout(); f.savefig('fig/'+name,dpi=170); plt.close(f); return img('fig/'+name,w)
def grid(items,cols,w=None):
    rows=[items[i:i+cols] for i in range(0,len(items),cols)]
    rows[-1]+=['']*(cols-len(rows[-1]))
    return Table(rows,colWidths=[CW/cols]*cols,style=[('ALIGN',(0,0),(-1,-1),'CENTER'),('VALIGN',(0,0),(-1,-1),'TOP'),('BOTTOMPADDING',(0,0),(-1,-1),8)])
cap=ParagraphStyle('c',parent=sm,alignment=1,textColor=GREY)
def figc(flow,text): return [flow,P(text,cap),Spacer(1,8)]
def code(text): return Preformatted(text,ParagraphStyle('code',fontName='M',fontSize=7.4,leading=9.2,textColor=INK,backColor=PALE,borderPadding=6,leftIndent=6,spaceAfter=10))
n3=lambda v:f'{v:,}'.replace(',',' ')
st=[Spacer(1,1),PageBreak(),P('Mundarija',h1),HRFlowable(width='100%',color=GOLD,thickness=2,spaceAfter=10)]
toc=TableOfContents(); toc.levelStyles=[ParagraphStyle('t',parent=body,fontSize=9.6,leading=13.4,spaceAfter=0)]
st+=[toc,PageBreak()]
# summary
rob=R2['total']
st+=H1('Uchinchi nashr: asosiy natijalar')
st+=[T([['Maqsad','Erishilgan natija','Chegarasi'],
['Aniqlik yoʻqotmasdan siqish','BZT-L: 1 000 000 son (10 oraliq) bitma-bit qayta tiklandi','Axborot chegarasidan pastga siqib boʻlmaydi'],
['Xatosiz oʻqish',f'{n3(rob)} buzilgan rasmda birorta ham notoʻgʻri javob yoʻq','Kuchli buzilishda «oʻqib boʻlmadi» deydi'],
['Dumaloq kod','BHK ishlaydi: kodlanadi, buriladi, buziladi, oʻqiladi','Bir xil maydonda QR koʻproq sigʻdiradi'],
['Bitta sahifada maʼlumot',f"Bitta kodda {n3(R2['cap']['M'][0])} baytgacha (M daraja)",'Uzun maʼlumot bir nechta kodga boʻlinadi'],
['Kvant / superkompyuter','Vazifa → kod → simulyator → javob kodi zanjiri ishlaydi','Haqiqiy qurilmada sinalmagan; tarmoqdan sekin']],[.24,.43,.33]),Spacer(1,10),
note('«Hech qachon xato boʻlmaydi» degan kafolat fizik jihatdan mavjud emas. Bu kitobdagi kafolat boshqacha: kod <b>yo aniq maʼlumotni qaytaradi, yo oʻqiy olmaganini bildiradi</b>. Notoʻgʻri maʼlumot oʻtib ketish ehtimoli 64 bitli nazorat yigʻindisi bilan taxminan 2⁻⁶⁴ gacha kamaytirilgan.'),
P('Barcha sinovlar bulutdagi Linux serverida, dasturda yaratilgan maʼlumot va rasmlarda oʻtkazildi. Kamera bilan qogʻozdan oʻqish sinalmagan.'),PageBreak()]
st+=reuse('1. Model','Model: yadro va halqalar')
st+=reuse('2. Birinchi halqa','Birinchi halqa 0.999 gacha boʻlsinmi?')
st+=reuse('3. Birinchi nashrga','Birinchi nashrga tuzatishlar')
# ---- proofs
st+=H1('Isbot 1–2: yagonalik va xato chegarasi')
f,ax=plt.subplots(figsize=(7,1.9))
for k in range(1,11): ax.axvspan(10.0**-(k+1),10.0**-k,color='#d9a441' if k%2 else '#3d7be0',alpha=.75); ax.text(10**-(k+.5),.5,str(k),ha='center',fontweight='bold')
ax.set_xscale('log'); ax.set_xlim(1e-11,.1); ax.set_yticks([]); ax.set_xlabel('d = 1 − x (10 ta oraliq)')
st+=[P('<b>Teorema 1.</b> 0 &lt; d &lt; 0.1 boʻlgan har bir son aynan bitta halqaga tegishli.'),P('<b>Isbot.</b> k = ⌈−log₁₀ d⌉ − 1. Oraliqlar [10⁻⁽ᵏ⁺¹⁾, 10⁻ᵏ) oʻzaro kesishmaydi va birlashmasi (0, 0.1) ni toʻliq qoplaydi. Demak k mavjud va yagona. ∎'),*figc(fig('p1.png',f),'1-rasm. Halqa oraliqlari ustma-ust tushmaydi'),
P('<b>Teorema 2.</b> d float32 da normal son sifatida saqlansa (d ≥ 2⁻¹²⁶), eng yaqinga yaxlitlashda nisbiy xato 2⁻²⁴ ≈ 5.96·10⁻⁸ dan oshmaydi.'),P('<b>Isbot.</b> 2ᵉ ≤ d &lt; 2ᵉ⁺¹ boʻlsin. 23 bitli mantissada qoʻshni sonlar orasi 2ᵉ⁻²³. Eng yaqinini tanlash xatosi yarim qadam: 2ᵉ⁻²⁴. d ≥ 2ᵉ boʻlgani uchun |Δd|/d ≤ 2⁻²⁴. ∎'),P('Oʻlchov bilan moslik: 10 ta oraliqning hammasida BZT-32 ning eng katta nisbiy xatosi 5.8·10⁻⁸ dan kichik.'),PageBreak()]
x=np.sort(np.concatenate([10**np.random.default_rng(1).uniform(-7,math.log10(.5),300),1-10**np.random.default_rng(2).uniform(-7,math.log10(.5),300)]))
d=np.where(x>.5,1-x,x).astype(np.float32); b=d.view(np.uint32).astype(np.int64); key=np.where(x>.5,2*0x3f000000-b,b)
f,ax=plt.subplots(figsize=(7,2.6)); ax.plot(x,key,color='#3d7be0'); ax.set_xlabel('x'); ax.set_ylabel('butun kalit')
st+=H1('Isbot 3–4: tartib va aniq ayirish')
st+=[P('<b>Teorema 3.</b> key = bits(d) (s = 0) yoki 2·bits(0.5) − bits(d) (s = 1) kaliti son tartibini saqlaydi.'),P('<b>Isbot.</b> Musbat float32 sonlarda bit koʻrinishi qiymat bilan birga oʻsadi. s = 0 da x = d, demak kalit oʻsadi. s = 1 da x = 1 − d: d kamaysa x oʻsadi va −bits(d) ham oʻsadi. x = 0.5 da ikki tarmoq bir xil qiymatda tutashadi. ∎'),*figc(fig('p3.png',f),'2-rasm. Kalit x boʻyicha kamaymaydi'),
P('<b>Teorema 4 (aniq ayirish).</b> x float64 soni va 0.5 ≤ x &lt; 1 boʻlsa, d = 1 − x hech qanday yaxlitlashsiz hisoblanadi.'),P('<b>Isbot.</b> Bu oraliqda har bir float64 soni x = M·2⁻⁵³ koʻrinishida, M butun va 2⁵² ≤ M &lt; 2⁵³. Unda d = (2⁵³ − M)·2⁻⁵³. m = 2⁵³ − M ≤ 2⁵² butun son, u float64 mantissasiga toʻliq sigʻadi. ∎'),P('Bu natija floating-point nazariyasida Sterbenz lemmasi nomi bilan maʼlum. Aynan shu teorema BZT-L ni <b>yoʻqotishsiz</b> qiladi: x → m → x aylanishi bitta bitni ham oʻzgartirmaydi.'),PageBreak()]
ks=np.arange(1,11)
f,ax=plt.subplots(figsize=(7,2.7)); ax.bar(ks,[math.ceil(53-k*math.log2(10)) for k in ks],color='#d9a441',label='BZT-L, bit/son'); ax.axhline(64,color='#3d7be0',ls='--',label='float64: 64 bit'); ax.set_xticks(ks); ax.set_xlabel('oraliq k'); ax.legend()
st+=H1('Isbot 5–6: bit soni va siqish chegarasi')
st+=[P('<b>Teorema 5.</b> k-oraliqda (d &lt; 10⁻ᵏ) m soni ⌈53 − k·log₂10⌉ bitdan oshmaydi.'),P('<b>Isbot.</b> m = d·2⁵³ &lt; 2⁵³·10⁻ᵏ = 2^(53 − k·log₂10). Butun m ni yozishga shu darajaning yuqoriga yaxlitlangani yetadi. ∎'),*figc(fig('p5.png',f),'3-rasm. Har keyingi halqada taxminan 3.32 bit tejaladi'),
P('<b>Teorema 6 (chegara).</b> N ta har xil qiymatdan istalganini yoʻqotishsiz yozadigan hech bir kod hamma hollarda ⌈log₂N⌉ bitdan kam ishlata olmaydi.'),P('<b>Isbot.</b> b bit bilan 2ᵇ tadan ortiq har xil kod yozib boʻlmaydi. 2ᵇ &lt; N boʻlsa, ikki xil qiymat bitta kodga tushadi va qayta tiklab boʻlmaydi. ∎'),P('Teng ehtimolli qiymatlarda oʻrtacha uzunlik ham log₂N dan sezilarli kam boʻla olmaydi (Shannon). Shuning uchun tasodifiy maʼlumotni «istalgancha siqish» mumkin emas. Buni istalgan yangi alifbo, shakl yoki kvant kompyuter oʻzgartirmaydi (klassik maʼlumot uchun).'),PageBreak()]
rs=RSCodec(64); errs=list(range(0,49,4)); okr=[]
rg=np.random.default_rng(3)
for e in errs:
    good=0
    for t in range(60):
        m=rg.bytes(150); c=bytearray(rs.encode(m))
        for i in rg.choice(len(c),e,replace=False): c[i]^=int(rg.integers(1,256))
        try: good+=bytes(rs.decode(bytes(c))[0])==m
        except Exception: pass
    okr.append(100*good/60)
f,ax=plt.subplots(figsize=(7,2.5)); ax.plot(errs,okr,'o-',color='#3d7be0'); ax.axvline(32,color='#d9a441',ls='--'); ax.set_xlabel('buzilgan baytlar soni (blok 214 bayt, 64 nazorat bayti)'); ax.set_ylabel('tiklandi, %')
sq=Drawing(10,10)
class Area(Flowable):
    width=CW; height=150
    def wrap(s,a,b): return CW,150
    def draw(s):
        c=s.canv; c.setFillColor(PALE); c.setStrokeColor(NAVY); c.rect(CW/2-70,5,140,140,fill=1); c.setFillColor(GOLD); c.circle(CW/2,75,70,fill=1); c.setFillColor(NAVY); c.setFont('SB',12); c.drawCentredString(CW/2,71,'π/4 = 78.5 %')
st+=H1('Isbot 7–8: xatoni tuzatish va shakl')
st+=[P('<b>Teorema 7 (Reed–Solomon).</b> r ta nazorat baytli blok joyi nomaʼlum e ta buzilgan baytni, 2e ≤ r boʻlsa, toʻliq tiklaydi.'),P('<b>Isbot gʻoyasi.</b> Kod soʻzlari daraja sharti bilan cheklangan koʻphad qiymatlari boʻlib, istalgan ikkitasi kamida r + 1 baytda farq qiladi. e ≤ r/2 ta xato boʻlsa, qabul qilingan soʻz faqat bitta toʻgʻri soʻzga yaqin. ∎ (Reed va Solomon, 1960.)'),*figc(fig('p7.png',f),'4-rasm. Oʻlchov: 32 ta xatogacha 100 % tiklanish, undan keyin — rad etish'),
P('<b>Teorema 8.</b> Kvadrat ichiga chizilgan doira uning maydonining π/4 qismini egallaydi. Bir xil oʻlchamli katakchada dumaloq kod kvadrat koddan koʻp sigʻdira olmaydi.'),Area(),PageBreak()]
# ---- ten intervals
for x_ in R2['rings']:
    k=x_['k']; sz=x_['sizes']; lo=10.0**-(k+1); hi=10.0**-k
    st+=H1(f'{k}-oraliq: {k} ta «9» halqasi')
    st+=[Table([[Rings(k,size=165,label=f'k = {k}'),T([['Koʻrsatkich','Qiymat'],['x oraligʻi','0.'+'9'*k+' … 0.'+'9'*(k+1)],['d = 1 − x',f'{lo:.0e} … {hi:.0e}'],['float64 sonlari soni',f'{9*lo*2**53:.3g}'],['Zarur bit (chegara)',f'{math.log2(9*lo*2**53):.1f}'],['BZT-L bit/son',str(math.ceil(53-k*math.log2(10)))],['float64 bit/son','64']],[.33,.26])]],colWidths=[.38*CW,.62*CW],style=[('VALIGN',(0,0),(-1,-1),'MIDDLE'),('LEFTPADDING',(0,0),(-1,-1),0)]),Spacer(1,12),
      *figc(img(f'fig/ring{k}.png',CW),'Pastroq nuqta — kichikroq xato'),
      T([['Format (32 bit)','Median nisbiy xato','Eng katta nisbiy xato']]+[[n,g(v[0]),g(v[1])] for n,v in x_['res'].items()],[.34,.33,.33]),PageBreak()]
    st+=H1(f'{k}-oraliq: hisob jadvali')
    st+=[P('10 ta misol: d = y·10⁻⁽ᵏ⁺¹⁾. «float32» ustuni x saqlangandan keyin qayta olingan d, «BZT-32» ustuni d ning oʻzi saqlangan holat. m — BZT-L butun kodi.'),
      T([['y','d (aniq)','float32','BZT-32','m = d·2⁵³','bit']]+[[f'{a[0]:g}',f'{a[1]:.3e}',f'{a[2]:.3e}',f'{a[3]:.7e}',n3(a[4]),a[5]] for a in x_['ex']],[.07,.17,.16,.23,.29,.08]),
      P('Yoʻqotishsiz siqish: 100 000 float64 son',h2),
      T([['Usul','Hajm, bayt','Siqish','Bit/son']]+[[n,n3(sz[key_]),f"{sz['raw']/sz[key_]:.2f}×",f"{sz[key_]*8/x_['N']:.1f}"] for n,key_ in [('Xom float64','raw'),('zlib','zlib'),('lzma','lzma'),('bayt saralash + lzma','shuffle'),('BZT-L','bztl'),('Nazariy chegara','limit')]],[.4,.26,.17,.17]),Spacer(1,6),
      note(f"Qayta tiklash bitma-bit tekshirildi: <b>{'toʻliq mos' if x_['ok'] else 'MOS EMAS'}</b>. BZT-L chegaradan {100*(sz['bztl']/sz['limit']-1):.1f} % yuqorida; bayt saralash + lzma dan farqi {100*(sz['bztl']/sz['shuffle']-1):+.1f} %."),PageBreak()]
# ---- lossless
rr=R2['rings']
st+=H1('Yoʻqotishsiz siqish: 10 oraliq birga')
f,ax=plt.subplots(figsize=(7,3.4))
for key_,n,c in [('zlib','zlib','#8890a8'),('lzma','lzma','#3d7be0'),('shuffle','saralash+lzma','#2a9d6f'),('bztl','BZT-L','#d9a441')]:
    ax.plot(ks,[a['sizes']['raw']/a['sizes'][key_] for a in rr],'o-',label=n,color=c)
ax.plot(ks,[a['sizes']['raw']/a['sizes']['limit'] for a in rr],'k--',label='chegara'); ax.set_xticks(ks); ax.set_xlabel('oraliq k'); ax.set_ylabel('siqish, marta'); ax.legend(fontsize=8)
st+=[*figc(fig('ll.png',f),'Hech bir usul qora chiziqdan yuqoriga chiqmaydi'),P('BZT-L chegaraga 2 % ichida yaqinlashadi va juda sodda. Lekin u umumiy siqgichlardan har doim ustun emas: «bayt saralash + lzma» koʻp oraliqda bir oz kichikroq natija beradi. BZT-L ning ustunligi — soddaligi va har bir sonni alohida oʻqish mumkinligi.'),P('Muhim: bu yutuq sonlar 1 ga yaqin boʻlganda paydo boʻladi. k = 1 da 1.3×, k = 10 da 3.2×.'),PageBreak()]
st+=H1('Yoʻqotishsiz siqish: boshqa maʼlumotlar')
st+=[T([['Maʼlumot','Asl, bayt','zlib','lzma','bz2','Eng yaxshisi']]+[[n,n3(v[0]),n3(v[1]),n3(v[2]),n3(v[3]),f'{v[0]/min(v[1:]):.1f}×'] for n,v in R2['other'].items()],[.25,.16,.15,.15,.15,.14]),Spacer(1,10),P('Har bir natija ochilib, asl maʼlumot bilan solishtirildi. Siqish darajasi maʼlumotdagi takrorlanishga bogʻliq: nollar minglab marta, tasodifiy baytlar esa umuman siqilmaydi.'),note('Demak «hamma narsani bitta belgiga siqish» mumkin emas. BHK har bir maʼlumot uchun toʻrt usuldan (siqmaslik, zlib, lzma, bz2) eng kichigini tanlaydi va usul raqamini sarlavhaga yozadi.'),PageBreak()]
st+=reuse('8. Hajmni','Yoʻqotishli siqish: nima evaziga')
# ---- code spec
demo=bhk.encode(b'Salom Bekzodjon!',1,'M'); cv2.imwrite('fig/salom.png',bhk.render(demo))
st+=H1('BHK: BZT halqa kodi')
st+=[P('Kompyuterlar uchun dumaloq kod. Odam koʻzi uni oʻqimaydi — dastur oʻqiydi.'),*figc(img('fig/salom.png',CW*.62),'«Salom Bekzodjon!» xabarining haqiqiy kodi'),
T([['Radius (modul)','Vazifasi'],['0–4','Markaziy nishon (tanib olish belgisi)'],['4–7','Boʻsh hoshiya'],['7 … 7+n−1','n ta maʼlumot halqasi'],['7+n','Burilishni topish halqasi (psevdotasodifiy naqsh)'],['7+n+1','Boʻsh hoshiya'],['7+n+2','Tashqi qora halqa: markaz, masshtab, qiyalik']],[.28,.72]),PageBreak()]
st+=H1('BHK alifbosi')
class Letters(Flowable):
    width=CW; height=210
    def wrap(s,a,b): return CW,210
    def draw(s):
        c=s.canv
        for v in range(16):
            cx=CW/8+(v%4)*CW/4; cy=185-(v//4)*52
            for i in range(4):
                c.setFillColor(NAVY if v>>(3-i)&1 else white); c.setStrokeColor(GOLD); c.wedge(cx-20,cy-20,cx+20,cy+20,90-90*(i+1),90,fill=1,stroke=1)
            c.setFillColor(INK); c.setFont('SB',10); c.drawString(cx+26,cy-4,format(v,'X'))
st+=[P('Alifboda 16 ta «harf» bor (0–F). Har biri 4 katak: qora = 1, oq = 0. Ikki harf = 1 bayt. Rasmda harflar tushunarli boʻlishi uchun doira boʻlaklari bilan koʻrsatilgan; kodda bu 4 katak halqa boʻylab ketma-ket yoziladi va niqob hamda aralashtirishdan oʻtadi.'),Letters(),
P('Xabar turlari («soʻzlar»)',h2),T([['Tur','Maʼnosi'],['1','Matn (UTF-8)'],['2','Sonlar toʻplami (BZT-L)'],['3','Vazifa (masalan, OpenQASM sxemasi)'],['4','Natija (JSON)']],[.15,.85]),P('Sarlavha, 16 bayt',h2),T([['Bayt','Mazmuni'],['0–1','«BZ» belgisi'],['2','Xabar turi'],['3','Siqish usuli'],['4–7','Siqilgan uzunlik'],['8–15','Asl maʼlumot SHA-256 ining birinchi 8 bayti']],[.15,.85]),PageBreak()]
msg=b'Salom Bekzodjon!'; blob=bhk.pack(msg,1); B_,L_,ns,cap_=bhk.capacity(demo['nr'],'M')
par=RSCodec(ns).encode(blob+bytes(L_-ns-len(blob)) if B_==1 else blob[:L_-ns])[-ns:]
st+=H1('Kodlash: qadamma-qadam misol')
st+=[P(f'1. Xabar: «Salom Bekzodjon!» — {len(msg)} bayt.'),code(msg.hex(' ')),P(f'2. Sarlavha qoʻshiladi (jami {len(blob)} bayt):'),code('\n'.join(blob[i:i+16].hex(' ') for i in range(0,len(blob),16))),
P(f"3. {demo['nr']} ta halqa tanlanadi: {B_} blok × {L_} bayt, shundan {ns} tasi nazorat bayti."),code('\n'.join(bytes(par)[i:i+16].hex(' ') for i in range(0,ns,16))),
P('4. Bloklar baytma-bayt aralashtiriladi: bitta dogʻ hamma blokka ozgina tegadi.'),P('5. Niqob (XOR) qora va oq kataklarni muvozanatlaydi.'),P('6. Bitlar halqalarga yoziladi.'),
P('Oʻqish',h2),P('Tashqi halqa → ellips moslash → burilish halqasi bilan burchakni topish → har katakdan 5 nuqta → niqobni olish → Reed–Solomon → ochish → SHA-256 tekshiruvi. Halqalar soni va himoya darajasi oʻqiydigan dasturga oldindan beriladi.'),PageBreak()]
c_=R2['cap']
st+=H1('Sigʻim: BHK va QR (bir xil maydon)')
st+=[P('Ikkala kod ham 185×185 modulli kvadratga (hoshiya bilan) sigʻdirildi. QR raqamlari — 40-versiya standart sigʻimi.'),
T([['Daraja','BHK, foydali bayt','QR, foydali bayt','BHK / QR'],['L (≈7 % tuzatish)',c_['L'][0],c_['L'][1],f"{c_['L'][0]/c_['L'][1]:.2f}"],['M (≈15 %)',c_['M'][0],c_['M'][1],f"{c_['M'][0]/c_['M'][1]:.2f}"],['H (BHK ≈25 %, QR ≈30 %)',c_['H'][0],c_['H'][1],'himoya har xil']],[.34,.23,.23,.2]),Spacer(1,8),
*figc(grid([img('fig/cmp_bhk.png',200),img('fig/cmp_qr.png',180)],2),'Bir xil 500 bayt: chapda BHK, oʻngda QR'),
T([['Maʼlumot, bayt','BHK tomoni, modul','QR tomoni, modul']]+R2['sizes'],[.34,.33,.33]),Spacer(1,8),
note('<b>Xulosa: dumaloq shakl sigʻimni oshirmaydi.</b> L va M darajada QR koʻproq sigʻdiradi. BHK ning afzalligi — halqa tuzilishi, burilishga bardoshlilik va sizning nazariyangizning koʻrinishi.'),PageBreak()]
st+=H1('Bitta sahifada qancha maʼlumot?')
M_=c_['M'][0]
st+=[P(f'Eng katta profil (78 halqa, M daraja) bitta kodda {n3(M_)} bayt saqlaydi.'),T([['Maʼlumot turi','Bitta kodda taxminan']]+[['float64 sonlar, siqilmagan',n3(M_//8)]]+[[f'BZT-L, {k}-oraliq sonlari',n3(int(M_*8//math.ceil(53-k*math.log2(10))))] for k in [1,3,5,7,10]]+[['Oddiy matn, belgi (siqilmagan lotin)',n3(M_)]],[.6,.4]),
P('Uzun maʼlumot',h2),P(f'1 MB siqilmaydigan maʼlumot uchun {math.ceil(1e6/M_)} ta kod kerak. Bitta rasmga cheksiz maʼlumot sigʻmaydi: har bir katak printer va kamera ajrata oladigan darajada katta boʻlishi shart.'),
P('Rang qoʻshilsa-chi? (Taklif)',h2),P('4 rang har katakda 2 bit beradi, yaʼni nazariy sigʻim 2 barobar. Lekin rang yorugʻlik va printerga sezgir boʻladi; bu variant yasalmagan va sinalmagan. QR ham rangli qilinishi mumkin, shuning uchun bu dumaloq shaklning ustunligi emas.'),PageBreak()]
titles=[a[1] for a in R2['rob'][:8]]
for lv,a_ in [('M',R2['rob'][:8]),('H',R2['rob'][8:])]:
    st+=H1(f'Chidamlilik sinovi: {lv} daraja')
    rows=[['Buzilish turi','1-qiymat','2','3','4','5']]+[[a[1]]+[f"{v:g}: {round(100*o/R2['T'])}%" for v,o in a[2]] for a in a_]
    st+=[P(f"Har katakda: buzilish qiymati va toʻgʻri oʻqilgan foiz ({R2['T']} ta urinish, 400 bayt tasodifiy xabar). Burish, qiyalik va perspektivadan tashqari sinovlarda rasm qoʻshimcha tasodifiy burchakka buralgan."),T(rows,[.25,.15,.15,.15,.15,.15]),Spacer(1,8)]
    if lv=='M':
        f,axs=plt.subplots(2,4,figsize=(7,4))
        for ax,a in zip(axs.ravel(),a_):
            ax.plot(range(5),[100*o/R2['T'] for v,o in a[2]],'o-',color='#3d7be0'); ax.set_xticks(range(5),[f'{v:g}' for v,o in a[2]],fontsize=6); ax.set_ylim(-5,105); ax.set_title(a[1],fontsize=7); ax.tick_params(labelsize=6)
        st+=[*figc(fig('rob.png',f),'Foiz qiymatlari grafik koʻrinishida')]
    else:
        st+=[note(f"Jami {n3(R2['total'])} urinish. Notoʻgʻri maʼlumot qaytgan holatlar: <b>{R2['silent']}</b>."),P('<b>Zaif joylar:</b> perspektiva (2 % dan boshlab oʻqilmaydi) va kuchli xiralik. Telefon kamerasi uchun perspektivani toʻgʻrilaydigan qoʻshimcha belgilar kerak — keyingi vazifa.')]
    st.append(PageBreak())
st+=H1('Buzilgan kodlar (rasmiy misollar)')
st+=[P('Quyidagi rasmlar oʻqish dasturiga beriladigan buzilish turlarini koʻrsatadi.'),grid([[img('fig/d_'+n+'.png',145),P(t,cap)] for n,t in [('orig','Asl'),('rot','37° burilgan'),('noise','Shovqin'),('blur','Xiralik'),('tilt','Qiyalik 0.7'),('persp','Perspektiva 6 % (oʻqilmaydi)')]],3)]
def okd(n):
    nr=bhk.encode(("BZT sinovi. "*30).encode(),1,'M')['nr']
    try: return 'oʻqildi' if bhk.decode(cv2.imread(f'fig/d_{n}.png',0),nr,'M')[1]==("BZT sinovi. "*30).encode() else 'XATO'
    except Exception: return 'oʻqilmadi (rad etildi)'
st+=[T([['Rasm','Natija']]+[[t,okd(n)] for n,t in [('orig','Asl'),('rot','Burilgan'),('noise','Shovqin'),('blur','Xiralik'),('tilt','Qiyalik'),('persp','Perspektiva')]],[.5,.5]),PageBreak()]
# ---- quantum
st+=H1('Kvant va superkompyuter: kod qayerda turadi')
class Flow(Flowable):
    width=CW; height=70
    def wrap(s,a,b): return CW,70
    def draw(s):
        c=s.canv; names=['Vazifa','BHK kodi','Klassik boshqaruvchi','Kvant yoki simulyator','Javob kodi']; w=CW/5
        for i,n in enumerate(names):
            c.setFillColor(NAVY); c.roundRect(i*w+3,15,w-14,40,6,fill=1,stroke=0); c.setFillColor(white); c.setFont('SB',6.8); c.drawCentredString(i*w+w/2-4,32,n)
            if i<4: c.setFillColor(GOLD); c.setFont('SB',12); c.drawString((i+1)*w-9,31,'›')
st+=[Flow(),P('Kvant protsessori rasm oʻqimaydi: u boshqaruv impulslarini oladi. Kodni oddiy (klassik) kompyuter oʻqib, sxemaga aylantiradi. Superkompyuterlar ham maʼlumotni tarmoq va disk orqali oladi.'),
P('Tezlik (Oʻlchov)',h2),T([['Xabar, bayt','Kod yasash, ms','Kodni oʻqish, ms','100 Gbit/s tarmoqda, mks']]+[[a,f'{b_:.0f}',f'{c2:.0f}',f'{d2:.3f}'] for a,b_,c2,d2 in R2['time']],[.22,.24,.24,.3]),Spacer(1,8),
note('<b>Ikki kompyuter orasida rasm-kod tarmoqdan minglab marta sekin</b> (Python dasturi). U kabel yoʻq joyda foydali: qogʻozda, ekrandan kameraga, arxivda, hujjat ichida.'),
P('AI oʻqiy oladimi?',h2),P('AI kodni rasmga qarab «koʻz bilan» ishonchli oʻqiy olmaydi. AI oʻqish dasturini ishga tushirsa, aniq baytlarni oladi va ularni odam tilida tushuntiradi.'),
P('Shifrlash',h2),P('BHK shifr emas: dasturi bor har kim oʻqiydi. Maxfiy maʼlumot avval standart shifrdan (masalan, AES-GCM) oʻtkazilishi kerak. Kodning shakli shifrlash hisobini tezlashtirmaydi.'),PageBreak()]
for nm,q,ql,nr,res,rl in R2['q']:
    st+=H1(f'Zanjir misoli: {nm}')
    cnt=json.loads(res)['counts']
    f,ax=plt.subplots(figsize=(7,1.9)); ax.bar(list(cnt),list(cnt.values()),color='#3d7be0'); ax.set_ylabel('marta')
    st+=[grid([[img(f'fig/task_{nm}.png',170),P(f'Vazifa kodi ({ql} bayt)',cap)],[img(f'fig/res_{nm}.png',170),P(f'Javob kodi ({rl} bayt)',cap)]],2),P('Koddan oʻqilgan vazifa',h2),code(q),P('Simulyator javobi (10 000 oʻlchov)',h2),fig(f'q_{nm}.png',f),code('\n'.join(res[i:i+88] for i in range(0,len(res),88))),PageBreak()]
# ---- checked chapters from 2nd edition
st+=reuse('4. Yaxshilangan','Yaxshilangan format: BZT-32')
st+=reuse('5. Formatlar','Formatlar bilan solishtirish')
st+=reuse('6. Xato va tezlik','Xato va tezlik')
i=find('7. Fanlarda')
st+=H1('Fanlarda hisoblar')+old[i][2:]+[PageBreak()]+old[i+1]+[PageBreak()]
st+=reuse('9. Oʻxshash','Oʻxshash nazariyalar: kim va qachon')
st+=H1('Keyingi qadamlar')
st+=[T([['Vazifa','Nima kerak','Muvaffaqiyat mezoni'],['BHK ni telefon kamerasidan oʻqish','Perspektiva belgilari, 100 ta bosma surat','≥ 99 % oʻqish, 0 notoʻgʻri javob'],['Rangli BHK','Rang namunalari halqasi','Qora-oqdan ≥ 1.5× sigʻim'],['BZT-L ni haqiqiy maʼlumotda','Datchik yoki AI ehtimolliklari','Umumiy siqgichlar bilan solishtirish'],['C++ oʻqish dasturi','Qayta yozish','Python dan ≥ 10× tez'],['Mustaqil tekshiruv','Universitet matematigi yoki dasturchisi','Natijalarni kod bilan takrorlash']],[.34,.33,.33]),Spacer(1,10),P('Maqola yuborishdan oldin asosiy savol: BZT-L va BZT-32 mavjud usullardan qaysi amaliy vazifada yaxshiroq? Bu savolga haqiqiy maʼlumot javob beradi.'),PageBreak()]
def listing(title,text):
    lines=[]
    for l in text.split('\n'):
        while len(l)>100: lines.append(l[:100]); l='    '+l[100:]
        lines.append(l)
    out=H1(title)
    for j in range(0,len(lines),68):
        out+=[code('\n'.join(lines[j:j+68])),PageBreak()]
    return out
st+=listing('Ilova A: BHK va BZT-L kodi',open('bhk.py').read())
e_=open('exp.py').read()
st+=listing('Ilova B: kvant simulyatori va chidamlilik sinovi',e_[e_.index('# ---- robustness'):e_.index('# ---- timing')])
st+=listing('Ilova C: C++ tezlik sinovi',open('bench.cpp').read())
st+=H1('Adabiyotlar')+[P(t) for t in ['Reed I., Solomon G. Polynomial codes over certain finite fields, 1960.','Shannon C. A Mathematical Theory of Communication, 1948.','Sterbenz P. Floating-Point Computation, 1974.','IEEE 754-2019, Floating-Point Arithmetic.','Goldberg D. What Every Computer Scientist Should Know About Floating-Point Arithmetic, 1991.','ISO/IEC 18004 — QR Code.','Gustafson J., Yonemoto I. Posit Arithmetic, 2017.','Morris R. Tapered floating point, 1971.','Clenshaw C., Olver F. Level-index arithmetic, 1984.','Hunhold L. Takum arithmetic, 2024.']]
class Doc(SimpleDocTemplate):
    def afterFlowable(s,f):
        if isinstance(f,Paragraph) and f.style.name=='h1' and f.getPlainText()!='Mundarija': s.notify('TOCEntry',(0,f.getPlainText(),s.page))
Doc('Bekzodjon_Theory_3_nashr.pdf',pagesize=A4,leftMargin=45,rightMargin=45,topMargin=50,bottomMargin=42,title='Bekzodjon Theory 3-nashr',author='Xudoyberdiyev Bekzodjon').multiBuild(st,onFirstPage=cover,onLaterPages=page)

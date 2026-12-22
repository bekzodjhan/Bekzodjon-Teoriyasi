import json, math, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from PIL import Image as PI, ImageDraw, ImageFilter
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor, white
from reportlab.platypus import *
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import subprocess
R=json.load(open('results.json')); B={}
for l in open('bench.txt'): B.update(json.loads(l))
S=R['sci']
for n,f in [('S','DejaVuSans'),('SB','DejaVuSans-Bold'),('M','DejaVuSansMono')]:
    p=subprocess.check_output(['fc-match','-f','%{file}',f.replace('-Bold',':bold').replace('SansMono',' Sans Mono').replace('DejaVuSans','DejaVu Sans')]).decode()
    pdfmetrics.registerFont(TTFont(n,p))
pdfmetrics.registerFontFamily('S',normal='S',bold='SB',italic='S',boldItalic='SB')
NAVY=HexColor('#07102a'); GOLD=HexColor('#d9a441'); BLUE=HexColor('#3d7be0'); INK=HexColor('#141a2e'); PALE=HexColor('#eef2fb'); GREY=HexColor('#6b7390')
W,H=A4; CW=W-90
body=ParagraphStyle('b',fontName='S',fontSize=10.3,leading=15,textColor=INK,spaceAfter=6)
h1=ParagraphStyle('h1',parent=body,fontName='SB',fontSize=18,leading=23,textColor=NAVY,spaceAfter=4)
h2=ParagraphStyle('h2',parent=body,fontName='SB',fontSize=12,leading=16,textColor=BLUE,spaceBefore=8,spaceAfter=4)
sm=ParagraphStyle('s',parent=body,fontSize=8.6,leading=11.5,spaceAfter=0)
smw=ParagraphStyle('sw',parent=sm,fontName='SB',textColor=white)
P=lambda t,s=body:Paragraph(t,s)
def T(rows,w=None,hi=None):
    data=[[P(str(c),smw if i==0 else sm) for c in r] for i,r in enumerate(rows)]
    t=Table(data,colWidths=[x*CW for x in w] if w else None,repeatRows=1)
    st=[('BACKGROUND',(0,0),(-1,0),NAVY),('ROWBACKGROUNDS',(0,1),(-1,-1),[white,PALE]),('LINEBELOW',(0,0),(-1,0),1.5,GOLD),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('TOPPADDING',(0,0),(-1,-1),2),('BOTTOMPADDING',(0,0),(-1,-1),3)]
    if hi: st.append(('BACKGROUND',(0,hi),(-1,hi),HexColor('#fdf0cf')))
    t.setStyle(TableStyle(st)); return t
def H1(t): return [P(t,h1),HRFlowable(width='100%',color=GOLD,thickness=2,spaceAfter=10)]
def note(t):
    x=Table([[P(t,body)]],colWidths=[CW]); x.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),HexColor('#fdf6e3')),('LINEBEFORE',(0,0),(0,-1),3,GOLD),('LEFTPADDING',(0,0),(-1,-1),10),('TOPPADDING',(0,0),(-1,-1),7)])); return x
class Rings(Flowable):
    def __init__(s,k,size=150,label='',n=10,labels=True):
        super().__init__(); s.k=k; s.width=s.height=size; s.label=label; s.n=n; s.labels=labels
    def draw(s):
        c=s.canv; z=s.width; m=z/2
        c.setFillColor(NAVY); c.roundRect(0,0,z,z,10,fill=1,stroke=0)
        rmax=m*0.86; step=(rmax-z*0.07)/s.n
        c.setStrokeColor(HexColor('#4a4632')); c.setLineWidth(.5)
        for i in range(12):
            a=i*math.pi/6; c.line(m,m,m+rmax*1.06*math.cos(a),m+rmax*1.06*math.sin(a))
        for i in range(s.n):
            r=z*0.07+step*(i+1); on=(i+1==s.k)
            c.setStrokeColor(white if on else (GOLD if i%2==0 else BLUE)); c.setLineWidth(2.6 if on else 1); c.circle(m,m,r,stroke=1,fill=0)
        c.setFillColor(GOLD); c.circle(m,m,z*0.065,fill=1,stroke=0); c.setFillColor(NAVY); c.setFont('SB',z*0.07); c.drawCentredString(m,m-z*0.025,'n')
        if s.k is not None:
            r=z*0.07+step*s.k; a=-math.pi/4
            c.setFillColor(HexColor('#5fe0ff')); c.circle(m+r*math.cos(a),m+r*math.sin(a),z*0.028,fill=1,stroke=0)
        if s.labels and z>250:
            c.setFont('S',7.5)
            for i in range(s.n):
                r=z*0.07+step*(i+1); c.setFillColor(NAVY); c.rect(m-27,m+r-4,54,9,fill=1,stroke=0); c.setFillColor(white); c.drawCentredString(m,m+r-2,f'k={i+1}: 0.'+'9'*(i+1))
        if s.label: c.setFillColor(white); c.setFont('SB',8); c.drawString(8,8,s.label)
# cover art from the author's poster (central emblem), faded edges
im=PI.open('/mnt/user-data/uploads/1000132629.png').convert('RGB').crop((448,512,1066,934))
m=PI.new('L',im.size,0); ImageDraw.Draw(m).ellipse((12,4,im.width-12,im.height+10),fill=255); m=m.filter(ImageFilter.GaussianBlur(28))
bg=PI.new('RGB',im.size,(5,10,30)); bg.paste(im,(0,0),m); bg.save('emblem.png')
def cover(c,doc):
    c.saveState(); c.setFillColor(HexColor('#050a1e')); c.rect(0,0,W,H,fill=1,stroke=0)
    r=np.random.default_rng(3)
    for _ in range(260):
        c.setFillColor(white); c.setFillAlpha(float(r.uniform(.2,.9))); c.circle(float(r.uniform(0,W)),float(r.uniform(0,H)),float(r.uniform(.3,1.1)),fill=1,stroke=0)
    c.setFillAlpha(1)
    c.setFillColor(white); c.setFont('SB',44); c.drawCentredString(W/2,H-105,'BEKZODJON')
    c.setFillColor(GOLD); c.setFont('SB',32); c.drawCentredString(W/2,H-145,'THEORY')
    c.setStrokeColor(GOLD); c.line(150,H-162,W-150,H-162)
    c.setFillColor(HexColor('#b9c4e6')); c.setFont('S',12.5); c.drawCentredString(W/2,H-184,'Yadro va halqalar · Uchinchi nashr: isbotlar va halqa kodi')
    iw=W-30; ih=iw*im.height/im.width; c.drawImage('emblem.png',15,H-215-ih,iw,ih)
    c.setFillColor(GOLD); c.setFont('SB',14); c.drawCentredString(W/2,178,'Har halqa — bitta aniqlashtirish')
    c.setFillColor(white); c.setFont('S',13); c.drawCentredString(W/2,112,'Xudoyberdiyev Bekzodjon Xamroqul oʻgʻli')
    c.setFillColor(GREY); c.setFont('S',9.5); c.drawCentredString(W/2,90,'Toshkent · 2026'); c.drawCentredString(W/2,62,'Hisob-kitoblar va sahifalash AI (Claude) yordamida tayyorlandi')
    c.restoreState()
def page(c,doc):
    c.saveState(); c.setFillColor(NAVY); c.rect(0,H-30,W,30,fill=1,stroke=0); c.setFillColor(GOLD); c.rect(0,H-32,W,2,fill=1,stroke=0)
    c.setFont('SB',8.5); c.drawString(45,H-19,'BEKZODJON THEORY'); c.setFillColor(white); c.setFont('S',8.5); c.drawRightString(W-45,H-19,'Yadro va halqalar · 3-nashr')
    c.setFillColor(GREY); c.drawCentredString(W/2,24,str(doc.page)); c.restoreState()
g=lambda v:('0' if v==0 else f'{v:.1e}')
s=[Spacer(1,1),PageBreak()]
# 2
s+=H1('Asosiy natijalar')
s+=[P('Birinchi nashrdagi hisoblar uning taʼriflari asosida qaytadan dasturlandi va serverda oʻlchandi. Natija: <b>asosiy gʻoya ishlaydi</b> — chegaraga yaqin sonlarni «chegaragacha masofa» koʻrinishida saqlash katta aniqlik beradi. Lekin bir nechta daʼvo tasdiqlanmadi.'),
 T([['Savol','Javob'],['1 ga yaqin sonlarda aniqlik','Tasdiqlandi. float32: 1 − 10⁻⁷ da 19 % xato; halqa yozuvi: deyarli xatosiz'],['Butun sonlar bilan tartiblash','Tasdiqlandi (0 buzilish), lekin matndagi 4-qoida teskari yozilgan'],['Kod 27 → 13 bit','Tasdiqlanmadi: yadro va toʻliq mantissa hisobga olinmagan'],['1 TB → 83 GB','Tasdiqlanmadi: 1 TB → taxminan 108–133 GB'],['float32 dan tezroq','Yoʻq: yigʻindi sekinroq, solishtirish deyarli teng'],['Yangi taklif: BZT-32','32 bit; 0 va 1 yaqinida nisbiy xato ≤ 6·10⁻⁸']],[.36,.64]),
 P('Belgilar',h2),P('<b>Oʻlchov</b> — shu nashr uchun dasturda hisoblangan. <b>Manba</b> — boshqa olimlar ishi. <b>Taklif</b> — yangi gʻoya, mustaqil tekshiruv kerak. Sinovlar bulutdagi Linux serverida (Intel Xeon, 2 yadro) oʻtkazildi; maʼlumotlar sunʼiy.'),
 P('Mundarija',h2),P('1. Model · 2. Halqa chegarasi: 0.9, 0.99 yoki 0.999? · 3. Birinchi nashrga tuzatishlar · 4. BZT-32 · 5. Formatlar bilan solishtirish · 6. Tezlik · 7. Fanlarda hisoblar · 8. Siqish · 9. Oʻxshash nazariyalar · 10. Keyingi qadamlar'),PageBreak()]
# 3 model
s+=H1('1. Model: yadro va halqalar')
s+=[P('Har bir son <b>x = n + f</b>, bunda n — yadro (butun qism), f ∈ [0, 1). Chegaragacha masofa <b>d = 1 − f</b>. Agar d &lt; 0.1 boʻlsa: <b>d = y · 10⁻⁽ᵏ⁺¹⁾</b>, y ∈ [1, 10), k ≥ 1 — halqa raqami.'),
 P('<b>Tuzatilgan taʼrif:</b> k-halqa Hₖ = (1 − 10⁻ᵏ, 1 − 10⁻⁽ᵏ⁺¹⁾]. Masalan, H₁ = (0.9, 0.99], H₂ = (0.99, 0.999].'),
 Table([[Rings(3,size=390)]],colWidths=[CW],style=[('ALIGN',(0,0),(-1,-1),'CENTER')]),
 P('Misol: 0.9997 → d = 3·10⁻⁴ → k = 3, y = 3.0 (koʻk nuqta 3-halqada).'),PageBreak()]
# 4
e=R['edge']
s+=H1('2. Birinchi halqa 0.999 gacha boʻlsinmi?')
s+=[P('Taklif tekshirildi: halqa rejimi boshlanadigan chegara 0.9, 0.99 va 0.999 ga qoʻyildi (mantissa 6 xona). Jadvalda d = 1 − x ning <b>eng katta nisbiy xatosi</b>. Kichik son — yaxshi.'),
 T([['d oraligʻi','Chegara 0.9','Chegara 0.99','Chegara 0.999']]+[[n,g(e['0.1'][i]),g(e['0.01'][i]),g(e['0.001'][i])] for i,n in enumerate(['0.1 … 0.5','0.01 … 0.1','0.001 … 0.01','0.000001 … 0.001'])],[.31,.23,.23,.23]),Spacer(1,10),
 note('<b>Xulosa: chegarani 0.999 ga surish xatoni kamaytirmaydi, aksincha oshiradi.</b> 0.99…0.999 oraliqda xato taxminan 1000 barobar kattalashadi, chunki bu sonlar halqadan chiqib, qadami oʻzgarmas «tana» rejimiga tushadi. Shuning uchun 0.9 chegarasi saqlanadi. Xatoni haqiqatan kamaytiradigan yoʻl — BZT-32 (alohida bobda).'),
 P('Halqa sigʻimi',h2),P('Bitta halqaga ikki xona (0.9 … 0.999) sigʻdirilsa, mantissaga bir xona (3–4 bit) qoʻshish kerak boʻladi, aks holda aniqlik 10 barobar kamayadi. Halqa raqamidan 1 bit tejaladi, mantissaga 3–4 bit ketadi — foyda yoʻq.'),PageBreak()]
# 5 errata
s+=H1('3. Birinchi nashrga tuzatishlar')
s+=[T([['Birinchi nashr','Tekshiruv natijasi'],
 ['Taʼrif 2.2: Hⱼ = [1 − 10⁻⁽ʲ⁺¹⁾, 1 − 10⁻ʲ)','Chap uchi oʻng uchidan katta. Toʻgʻrisi «Model» bobida'],
 ['Tartib: katta m — katta son (2.4, 6.1)',f"Teskari: kichik m — katta son. Matn qoidasi 20 000 sonda {R['viol_text']} marta buzildi, ilovadagi sort_key esa 0 marta"],
 ['Halqa mantissasi 20 bit',f"y ∈ [1, 10) va 6 kasr xona uchun {R['m_bits']} bit kerak"],
 ['Son 13–30 bit',f"Halqa yozuvi 29 bit (yadro 0 boʻlsa), 24 bitli yadro bilan {R['bits_real']['full']} bit"],
 ['Turgʻun nuqtaga 27 bit kerak','[0,1) da 10⁻⁶ mutlaq xato uchun 19 bit yetadi'],
 ['1 TB → 83 GB (9.2 × 1.3)','4 bitli kodlarda «9» lar qolmaydi; ikki koeffitsiyentni koʻpaytirib boʻlmaydi'],
 ['10⁻³⁵ ham yadro-halqa bilan yoziladi (9.8)',f"6 xonali «tana» rejimida 10⁻³⁵ → {R['tiny']} boʻladi"],
 ['1 − 10⁻⁷ da float32 xatosi 12 % / 19 %',f"Toʻgʻrisi {R['f32_1e7'][1]:.1f} %"],
 ['9-bob: 22/25 ball','Muallif bahosi; oʻlchov jadvallari bilan almashtirildi'],
 ['Plakatlar: 10¹⁰⁰⁰⁰, 3× tez, 99.99 % aniqlik, 100 % mukammallik','Bu daʼvolar uchun kitobda sinov yoʻq; 3× tezlik oʻlchovga zid']],[.42,.58]),PageBreak()]
# 6 BZT32
s+=H1('4. Yaxshilangan format: BZT-32 (Taklif)')
s+=[P('Halqalar ikki tomonga ochiladi: <b>0 yaqinida ham, 1 yaqinida ham</b>. Son [0, 1] oraliqda boʻlsa, unga eng yaqin chegaragacha masofa saqlanadi: d = min(x, 1 − x).'),
 T([['1 bit: tomon s','31 bit: d (8 bit daraja + 23 bit mantissa)'],['s = 0: x = d','s = 1: x = 1 − d']],[.3,.7]),Spacer(1,10),
 P('Texnik jihatdan bu float32: [0, 1] sonlarida ishlatilmaydigan ishora biti «tomon» belgisi boʻlib xizmat qiladi. Halqa raqami alohida saqlanmaydi — u darajadan kelib chiqadi: k ≈ −log₁₀ d.'),
 P('Butun sonlar va katta qiymatlar uchun: x = n ± d, bunda n alohida butun maydonda saqlanadi (qoʻshimcha bit talab qiladi).'),
 P('Tartib kaliti',h2),P('s = 0 boʻlsa key = bits(d); s = 1 boʻlsa key = 2·bits(0.5) − bits(d).<br/>'+f"1 000 000 sonda tekshirildi: <b>{B['viol']} ta buzilish</b>.",body),
 note('<b>Muhim shart:</b> d manbaning oʻzida aniq hisoblanishi kerak. Son avval float32 ga yaxlitlangan boʻlsa, yoʻqolgan aniqlikni hech qanday format qaytarmaydi.'),PageBreak()]
# 7 shootout
s+=H1('5. Formatlar bilan solishtirish (Oʻlchov)')
s+=[P('Har bir toʻplamda 20 000 son. «Nisbiy xato» d = min(x, 1 − x) ga nisbatan. Kichik son — yaxshi.')]
for nm,t in [('1 ga yaqin','1 ga yaqin sonlar (d = 10⁻⁷ … 10⁻¹)'),('tekis','Tekis taqsimlangan sonlar [0, 1]'),('0 ga yaqin','0 ga yaqin sonlar (d = 10⁻⁷ … 10⁻¹)')]:
    rows=[['Format','Oʻrtadagi (median) nisbiy xato','Eng katta nisbiy xato','Eng katta mutlaq xato']]+[[k,g(v[0]),g(v[1]),g(v[2])] for k,v in R['shoot'][nm].items()]
    s+=[P(t,h2),T(rows,[.22,.30,.24,.24],hi=4)]
s+=[Spacer(1,6),P('BZT-32 eng katta nisbiy xatoda ikkala chegarada kuchli (0 tomonida float32 bilan teng). Tekis sonlarda posit32 va fixed32 mutlaq xato boʻyicha yaxshiroq. 16 bitli formatlarda 10⁻⁷ atrofida float16 diapazoni yetmaydi.',sm),PageBreak()]
# chart
x=np.logspace(-9,math.log10(.5),600); v=1-x
def ulp32(a): return np.spacing(a.astype(np.float32)).astype(float)/2
fig,ax=plt.subplots(figsize=(7.2,3.9),dpi=200)
ax.loglog(x,ulp32(v)/x,label='float32',color='#8890a8'); ax.loglog(x,.5/(2**32-1)/x,label='fixed32',color='#3d7be0'); ax.loglog(x,ulp32(x)/x,label='BZT-32',color='#d9a441',lw=2.5)
ax.set_xlabel('d = 1 − x'); ax.set_ylabel('nisbiy xato chegarasi'); ax.grid(alpha=.25); ax.legend(); fig.tight_layout(); fig.savefig('chart.png')
s+=H1('6. Xato va tezlik')
s+=[Image('chart.png',width=CW,height=CW*3.9/7.2),P('Yaxlitlashning nazariy chegarasi: d kichraygan sari float32 va fixed32 xatosi oʻsadi, BZT-32 niki deyarli oʻzgarmaydi.',sm),
 P('C++ tezlik sinovi: 10 000 000 son, 9 marta, mediana (Oʻlchov)',h2),
 T([['Amal','float32','BZT-32','BZT-R (1-nashr)'],['Yigʻindi, ms',f"{B['sum_f']:.1f}",f"{B['sum_bzt32']:.1f}",f"{B['sum_bztr']:.1f}"],['Solishtirish, ms',f"{B['cmp_f']:.1f}",f"{B['cmp_bzt']:.1f}",'oʻlchanmadi']],[.31,.23,.23,.23]),Spacer(1,8),
 note('Birinchi nashrdagi T3 mezoni (kamida 1.2× tez) <b>bajarilmadi</b>. Bu formatlarning foydasi aniqlikda, tezlikda emas. Vaqtlar ishga tushirishdan ishga tushirishga biroz oʻzgaradi.'),PageBreak()]
# science
def card(title,text,d,rows):
    k=max(1,int(math.ceil(-math.log10(d)-1e-9))-1)
    return KeepTogether([P(title,h2),P(text),Table([[Rings(min(k,10),size=112,label=f'k = {k}'),T(rows,[.20,.215,.215])]],colWidths=[.3*CW,.7*CW],style=[('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),0)]),Spacer(1,8)])
hdr=['Kattalik','float32','BZT-32']
def dr(k): a=S[k]; return ['d (aniq: '+g(a['d'])+')',g(a['f32']),g(a['bzt'])]
s+=H1('7. Fanlarda hisoblar (Oʻlchov)')
s+=[P('Har misolda koʻk nuqta son turgan halqani koʻrsatadi. float32 bu yerda 1 − d ni, BZT-32 esa d ning oʻzini saqlaydi. float64 ham bu misollarni yetarli aniqlikda hisoblaydi, lekin 2 barobar koʻp joy oladi.'),
 card('Matematika: 1 − 10⁻¹⁰','Ayirmani saqlash va qayta olish.',1e-10,[hdr,dr('Matematika')]),
 card('Kosmos: 7 TeV energiyali proton',f"Tezlik v/c = 1 − d. Lorentz omili γ = 1/√(d(2 − d)); kutilgan qiymat {S['lhc_g']:.1f}.",S['lhc']['d'],[hdr,dr('lhc'),['γ','cheksiz (xato)',f"{S['gamma'][2]:.1f}"]]),
 card('Kosmos: Yer sirtida vaqt sekinlashishi','Uzoqdagi soatga nisbatan 1 − GM/(Rc²). Bir sutkadagi farq:',S['grav']['d'],[hdr,dr('grav'),['mks / sutka',f"{S['grav_us'][1]:.1f}",f"{S['grav_us'][2]:.2f}"]]),
 PageBreak(),
 card('Neyrobiologiya: sekin sinaps izi','Soʻnish koʻpaytuvchisi exp(−dt/τ), dt = 0.1 ms, τ = 1000 s.',S['neuro']['d'],[hdr,dr('neuro'),['τ, sekund',f"{S['neuro_tau'][1]:.0f}",f"{S['neuro_tau'][2]:.0f}"]]),
 note(f"10 000 000 qadamli simulyatsiyada (kutilgan {B['v_true']:.4f}): float32 koʻpaytuvchi {B['v_f32']:.4f}; aniq d, lekin float32 holat {B['v_bzt']:.4f}; aniq d va float64 holat {B['v_bzt_double']:.4f}. <b>Aniq saqlashning oʻzi yetmaydi — yigʻiladigan holat ham aniq boʻlishi kerak.</b>"),
 card('DNK: nusxalash aniqligi',"Misol uchun bir asosga xato 10⁻¹⁰, genom 6.2·10⁹ asos juftligi (yaxlit darslik tartibidagi qiymatlar).",1e-10,[hdr,dr('dna'),['kutilgan mutatsiya',f"{S['dna_mut'][1]:.2f}",f"{S['dna_mut'][2]:.2f}"]]),
 card('Kvant: Grover algoritmi simulyatsiyasi',f"10 kubit, {S['grover_it']} iteratsiya; d = muvaffaqiyatsizlik ehtimoli. Kvant qurilmasi emas, klassik simulyatsiya.",S['grover']['d'],[hdr,dr('grover'),['nisbiy xato',g(abs(S['grover']['f32']/S['grover']['d']-1)),g(abs(S['grover']['bzt']/S['grover']['d']-1))]]),
 card('Sunʼiy intellekt: softmax ishonchi','10 sinf, logitlar (20, 0, …, 0).',S['ai']['d'],[hdr,dr('ai'),['yoʻqotish −ln p',g(S['ai_loss'][1]),g(S['ai_loss'][2])]]),
 P('Amaliy kutubxonalar bu muammoni allaqachon log-softmax, log1p va expm1 bilan yechadi.',sm),
 P('Algoritmlar: tartiblash',h2),P(f"BZT-32 kaliti butun son: 1 000 000 sonda {B['viol']} ta buzilish. Solishtirish tezligi float32 bilan deyarli teng."),PageBreak()]
# compression
c=R['comp']
s+=H1('8. Hajmni kamaytirish (Oʻlchov)')
s+=[P('1 000 000 float32 son, 250 talik bloklar, 4 bitli kvantlash; har blok uchun minimum va qadam ham saqlanadi.'),
 T([['Maʼlumot','4 bit','4 bit + zlib','SNR, dB','1 TB qancha boʻladi','Yoʻqotishsiz zlib']]+[[k,f'{v[0]:.1f}×',f'{v[1]:.1f}×',f'{v[2]:.0f}',f'{1000/v[1]:.0f} GB',f'{v[3]:.2f}×'] for k,v in c.items()],[.2,.12,.16,.1,.25,.17]),Spacer(1,10),
 P(f"Tasodifiy baytlar zlib bilan siqilmaydi (nisbat {R['random_zlib']:.4f})."),
 note('Halqa yozuvi 4 bitli kodlarga qoʻshimcha siqish bermaydi. Bu sinovda <b>1 TB → 100 GB ga yetilmadi</b>. 3 bit bilan yetish mumkin, lekin xato yanada ortadi; model sifati esa alohida oʻlchanishi kerak.'),PageBreak()]
# history
s+=H1('9. Oʻxshash nazariyalar: kim va qachon (Manba)')
s+=[T([['Yil','Muallif','Gʻoya','BZT dan farqi'],
 ['1971','R. Morris','Tapered floating point: aniqlik kattalikka qarab oʻzgaradi','1 chegarasiga emas, daraja kattaligiga bogʻliq'],
 ['1971','N. Kingsbury, P. Rayner','Logarifmik sonlar (LNS)','Sonning logarifmi saqlanadi'],
 ['1984','C. Clenshaw, F. Olver','Level-index: juda katta sonlar qatlam va indeks bilan','Katta sonlar uchun kuchli; halqa emas, darajalar minorasi'],
 ['2017','J. Gustafson, I. Yonemoto','Posit: 1 atrofida zichroq','Zichlik ±1 atrofida; BZT — yadro chegarasi va 0 da'],
 ['2024','L. Hunhold','Takum: positga muqobil','Keng diapazonga moʻljallangan'],
 ['2026','B. Xudoyberdiyev','Yadro + halqa: chegaragacha masofa','—']],[.08,.2,.36,.36]),
 P('Qanchalik yangi?',h2),P('Qisqa qidiruvda «yadro + halqa» yozuvining aynan oʻzi topilmadi, lekin bu yangilik isboti emas. «1 − x ni alohida saqlash» sonli hisoblashda maʼlum usul. BZT ning oʻziga xos tomoni — uni tushunarli geometrik rasm va yagona yozuvga aylantirishi.'),
 P('Nima bilan birlashtirish foydali (Taklif)',h2),
 T([['Birlashma','Nima beradi'],['Kahan yigʻindisi yoki double-double','Yigʻiladigan xatoni kamaytiradi (neyron misoli)'],['Interval arifmetikasi','Xato chegarasi kafolati'],['LNS','Koʻpaytirish va darajaga koʻtarish soddalashadi'],['Level-index','10¹⁰⁰⁰⁰ kabi juda katta sonlar'],['Posit / takum','Oraliq oʻrtasi va keng diapazon']],[.42,.58]),PageBreak()]
s+=H1('10. Keyingi qadamlar')
s+=[T([['Sinov','Holati'],['T1 — modelni siqish','Bajarilmadi: haqiqiy model va GPU kerak'],['T2 — datchik maʼlumoti','Bajarilmadi: haqiqiy datchik yozuvlari kerak'],['T3 — tezlik','Bajarildi: mezon bajarilmadi'],['T4 — kvant qurilmasi','Bajarilmadi (faqat simulyatsiya)'],['T5 — odam oʻqishi','Bajarilmadi: 30 koʻngilli kerak'],['T6 — kod hajmi','Bajarilmadi: real loyiha kerak'],['T7 — 1 TB','Faqat 1 mln sonli kichik sinov']],[.38,.62]),
 P('Takrorlash',h2),P('python3 calc.py<br/>g++ -O3 -march=native bench.cpp -o bench &amp;&amp; ./bench &gt; bench.txt<br/>python3 book.py',ParagraphStyle('m',parent=body,fontName='M',fontSize=9)),
 P('Adabiyotlar',h2)]
for t,u in [('Tapered floating point','https://en.wikipedia.org/wiki/Tapered_floating_point'),('Logarithmic number system','https://en.wikipedia.org/wiki/Logarithmic_arithmetics'),('Symmetric level-index arithmetic','https://en.wikipedia.org/wiki/Symmetric_level-index_arithmetic'),('Gustafson, Yonemoto — Posit arithmetic (2017)','https://www.gwern.net/doc/ai/nn/sparsity/low-precision/2017-gustafson.pdf'),('Hunhold — Takum hardware codec','https://arxiv.org/abs/2408.10594')]:
    s.append(P(f'• <a href="{u}" color="#3d7be0">{t}</a>',sm))
SimpleDocTemplate('Bekzodjon_Theory_2_nashr.pdf',pagesize=A4,leftMargin=45,rightMargin=45,topMargin=50,bottomMargin=42,title='Bekzodjon Theory 2-nashr',author='Xudoyberdiyev Bekzodjon').build(s,onFirstPage=cover,onLaterPages=page)

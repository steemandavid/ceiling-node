# voeding.py uitmap : voedingsgedeelte (blokken 1-6, 17, 18) als een doorlopend schema zonder labels.
# Gebruikt de tekenfuncties van build4.py. Controle: voeding_check.py vergelijkt de netlijst met het echte schema.
import sys,os
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=sys.argv[1]
src=open(HERE+'/build4.py').read().split('# ================= 1 input')[0]
exec(src)
q=[]
def auto(p):
    r=q.pop(0); assert r.rstrip('0123456789')==p,(r,p); return r
def v(ref,val,x,y,**k): q.append(ref); V(val,x,y,**k)
def h(ref,val,x,y,**k): q.append(ref); H(val,x,y,**k)
def gd(x,y): P('GND',x,y)
def cg(ref,val,x,y): v(ref,val,x,y); gd(x,y+3)
def D34(ref,x,y): h(ref,'SS34',x,y)
esp=parse('''(symbol "ESP32-deel" (pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes)
(property "Reference" "U" (at 0 0 0) (effects (font (size 1.27 1.27)))) (property "Value" "ESP32" (at 0 0 0) (effects (font (size 1.27 1.27))))
(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)))) (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)))) (property "Description" "" (at 0 0 0) (effects (font (size 1.27 1.27))))
(symbol "ESP32-deel_0_1" (rectangle (start -12.7 12.7) (end 12.7 -17.78) (stroke (width 0.254) (type default)) (fill (type background))))
(symbol "ESP32-deel_1_1" '''+''.join(f'(pin {t} line (at {x} {y} {r}) (length 5.08) (name "{n}" (effects (font (size 1.27 1.27)))) (number "{k}" (effects (font (size 1.27 1.27)))))' for t,x,y,r,n,k in
 (('power_in',0,17.78,270,'3V3',2),('power_in',0,-22.86,90,'GND',1),('bidirectional',-17.78,7.62,0,'IO10',18),('input',-17.78,0,0,'IO1',39),('input',-17.78,-7.62,0,'IO2',38),('output',-17.78,-15.24,0,'IO16',9)))+'))')
cache[PL,'ESP32-deel']=esp
t=lambda s,x,y,sz=1.5,b=False:T(s,x,y,sz,b)
# ---------------- 1 ingang
BOX(2,2,109.5,39,'1. Ingang 13,8 V: zekeringen, filter en polariteitsbrug')
J2('J1','IN 13,8V',7,14,'y',rp=(7,11.6),vp=(7,12.4)); J2('J2','IN 13,8V',7,22,'y',rp=(7,19.6),vp=(7,20.4))
W((9,14),(11,14)); h('F1','PTC',11,14); W((9,22),(11,22)); h('F2','PTC',11,22); W((9,23),(11,23),(11,26)); h('F3','PTC',11,26,below=True)
W((14,14),(31,14)); W((14,22),(15,22),(15,14)); W((9,15),(10,15),(10,29),(31,29)); W((14,26),(15,26),(15,29))
W((17.5,14),(17.5,20)); v('D1','SMBJ15CA',17.5,20); W((17.5,23),(17.5,29))
for x,a,c in((23.5,'C50','100n'),(27.5,'C51','1n')): W((x,14),(x,20)); v(a,c,x,20); W((x,23),(x,29))
S('Filter','Choke_CommonMode_FerriteCore_1423','L5','ACM7060-701',33,21,rp=(37.2,17.6),vp=(37.2,18.4),just='center')
W((31,14),(31,20)); W((31,29),(31,22))
W((35,20),(38,20),(38,21),(50,21),(57,21)); W((35,22),(41,22)); W((41,14),(41,36),(71.5,36),(71.5,21),(66,21)); W((57,14),(57,28))
for x,rs,qs in((49,('R39','R40','R41','R42'),('Q9','Q10')),(65,('R43','R44','R45','R46'),('Q11','Q12'))):
    b=x-8
    FET('P',qs[0],x,14,'x'); S('Transistor_FET','AO3400A',qs[1],'AO3404A',x,28,rp=(x+2.3,27.6),vp=(x+2.3,28.4))
    for y,r in((14,rs[0]),(28,rs[2])): h(r,'10k',b,y); W((b+3,y),(x-2,y))
    W((x-4,8),(x-4,9)); v(rs[1],'22k',x-4,9,side='l'); W((x-4,12),(x-4,14)); v(rs[3],'22k',x-4,28,side='l'); gd(x-4,31)
    W((x+1,8),(x+1,12)); W((x+1,16),(x+1,26)); gd(x+1,30)
W((45,8),(85,8)); cg('C52','10u/25V',73,8); cg('C53','100n',79,8); cg('C54','1n',82.8,8); h('L4','10uH',85,8); W((88,8),(116,8))
cg('C55','100n',91.5,8); cg('C1','100u/35V',96.2,8); v('R1','100k',102,8); v('R2','22k',102,11); gd(102,14); W((102,11),(111,11)); cg('C2','100n',106,11)
# ---------------- 2 omschakeling
BOX(112.5,2,169,35,'2. Omschakeling net / accu')
D34('D2',116,8); W((119,8),(175,8))
W((158,8),(158,16)); q.append('D25'); V('SS34',158,16); W((158,19),(158,28)); v('FB3','220R 2A',158,28); W((158,31),(158,44)); cg('C4','100u/35V',164,8)
t('Twee diodes: de hoogste spanning wint.\n\nMet netspanning staat hier ca. 13,4 V.\nDat is meer dan de 11,65 V van de accukant,\ndus D25 spert en de accu levert niets.\n\nValt het net weg, dan zakt de lijn en neemt\nD25 vanzelf over: ca. 11,3 V uit de accu.\nD2 belet dat die stroom de kabel in loopt.',117,14,1.7)
# ---------------- 3 lader
BOX(2,43.5,57,62,'3. Lader 5 V (enkel met netspanning)')
W((89.8,8),(89.8,41),(4.5,41),(4.5,50),(20,50)); cg('C6','10u/25V',7,50); cg('C7','10u/25V',12.5,50)
def BUCK(x,y,sym,ref,cb,l,lv):
    S('Regulator_Switching',sym,ref,sym+'-7',x,y,rp=(x,y-3.6),vp=(x,y-2.8),just='center'); gd(x,y+3); W((x-4,y+1),(x-5,y+1),(x-5,y-1)) if ref!='U2' else W((20,52),(18.5,52),(18.5,64.5),(79.3,64.5),(79.3,85),(196,85),(196,72),(199,72))
    W((x+4,y),(x+5,y)); h(cb,'100n',x+5,y,below=True); W((x+8,y),(x+8,y-1)); W((x+4,y-1),(x+9,y-1)); h(l,lv,x+9,y-1)
BUCK(24,51,'AP63205WU','U2','C8','L1','4u7H'); W((36,50),(56,50),(56,52),(57.5,52)); W((28,52),(29,52),(29,54),(38,54),(38,50)); cg('C9','22u/25V',41,50); cg('C10','22u/25V',48,50)
J2('J3','SHIELD 5V',59.5,52,rp=(59.5,49.3),vp=(59.5,50.1)); W((57.5,53),(56.5,53)); gd(56.5,53)
body.append(['rectangle',['start',g(62.5),g(46)],['end',g(75.7),g(60)],['stroke',['width','0.35'],['type','solid'],['color','0','0','160','1']],['fill',['type','none']],U()])
t('18650-shield\nmet accu\n(los blok,\ngeen deel van\nde print).\nLaadt de accu\nuit J3. De min\nvan de accu is\nde massa van J3.\nSchakelaar OFF.',63.2,46.8,1.5)
# ---------------- 18 accubeveiliging
S('Connector','Screw_Terminal_01x02','J9','SHIELD ACCU',78,53,rot=180,rp=(79,49.3),vp=(79,50.1),just='center')
BOX(82.2,43.5,96,63,'18. Accubeveiliging')
W((80,52),(83,52),(83,50)); h('F4','3AT',83,50); W((86,50),(88,50)); W((92,50),(119,50)); NC(80,53)
S('Transistor_FET','Q_PMOS_GSD','Q15','AO3401A',90,51,rot=90,rp=(90,47.4),vp=(90,48.2),just='center'); W((90,53),(90,54)); v('R58','10k',90,54); gd(90,57)
# ---------------- 17 omvormer
BOX(96.8,43.5,170,65,'17. Accu naar 11,65 V, met afschakeling')
v('R8','100k',99,50); v('R9','100k',99,53); gd(99,56); W((99,53),(106.8,53)); cg('C5','100n',103,53); W((106.8,53),(106.8,83),(194,83),(194,69),(199,69))
cg('C88','22u/25V',108.3,50); cg('C90','22u/25V',113.3,50)
S('Regulator_Switching','MT3608','U17','MT3608',122,51,rp=(122.5,53.8),vp=(122.5,54.6)); gd(122,54)
W((118.5,50),(118.5,46.5),(120.5,46.5)); h('L6','4u7H',120.5,46.5,below=True); W((123.5,46.5),(126,46.5),(126,50)); W((125,50),(126,50)); D34('D24',126,50); W((129,50),(163,50))
W((125,52),(127,52),(127,53),(131,53)); v('R50','100k',131,50); v('R51','5k1',131,53); v('R52','330',131,56); gd(131,59)
for x,r,c in((135.5,'C89','22u/25V'),(141,'C91','22u/25V'),(146.5,'C92','22u/25V'),(152,'C93','100n')): cg(r,c,x,50)
S('Transistor_FET','Q_PMOS_GSD','Q13','AO3407A',159,46,mir='y',rp=(151.5,45.2),vp=(151.5,46)); W((158,48),(158,50)); W((161,46),(168,46),(168,55)); W((163,46),(163,47)); S('Device','R','R56','100k',163,48.5,rot=180,fp=R6,lcsc='C25803',rp=(167.2,48.1),vp=(167.2,48.9),just='right')
S('Transistor_FET','AO3400A','Q14','AO3400A',167,57,rp=(163.2,59.6),vp=(163.2,60.4)); gd(168,59); W((119,52),(118,52),(118,63),(199,63)); W((162.5,63),(162.5,57),(165,57))
# ---------------- 18 vervolg: BAT_EN
BOX(172.5,53,196.5,79,'18. Vergrendeling')
v('R57','22k',174.5,63); gd(174.5,66); W((221,56),(180,56)); W((180,56),(180,57)); v('R55','10k',180,57); W((180,60),(180,63))
W((184,56),(184,69)); W((178.5,69),(184,69)); cg('C94','100n',178.5,69); S(PL,'TLV803S','U18','TLV803S (2,93 V)',185,73,rp=(176,75.4),vp=(176,76.2)); gd(184,77); W((188,73),(190,73),(190,63))
# ESP32
S(PL,'ESP32-deel','U7','ESP32-S3 (enkel de voedingspinnen)',206,66,rp=(207,59.4),vp=(199.5,77.8)); W((206,59),(206,56)); gd(206,75)
W((111,11),(111,39.5),(170.8,39.5),(170.8,81),(192,81),(192,66),(199,66))
# ---------------- 4 / 6 / 5
BOX(173,2,222,17,'4. Systeem 5 V (blijft aan op accu)')
cg('C11','10u/25V',175,8); cg('C12','10u/25V',181,8); W((175,8),(187,8)); BUCK(191,9,'AP63205WU','U3','C13','L2','4u7H'); W((203,8),(224,8)); W((195,10),(196,10),(196,12),(205,12),(205,8)); cg('C14','22u/25V',208,8); cg('C15','22u/25V',214.5,8)
BOX(173,19,222,35.2,'6. Buffer 5 V voor versterker en RGB-leds')
W((219.5,8),(219.5,18),(175.5,18),(175.5,25),(224,25)); cg('C23','10u/25V',190,25); cg('C24','100u/10V',200,25)
t('Geen aparte schakelaar meer:\nde ESP32 zet de leds en de versterker\nzelf uit met hun stuursignaal.',177,30.3)
v('R10','100k',150,85); gd(150,88)
BOX(173,36.5,222,52,'5. Systeem 3,3 V (blijft aan op accu)')
W((172,8),(172,43),(187,43)); cg('C16','10u/25V',175,43); cg('C17','10u/25V',181,43); BUCK(191,44,'AP63200WU','U4','C18','L3','10uH')
W((203,43),(224,43)); 
W((195,45),(196,45),(196,48),(202.5,48),(202.5,46),(205,46)); v('R53','68k',205,43); v('R54','22k',205,46); gd(205,49); cg('C19','22u/25V',210.5,43); cg('C20','22u/25V',215.8,43); W((221,43),(221,56))
# teksten
t('naar PIR, zoemer\nen audio-3,3 V',225,7); t('naar versterker\nen RGB-leds',225,24); t('naar ESP32\nen sensoren',225,42)
t('+VBR',73.5,6.3); t('+12V_IN  (ca. 13,7 V)',92,6.3); t('+12V  (net ca. 13,4 V / accu ca. 11,3 V)   ',119.5,5.4); t('ook naar sirene, noodlicht, IR-leds; van USB via D3',138,3.8)
t('+5V',206,6.3); t('+3V3',207,41.3); t('+5V_UPS',42.5,48.3); t('VBAT (3,0 tot 4,2 V)',99,48.3); t('UPS_OUT  11,65 V',133,48.3)
t('ADC_12V: netspanning meten',128,38); t('ADC_BAT: accuspanning meten',128,81.4); t('BAT_EN: hoog = accu ingeschakeld, laag = accu los',124,61.4); t('LAAD_EN: lader aan of uit',84,83.4); t('+12V_IN',60,39.5)
t('Ceiling node v4.9: voedingsgedeelte (blokken 1 tot 6, 17 en 18)',3,68,3.2,True)
t('Alles is met lijnen verbonden. Het pijltje omlaag is overal dezelfde massa (GND).\nEen stip is een verbinding. Lijnen die kruisen zonder stip raken elkaar niet.\nNiet getekend: extra ontstoorcondensatoren (blokken 14 en 16), testpads, klapferriet.',3,72,1.8)
for i,(c,s) in enumerate((((200,0,0),'net en 12 V'),((225,110,0),'accu'),((150,0,150),'5 V'),((0,90,210),'3,3 V'),((0,130,60),'signalen'),((60,60,60),'overige'))):
    x=3+12.5*i; body.append(['polyline',['pts',['xy',g(x),g(81.5)],['xy',g(x+3),g(81.5)]],['stroke',['width','0.6'],['type','solid'],['color',*map(str,c),'1']],['fill',['type','none']],U()]); t(s,x+3.6,80.9,1.8)
# ---------------- junctions, kleuren, wegschrijven
def on(p,w):
    (ax,ay),(bx,by)=w
    return (ax==bx==p[0] and min(ay,by)<p[1]<max(ay,by)) or (ay==by==p[1] and min(ax,bx)<p[0]<max(ax,bx))
wires=[((round(a[0],3),round(a[1],3)),(round(b[0],3),round(b[1],3))) for a,b in dict.fromkeys(wires) if a!=b]
cand={p for w in wires for p in w}|set(pinpts)
for p in sorted(cand):
    c=sum(p in w for w in wires)+pinpts.count(p)+2*sum(on(p,w) for w in wires)
    if c>=3: body.append(['junction',['at',g(p[0]),g(p[1])],['diameter','0'],['color','0','0','0','0'],U()])
par=list(range(len(wires)))
def fi(i):
    while par[i]!=i: i=par[i]
    return i
for i,a in enumerate(wires):
    for j,b in enumerate(wires):
        if i<j and (set(a)&set(b) or any(on(p,a) for p in b) or any(on(p,b) for p in a)): par[fi(i)]=fi(j)
RED,OR,PU,BL,GR=('200','0','0'),('225','110','0'),('150','0','150'),('0','90','210'),('0','130','60')
seed={(73,8):RED,(91.5,8):RED,(130,8):RED,(80,52):OR,(87,50):OR,(100,50):OR,(126,50):OR,(118.5,50):OR,(131,50):OR,(158,31):OR,(158,20):OR,(41,50):PU,(208,8):PU,(201,25):PU,(210.5,43):BL,(102,11):GR,(99,53):GR,(162.5,63):GR,(100,85):GR}
kl={}
for p,c in seed.items():
    hit=[i for i,w in enumerate(wires) if p in w or on(p,w)]; assert hit,p
    kl[fi(hit[0])]=c
for i,(a,b) in enumerate(wires):
    c=kl.get(fi(i),('60','60','60')); body.append(['wire',['pts',['xy',g(a[0]),g(a[1])],['xy',g(b[0]),g(b[1])]],['stroke',['width','0.35' if c in(RED,OR,PU,BL) else '0.22'],['type','solid'],['color',*c,'1']],U()])
def shift(o):
    if isinstance(o,list):
        if o and o[0] in('at','xy','start','end') and len(o)>2: o[1]=F(float(o[1])+5.08); o[2]=F(float(o[2])+5.08)
        else:
            for k in o: shift(k)
for o in body: shift(o)
os.makedirs(OUT,exist_ok=True); NM='ceiling-node-v4-voeding'
sch=['kicad_sch',['version','20260306'],['generator',Q('eeschema')],['generator_version',Q('10.0')],['uuid',root],['paper',Q('User'),'612','246'],
 ['title_block',['title',Q('Ceiling node v4: voeding')],['date',Q('2026-12-30')],['rev',Q('4.9')]],libs]+body+[['sheet_instances',['path',Q('/'),['page',Q('1')]]],['embedded_fonts','no']]
open(f'{OUT}/{NM}.kicad_sch','w').write(dump(sch)+'\n')

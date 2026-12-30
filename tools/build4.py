import sys,os,copy,uuid,math,json
sys.path.insert(0,'/tmp/claude-1000/s/099863721060/scratchpad')
from sx import *
N='ceiling-node-v4'; O='/home/john/claudecode/projects/ceiling-node/'+N; os.makedirs(O+'/'+N+'.pretty',exist_ok=True)
NS=uuid.UUID('6f1c0f2e-0000-4000-8000-000000000004'); cn=[0]
def nu(): cn[0]+=1; return Q(uuid.uuid5(NS,str(cn[0])))
U=lambda:['uuid',nu()]
root=nu(); G=2.54
F=lambda v:('%.4f'%v).rstrip('0').rstrip('.') if '.' in '%.4f'%v else str(v)
g=lambda v:F(v*G)
libs=['lib_symbols']; body=[]; wires=[]; pinpts=[]; PL='cn4'
def getlib(l,n):
    p=f'/usr/share/kicad/symbols/{l}.kicad_sym'
    fs=[p] if os.path.isfile(p) else [os.path.join(p,f) for f in sorted(os.listdir(p))]
    for f in fs:
        for s in allk(parse(open(f).read()),'symbol'):
            if s[1]==n: return s
    raise SystemExit('no symbol '+l+':'+n)
cache={}
def flat(l,n):
    if (l,n) in cache: return copy.deepcopy(cache[l,n])
    s=copy.deepcopy(getlib(l,n)); e=get(s,'extends')
    if e:
        b=copy.deepcopy(getlib(l,e[1])); on=e[1]
        for p in allk(s,'property'):
            q=prop(b,p[1])
            if q: b[b.index(q)]=p
            else: b.insert(b.index(allk(b,'property')[-1])+1,p)
        for u in allk(b,'symbol'): u[1]=Q(u[1].replace(on,n,1))
        s=b
    s[1]=Q(n); cache[l,n]=s; return copy.deepcopy(s)
# project library: parts without a KiCad symbol
def derive(l,src,new,ren={},fp=None,desc=None,ds=None):
    s=flat(l,src); s[1]=Q(new)
    for u in allk(s,'symbol'):
        u[1]=Q(u[1].replace(src,new,1))
        for p in allk(u,'pin'):
            k=get(p,'number')[1]
            if k in ren: get(p,'number')[1]=Q(ren[k][0]); get(p,'name')[1]=Q(ren[k][1])
    prop(s,'Value')[2]=Q(new)
    for nme,v in (('Footprint',fp),('Description',desc),('Datasheet',ds)):
        if v and prop(s,nme): prop(s,nme)[2]=Q(v)
    
    for u in allk(s,'symbol'):
        for p in allk(u,'pin'):
            if get(p,'name')[1] in('SDO','QOD'): p[1]='passive'
    cache[PL,new]=s; return s
own=[derive('Reference_Voltage','TL431DBZ','TLV431xSN1',{'1':('2','K'),'2':('1','REF'),'3':('3','A')},desc='1.24V shunt reference, 16V, SOT-23 (onsemi: 1=REF 2=K 3=A)',ds='https://www.onsemi.com/download/data-sheet/pdf/tlv431a-d.pdf'),
 derive('Power_Management','TPS22917DBV','TPS22918DBV',desc='5.5V 2A load switch, active high',ds='https://www.ti.com/lit/ds/symlink/tps22918.pdf'),
 derive('Sensor_Pressure','BMP280','SPA06-003',{'3':('3','SDA'),'4':('4','SCL')},desc='Pressure sensor, I2C 0x77 (SDO high)',ds='https://www.lcsc.com/product-detail/C30589048.html'),
 derive('Sensor_Audio','ICS-43434','MP34DT05-A',{'5':('1','VDD'),'2':('2','LR'),'3':('5','GND'),'4':('3','CLK'),'6':('4','DOUT')},fp=N+':MP34DT05-A',desc='PDM MEMS microphone, top port, 3x4x1mm',ds='https://www.st.com/resource/en/datasheet/mp34dt05-a.pdf'),
 derive('Device','Buzzer','MLT-8530',fp=N+':MLT-8530',desc='Passive magnetic buzzer 3.6V 16ohm 2.7kHz',ds='https://www.lcsc.com/product-detail/C94599.html'),
 derive('Power_Supervisor','TCM809','TLV803S',fp='Package_TO_SOT_SMD:SOT-23',desc='Voltage supervisor 2.93V, open-drain RESET, active low, 200ms',ds='https://www.ti.com/lit/ds/symlink/tlv803.pdf')]
for _s in own:
    if _s[1]=='TLV803S':
        for u in allk(_s,'symbol'):
            for p in allk(u,'pin'):
                if get(p,'number')[1]=='2': p[1]='open_collector'
    if _s[1]=='MP34DT05-A':
        for u in allk(_s,'symbol'):
            for p in list(allk(u,'pin')):
                if get(p,'name')[1]=='WS': u.remove(p)
def addlib(l,n):
    fid=f'{l}:{n}' if l!=PL else f'{N}:{n}'
    for s in allk(libs,'symbol'):
        if s[1]==fid: return s
    s=flat(l,n); s[1]=Q(fid); libs.append(s); return s
def W(*pts):
    for a,b in zip(pts,pts[1:]):
        assert a[0]==b[0] or a[1]==b[1],(a,b)
        if a!=b: wires.append((a,b))
def eff(just=None,sz=1.27,hide=False):
    return ['effects',['font',['size',F(sz),F(sz)]]]+([['justify']+just] if just else [])
def S(l,n,ref,val,x,y,rot=0,mir=None,fp=None,lcsc=None,rp=None,vp=None,mpn=None,dnp=False,just='left',hideval=False,note=None,board=True):
    ls=addlib(l,n); s=['symbol',['lib_id',ls[1]],['at',g(x),g(y),str(rot)]]
    if mir: s.append(['mirror',mir])
    power=l=='power'
    s+=[['unit','1'],['body_style','1'],['exclude_from_sim','no'],['in_bom','no' if power or n=='TestPoint' else 'yes'],['on_board','yes' if board else 'no'],['in_pos_files','yes'],['dnp','yes' if dnp else 'no'],U()]
    if fp is None: fp=(prop(ls,'Footprint') or [0,0,''])[2]
    def pr(k,v,px,py,hide):
        # field angle is relative to the symbol: compensate so text stays horizontal
        a='90' if rot in(90,270) else '0'
        j={'left':'left','right':'right','center':None}[just]
        if j and (rot==180 or mir=='y' and rot==0 or rot==90 and False): j={'left':'right','right':'left'}[j]
        if j and rot in(90,) : pass
        return ['property',Q(k),Q(v),['at',g(px),g(py),a]]+([['hide','yes']] if hide else [])+[eff([j] if j else None)]
    rp=rp or(x+1,y-.4); vp=vp or(x+1,y+.4)
    s+=[pr('Reference',ref,*rp,power),pr('Value',val,*vp,hideval),pr('Footprint',fp,x,y,True),pr('Datasheet',(prop(ls,'Datasheet')or[0,0,''])[2],x,y,True),pr('Description',(prop(ls,'Description')or[0,0,''])[2],x,y,True)]
    if lcsc: s.append(pr('LCSC',lcsc,x,y,True))
    if mpn: s.append(pr('MPN',mpn,x,y,True))
    if note: s.append(pr('Opmerking',note,x,y,True))
    out={}
    for u in allk(ls,'symbol'):
        for p in allk(u,'pin'):
            px,py=[float(v) for v in get(p,'at')[1:3]]; num=get(p,'number')[1]
            a=math.radians(rot); X=px*math.cos(a)-py*math.sin(a); Y=px*math.sin(a)+py*math.cos(a)
            if mir=='y':X=-X
            if mir=='x':Y=-Y
            pt=(round(x+X/G,3),round(y-Y/G,3)); out[num]=pt; pinpts.append(pt); s.append(['pin',Q(num),U()])
    s.append(['instances',['project',Q(N),['path',Q('/'+root),['reference',Q(ref)],['unit','1']]]]); body.append(s); return out
pc=[0]
def P(net,x,y):
    pc[0]+=1
    base={'GND':'GND','+12V':'+12V','+5V':'+5V','+3V3':'+3V3'}.get(net,'VDD')
    S('power',base,f'#PWR{pc[0]:03d}',net,x,y,vp=(x,y+1.5 if net=='GND' else y-1.4),rp=(x,y),just='center',hideval=net=='GND')
fc=[0]
def FLAG(x,y):
    fc[0]+=1; S('power','PWR_FLAG',f'#FLG{fc[0]:02d}','PWR_FLAG',x,y,vp=(x,y-1.6),rp=(x,y),just='center')
def L(net,x,y,d='r',shape='bidirectional'):
    rot,j={'r':(0,'left'),'l':(180,'right'),'u':(90,'left'),'d':(270,'right')}[d]
    body.append(['global_label',Q(net),['shape',shape],['at',g(x),g(y),str(rot)],eff([j]),U()]); pinpts.append((x,y))
def NC(x,y): body.append(['no_connect',['at',g(x),g(y)],U()])
def T(t,x,y,sz=1.6,bold=False):
    f=['font',['size',F(sz),F(sz)]]+([['bold','yes']] if bold else [])
    body.append(['text',Q(t.replace('\n','\\n')),['exclude_from_sim','no'],['at',g(x),g(y),'0'],['effects',f,['justify','left','top']],U()])
def BOX(x1,y1,x2,y2,title):
    body.append(['rectangle',['start',g(x1),g(y1)],['end',g(x2),g(y2)],['stroke',['width','0.2'],['type','dash'],['color','120','120','120','1']],['fill',['type','none']],U()])
    T(title,x1+.6,y1+.5,2.2,True)
# ---- parts catalogue: value -> (lib symbol, footprint, LCSC, MPN)
R6='Resistor_SMD:R_0603_1608Metric';R8='Resistor_SMD:R_0805_2012Metric';R12='Resistor_SMD:R_1206_3216Metric'
C6='Capacitor_SMD:C_0603_1608Metric';C8='Capacitor_SMD:C_0805_2012Metric';C12='Capacitor_SMD:C_1206_3216Metric'
CAT={'100':('R',R6,'C22775'),'330':('R',R6,'C23138'),'1k':('R',R6,'C21190'),'4k7':('R',R6,'C23162'),'2k2':('R',R6,'C4190'),'5k1':('R',R6,'C23186'),'10k':('R',R6,'C25804'),
'22k':('R',R6,'C31850'),'47k':('R',R6,'C25819'),'68k':('R',R6,'C23231'),'100k':('R',R6,'C25803'),'6R8':('R',R8,'C17774'),'2R2':('R',R12,'C25369'),'82/1206':('R',R12,'C17980'),
'1n':('C',C6,'C1588'),'10n':('C',C6,'C57112'),'100n':('C',C6,'C14663'),'1u':('C',C6,'C15849'),'4u7':('C',C6,'C19666'),'10u/25V':('C',C8,'C15850'),'22u/25V':('C',C8,'C45783'),
'100u/35V':('C_Polarized',N+':CP_Elec_6.3x7.7_HandSolder','C970686'),
'10uH':('L','Inductor_SMD:L_Sunlord_SWPA6045S','C79272'),'100u/10V':('C_Polarized','Capacitor_Tantalum_SMD:CP_EIA-6032-28_Kemet-C','C8649'),
'4u7H':('L','Inductor_SMD:L_Sunlord_SWPA6045S','C78804'),'3u9H':('L','Inductor_SMD:L_Sunlord_SWPA4030S','C96899'),
'PTC':('Polyfuse','Fuse:Fuse_1812_4532Metric','C20999'),'3AT':('Fuse','Fuse:Fuse_1206_3216Metric','C41342'),'600R':('FerriteBead_Small','Inductor_SMD:L_0805_2012Metric','C1017'),'220R 2A':('FerriteBead_Small','Inductor_SMD:L_0805_2012Metric','C85840'),
'SS34':('D_Schottky','Diode_SMD:D_SMA','C8678'),'SS14':('D_Schottky','Diode_SMD:D_SMA','C2480'),'SMBJ15CA':('D_TVS','Diode_SMD:D_SMB','C78809'),'ESD5V':('D_TVS','Diode_SMD:D_SOD-323','C19224'),'GROEN':('LED','LED_SMD:LED_0805_2012Metric','C84260'),
'XL-2835UWC-05':('LED','LED_SMD:LED_PLCC_2835','C2843881'),'XL-2835IR-T202':('LED',N+':LED_2835_IR','C5221243'),'100/1206':('R',R12,'C17901')}
SHOW={'4u7H':'4.7uH 3.3A','3u9H':'3.9uH 2.1A','6R8':'6.8','2R2':'2.2 (1206)','10uH':'10uH 2.45A','PTC':'PTC 1,1A','3AT':'3A traag','ESD5V':'ESD 5V','GROEN':'groen 0805','82/1206':'82 (1206)','100/1206':'100 (1206)','600R':'600R@100MHz','220R 2A':'220R@100MHz'}
rn={}
ex={'R':38,'C':49,'D':14,'L':3,'FB':2,'F':1}; EX=[False]
def auto(p):
    d=ex if EX[0] else rn
    d[p]=d.get(p,0)+1; return p+str(d[p])
PRE={'R':'R','C':'C','C_Polarized':'C','L':'L','Polyfuse':'F','Fuse':'F','FerriteBead_Small':'FB','D_Schottky':'D','D_TVS':'D','LED':'D'}
DIO=('D_Schottky','D_TVS','LED')
def two(v): return CAT[v]
def V(v,x,y,kup=True,dnp=False,side='r'):
    "vertical two-pin part from (x,y) to (x,y+3)"
    sy,fp,lc=two(v); ref=auto(PRE[sy]); c=(x,y+1.5)
    rot=(270 if kup else 90) if sy in DIO else 0
    dx=.9 if sy not in('C','C_Polarized') else 1.2
    if side=='l': dx=-dx
    if rot==270 : j='left' if side=='l' else 'right'
    else: j='left' if side=='r' else 'right'
    if rot==270: j={'l':'right','r':'left'}[side]
    if rot==90: j={'l':'left','r':'right'}[side]
    val=SHOW.get(v,v)+(' DNP' if dnp else '')
    S('Device',sy,ref,val,*c,rot=rot,fp=fp,lcsc=lc,rp=(x+dx,y+1.1),vp=(x+dx,y+1.9),just=j,dnp=dnp)
    if sy=='FerriteBead_Small': W((x,y),(x,y+.5)); W((x,y+2.5),(x,y+3))
    return ref
def H(v,x,y,kright=True,below=False):
    "horizontal two-pin part from (x,y) to (x+3,y)"
    sy,fp,lc=two(v); ref=auto(PRE[sy]); c=(x+1.5,y)
    rot=(180 if kright else 0) if sy in DIO else 90
    if below: rp,vp=(c[0],y+1.3),(c[0],y+2.1)
    else: rp,vp=(c[0],y-2),(c[0],y-1.2)
    S('Device',sy,ref,SHOW.get(v,v),*c,rot=rot,fp=fp,lcsc=lc,rp=rp,vp=vp,just='center')
    if sy=='FerriteBead_Small': W((x,y),(x+.5,y)); W((x+2.5,y),(x+3,y))
    return ref
def CG(v,x,y): V(v,x,y); P('GND',x,y+3)
def J2(ref,val,x,y,mir=None,rp=None,vp=None):
    return S('Connector','Screw_Terminal_01x02',ref,val,x,y,mir=mir,fp=N+':KF350-3.5-2P',lcsc='C474892',mpn='KF350-3.5-2P',rp=rp or(x,y-1.9),vp=vp or(x,y+2.6),just='center')
def J3P(ref,val,x,y,rp=None,vp=None):
    return S('Connector','Screw_Terminal_01x03',ref,val,x,y,fp=N+':KF350-3.5-3P',lcsc='C474893',mpn='KF350-3.5-3P',rp=rp or(x,y-2.9),vp=vp or(x,y+2.6),just='center')
def FET(ty,ref,x,y,mir=None):
    d={'P':('Q_PMOS_GSD','AO3407A','C15155'),'N':('AO3400A','AO3400A','C20917')}[ty]
    return S('Transistor_FET',d[0],ref,d[1],x,y,mir=mir,fp='Package_TO_SOT_SMD:SOT-23',lcsc=d[2],mpn=d[1],rp=(x+2.3,y-.4),vp=(x+2.3,y+.4))
# ================= 1 input
BOX(63,107,126,160,'1. Ingang 13,8 V (UTP, 4 paren), polariteit vrij')
def NG(v,x,y,n=3): V(v,x,y)
J2('J1','IN 13,8V',67,114,'y',rp=(67,111.6),vp=(67,112.4)); J2('J2','IN 13,8V',67,122,'y')
W((69,114),(71,114)); H('PTC',71,114); EX[0]=True; W((69,122),(71,122)); H('PTC',71,122); W((69,123),(71,123),(71,124.5)); W((71,124.5),(71,126)); H('PTC',71,126); EX[0]=False
W((74,114),(91,114)); W((74,122),(75,122),(75,114)); W((69,115),(70,115),(70,129),(75,129)); W((74,126),(75,126),(75,129)); W((75,129),(91,129))
V('SMBJ15CA',77.5,120); W((77.5,114),(77.5,120)); W((77.5,123),(77.5,129)); EX[0]=True
for x,v in((83.5,'100n'),(87.5,'1n')): W((x,114),(x,120)); V(v,x,120); W((x,123),(x,129))
S('Filter','Choke_CommonMode_FerriteCore_1423','L5','ACM7060-701',93,121,fp='Inductor_SMD:L_CommonModeChoke_TDK_ACM7060',lcsc='C78246',mpn='ACM7060-701-2PL-TL01',rp=(93,117.6),vp=(93,118.4),just='center')
W((91,114),(91,120)); W((91,129),(91,122)); W((95,120),(96,120)); L('IN_A',96,120); W((95,122),(96,122)); L('IN_B',96,122)
EXQ=[9]
def LEG(x,a,b):
    for ty,y in(('P',118),('N',126)):
        ref=f'Q{EXQ[0]}'; EXQ[0]+=1
        if ty=='P': FET('P',ref,x,y,'x')
        else: S('Transistor_FET','AO3400A',ref,'AO3404A',x,y,fp='Package_TO_SOT_SMD:SOT-23',lcsc='C30010',mpn='AO3404A',rp=(x+2.3,y-.4),vp=(x+2.3,y+.4))
        W((x-3,y),(x-2,y)); H('10k',x-6,y); L(b,x-6,y,'l','input')
        if ty=='P': V('22k',x-3,112,side='l'); W((x-3,115),(x-3,118)); W((x+1,y-2),(x+1,112))
        else: V('22k',x-3,y,side='l'); P('GND',x-3,y+3); P('GND',x+1,y+2)
    W((x+1,120),(x+1,124)); W((x+1,122),(x+2,122)); L(a,x+2,122)
LEG(104.5,'IN_A','IN_B'); LEG(121,'IN_B','IN_A'); W((101.5,112),(122,112)); P('+VBR',109,112); FLAG(114,112)
W((67,140),(86,140)); P('+VBR',67,140); CG('10u/25V',67,140); CG('100n',72,140); CG('1n',76,140); H('10uH',86,140); W((89,140),(119,140)); CG('100n',92,140); EX[0]=False
CG('100u/35V',97,140); V('100k',104,140); V('22k',104,143); P('GND',104,146); W((104,143),(111,143)); CG('100n',108,143); L('ADC_12V',111,143,'r','output')
P('+12V_IN',119,140); FLAG(115,140); P('GND',67,148); FLAG(69,148); W((67,148),(69,148))
T('Polariteit maakt niet uit: Q9-Q12 richten de spanning zelf recht (verlies ca. 0,1 V).\nJ1 en J2 staan parallel. F1-F3 herstellen vanzelf, ook als J1 en J2 onderling omgewisseld zijn.\nL5 en L4 houden storing van en naar de kabel tegen. ADC_12V: 13,8 V geeft 2,49 V.',66,152)
S('Mechanical','Housing','FC1','ZCAT3035-1330-BK',76,133.5,fp='',lcsc='C383425',mpn='ZCAT3035-1330-BK',board=False,note='Los onderdeel: ferrietkern op de voedingskabel, niet door JLCPCB te plaatsen',rp=(78.5,133),vp=(78.5,133.9))
T('Klapferriet om de voedingskabel, kabel er 2 tot 3 keer door.',88,133)
# ================= 13 status + expansion
BOX(5,6,60,32,'13. Statusled en uitbreiding'); EX[0]=True
FET('N','Q8',18,24); L('LED_STATUS',9,24,'l','input') if False else None
W((10.5,24),(12,24)); L('LED_STATUS',10.5,24,'l','input'); H('100',12,24); W((15,24),(16,24)); V('10k',15.5,24); P('GND',15.5,27); P('GND',19,26); V('GROEN',19,19,kup=False); V('330',19,16); P('+5V',19,16)
S('Connector_Generic','Conn_01x07','J10','UITBREIDING (leeg)',50,20,fp='Connector_PinHeader_2.54mm:PinHeader_1x07_P2.54mm_Vertical',rp=(50,15.2),vp=(50,24.8),just='center',dnp=True)
for i,n in enumerate(('GND','+5V','+3V3','IO39','IO40','IO41','IO42')):
    W((48,17+i),(46,17+i))
    if n[0] in'+G': L(n,46,17+i,'l','input')
    else: L(n,46,17+i,'l')
T('Groene led: dimbaar en uit te zetten via ESPHome.\nJ10: 4 vrije pinnen, bv. voor een mmWave-radar.',26,28)
# ================= 14 extra filtering
BOX(5,137,60,160,'14. Extra ontstoring en ESD bij de klemmen')
def ROW(y,x,net,vals,lab=False):
    W((x,y),(x+4.5*(len(vals)-1)+.01,y)) if len(vals)>1 else None
    if lab: W((x-1,y),(x,y)); L(net,x-1,y,'l')
    else: P(net,x,y)
    for i,v in enumerate(vals): V(v,x+4.5*i,y); P('GND',x+4.5*i,y+3)
s_=wires
def ROW(y,x,net,vals,lab=False):
    X=[x+4.5*i for i in range(len(vals))]
    if len(X)>1: W((X[0],y),(X[-1],y))
    if lab: W((x-1,y),(x,y)); L(net,x-1,y,'l')
    else: P(net,x,y)
    for a,v in zip(X,vals): CG(v,a,y)
ROW(142,8,'+12V_IN',['100n']); ROW(142,14,'+12V',['100n']*5+['1n']); ROW(142,43,'+5V',['100n']*3)
ROW(148,8,'+3V3',['100n','1n']); ROW(148,19,'+5V_UPS',['100n','1n']); ROW(148,33,'VBAT',['100n','1n'],True); ROW(148,47,'ESP_EN',['100n'],True); ROW(148,56,'BOOT',['100n'],True)
ROW(154,13,'ROOK_IN',['ESD5V','1n'],True); ROW(154,26,'PIR_OUT',['ESD5V','1n'],True); ROW(154,38,'PIR_5V',['100n','1n'],True); ROW(154,49,'SPK_P',['ESD5V'],True); ROW(154,56.5,'SPK_N',['ESD5V'],True)
EX[0]=False
# ================= 2 changeover
BOX(63,6,126,32,'2. Omschakeling netvoeding / accu')
P('+12V_IN',67,14); W((67,14),(69,14)); H('SS34',69,14); W((72,14),(106,14)); W((67,14),(67,20)); V('68k',67,20); V('10k',67,23); P('GND',67,26)
W((67,23),(77,23)); CG('10n',72,23)
S(PL,'TLV431xSN1','U1','TLV431ASN1',78,23,rot=90,fp='Package_TO_SOT_SMD:SOT-23',lcsc='C127592',mpn='TLV431ASN1T1G',rp=(79.2,22.6),vp=(79.2,23.4),just='right'); P('GND',78,24)
V('47k',78,14,side='l'); V('10k',78,18,side='l'); W((78,17),(78,18)); W((78,21),(78,22)); W((78,18),(82,18))
FET('P','Q2',84,18,'x'); W((85,16),(85,14)); W((85,20),(91,20),(91,18),(94,18)); V('100k',91,20); P('GND',91,23)
FET('P','Q1',96,18,'x'); W((97,16),(97,14)); W((97,20),(97,24),(98,24)); L('UPS_12V',98,24,'r','input')
CG('100u/35V',104,14) ; P('+12V',106,14); FLAG(101,14)
J2('J3','SHIELD 5V',121.5,16,rp=(121.5,13.7),vp=(121.5,14.5)); J2('J9','SHIELD ACCU',121.5,19,rp=(121.5,21.6),vp=(121.5,22.4))
W((119.5,16),(114,16)); P('+5V_UPS',114,16); W((119.5,17),(118,17)); P('GND',118,17); L('ACCU_MIN',119.5,19,'l'); L('ACCU_PLUS',119.5,20,'l'); EX[0]=True; H('220R 2A',70,30,below=False); EX[0]=False; L('UPS_ACCU',73,30); L('UPS_12V',70,30,'l','output')
W((112,20),(112,21)); L('VBAT',112,20,'l','output'); V('100k',112,21); V('100k',112,24); P('GND',112,27); W((112,24),(107,24)) ; L('ADC_BAT',107,24,'l','output') if False else None
wires.pop(); W((112,24),(116,24)); CG('100n',116,24); W((116,24),(118,24)); L('ADC_BAT',118,24,'r','output')
T('Netspanning boven 9,7 V: U1 geleidt, Q2 zet Q1 dicht, de accu wordt niet belast.\nValt ze weg: Q1 gaat open; tot dan loopt de stroom al via zijn interne diode.',80,28.3)
T('Aansluitblok 18650-shield:  J3: 1=5V+ (laden)  2=GND    J9: 1=GND  2=BAT+',77,8.6)
# ================= bucks
def BUCK(y,title,vin,vout,sym,ref,lcsc,ind,note,fb=None):
    BOX(5,y-7,60,y+8,title); x=22
    P(vin,7,y-1); W((7,y-1),(x-4,y-1)); CG('10u/25V',7,y-1); CG('10u/25V',12,y-1)
    S('Regulator_Switching',sym,ref,sym+'-7',x,y,lcsc=lcsc,mpn=sym+'-7',rp=(x,y-3.6),vp=(x,y-2.8),just='center'); P('GND',x,y+3)
    W((x-4,y+1),(x-5,y+1),(x-5,y-1))
    W((x+4,y),(x+5,y)); H('100n',x+5,y,below=True); W((x+8,y),(x+8,y-1)); W((x+4,y-1),(x+9,y-1)); H(ind,x+9,y-1); W((x+12,y-1),(x+32,y-1))
    if fb:
        sv=dict(ex); ex['R']=52; EX[0]=True
        W((x+4,y+1),(x+5,y+1),(x+5,y+3),(x+14,y+3)); W((x+14,y-1),(x+14,y)); V(fb[0],x+14,y,side='l'); V(fb[1],x+14,y+3,side='l'); P('GND',x+14,y+6); EX[0]=False; ex.clear(); ex.update(sv)
    else: W((x+4,y+1),(x+5,y+1),(x+5,y+3),(x+14,y+3),(x+14,y-1))
    CG('22u/25V',x+16,y-1); CG('22u/25V',x+22,y-1); P(vout,x+32,y-1); FLAG(x+28,y-1)
    T(note,31 if not fb else 39,y+5)
BUCK(42,'3. Voeding UPS-lader 5 V (enkel uit het net)','+12V_IN','+5V_UPS','AP63205WU','U2','C2071056','4u7H','Laadstroom van het accushield: 0,5 A gemeten.')
BUCK(59,'4. Systeem 5 V (blijft aan op accu)','+12V','+5V','AP63205WU','U3','C2071056','4u7H','Voedt PIR, zoemer en de schakelbare 5 V.')
BUCK(76,'5. Systeem 3,3 V (blijft aan op accu)','+12V','+3V3','AP63200WU','U4','C2071868','10uH','Voedt ESP32-S3 en sensoren.\n0,8 V x (1 + 68k / 22k) = 3,27 V',('68k','22k'))
# ================= load switch
BOX(5,86,60,104,'6. Schakelbare 5 V (uit in spaarstand)'); x,y=24,93
P('+5V',10,y-1); W((10,y-1),(x-4,y-1)); CG('10u/25V',10,y-1)
S(PL,'TPS22918DBV','U5','TPS22918DBV',x,y,lcsc='C131941',mpn='TPS22918DBVR',rp=(x,y-3.6),vp=(x,y-2.8),just='center'); P('GND',x,y+3)
W((x-4,y),(x-8,y)); CG('1n',x-8,y); W((x-4,y+1),(x-5,y+1),(x-5,y+5),(x-9,y+5)); L('5V_SW_EN',x-9,y+5,'l','input'); V('100k',x-5,y+5); P('GND',x-5,y+8)
W((x+4,y+1),(x+5,y+1),(x+5,y-1)); W((x+4,y-1),(x+24,y-1)); CG('10u/25V',x+9,y-1); CG('100u/10V',x+15,y-1); P('+5V_SW',x+24,y-1)
T('Voedt versterker en RGB-leds.',38,100)
# ================= USB
BOX(5,107,60,134,'7. USB-C (programmeren)'); x,y=14,119
u=S('Connector','USB_C_Receptacle_USB2.0_16P','J4','USB-C',x,y,fp='Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12',lcsc='C165948',mpn='TYPE-C-31-M-12',rp=(x-3,y-9.2),vp=(x-3,y-8.4),just='center')
W((x,y+9),(x,y+10)); W((x-3,y+9),(x-3,y+10),(x,y+10)); P('GND',x,y+10)
W((20,113),(36,113)); L('VBUS',30,112,'u'); W((30,112),(30,113)); H('SS34',36,113); W((39,113),(43,113)); P('+12V',43,113)
W((20,115),(37,115)); V('5k1',37,115); P('GND',37,118); W((20,116),(32,116)); V('5k1',32,116); P('GND',32,119)
W((20,118),(21,118),(21,119),(20,119)); W((21,118),(22,118)); L('USB_DM',22,118); W((20,120),(21,120),(21,121),(20,121)); W((21,120),(22,120)); L('USB_DP',22,120)
NC(20,124); NC(20,125)
S('Power_Protection','USBLC6-2SC6','U6','USBLC6-2SC6',48,121,lcsc='C2687116',mpn='USBLC6-2SC6',rp=(49.6,122.9),vp=(49.6,123.7)); P('GND',48,124); W((48,119),(48,117)); L('VBUS',48,117,'u')
for a,b,c in((45,'l',46),(51,'r',50)):
    W((c,121),(a,121)); L('USB_DM',a,121,b); W((c,122),(a,122)); L('USB_DP',a,122,b)
T('Op USB alleen: ESP32 en sensoren werken, de sirene niet.\nVoor uploads vanaf de werktafel; daarna via wifi (OTA).',20,127.5)
# ================= ESP32
BOX(63,35,126,104,'8. ESP32-S3-WROOM-1-N16R8'); x,y=95,64
S('RF_Module','ESP32-S3-WROOM-1','U7','ESP32-S3-WROOM-1-N16R8',x,y,lcsc='C2913202',mpn='ESP32-S3-WROOM-1-N16R8',rp=(x+1,y-11.6),vp=(x+1,y+12)); P('GND',x,y+11)
W((95,53),(95,47),(112,47)); CG('22u/25V',100,47); CG('100n',106,47); P('+3V3',112,47)
lft=[('ESP_EN',55),('BOOT',57),('ADC_12V',58),('ADC_BAT',59),(0,60),('SIREN',61),('LED_WIT',62),('BUZZER',63),('PIR',64),('I2C_SDA',65),('I2C_SCL',66),('BAT_EN',67),('MIC_CLK',68),('MIC_SD',69),('AMP_BCLK',70),('AMP_LRCLK',71),('ROOK',72),('5V_SW_EN',73)]
rgt=[('TXD0',55),('RXD0',56),('IR_TX',57),('IR_RX',58),('USB_DM',59),('USB_DP',60),('AMP_DIN',61),(0,62),(0,63),(0,64),('LED_STATUS',65),('IO39',66),('IO40',67),('IO41',68),('IO42',69),(0,70),(0,71),('AMP_SD',72),('RGB_DATA',73)]
for lab,yy in lft:
    if lab: W((89,yy),(87,yy)); L(lab,87,yy,'l')
    else: NC(89,yy)
for lab,yy in rgt:
    if lab: W((101,yy),(103,yy)); L(lab,103,yy,'r')
    else: NC(101,yy)
T('Niet gebruikt: GPIO3, 45, 46 (opstartpinnen),\nGPIO35-37 (bezet door PSRAM). IO39-42 op J10.',66,78)
def SW(ref,val,x,y): S('Switch','SW_Push',ref,val,x,y,rot=90,fp='Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A',lcsc='C318884',mpn='TS-1187A-B-A-B',rp=(x+1.3,y-.4),vp=(x+1.3,y+.4),just='right')
P('+3V3',72,86); V('10k',72,86); CG('1u',76,89); SW('SW1','RESET',81,91); P('GND',81,93); W((72,89),(84,89)); L('ESP_EN',84,89)
P('+3V3',95,86); V('10k',95,86); SW('SW2','BOOT',99,91); P('GND',99,93); W((95,89),(102,89)); L('BOOT',102,89)
for i,(nn,yy) in enumerate((('TXD0',89),('RXD0',93))):
    S('Connector','TestPoint',f'TP{i+1}',nn,113,yy,fp='TestPoint:TestPoint_Pad_D1.5mm',rp=(113.8,yy-1.6),vp=(113.8,yy-.8)); W((113,yy),(115,yy)); L(nn,115,yy)
# ================= sensors
BOX(130,6,228,40,'9. Sensoren (I2C)')
def I2C(x,sda,scl,d):
    for nn,yy in(('I2C_SDA',sda),('I2C_SCL',scl)):
        W((x,yy),(x+(-1 if d=='l' else 1),yy)); L(nn,x+(-1 if d=='l' else 1),yy,d)
S('Sensor_Humidity','SHT4x','U8','SHT40-AD1B',146,18,lcsc='C2909890',mpn='SHT40-AD1B-R2',rp=(148.5,15.4),vp=(148.5,16.2)); I2C(143,19,17,'l'); P('+3V3',147,15); P('GND',147,21)
S(PL,'SPA06-003','U9','SPA06-003',168,18,lcsc='C30589048',mpn='SPA06-003',rp=(170.5,14.2),vp=(170.5,15)); I2C(164,17,16,'l')
W((168,14),(169,14)); P('+3V3',168,14); W((168,21),(169,21)); P('GND',168,21); W((164,18),(163,18),(163,19),(164,19)); W((163,18),(162,18)); L('+3V3',162,18,'l','input')
S('Sensor_Optical','LTR-303ALS-01','U10','LTR-303ALS-01',190,18,lcsc='C364577',mpn='LTR-303ALS-01',rp=(192.5,13.4),vp=(192.5,14.2)); I2C(186,17,19,'l'); P('+3V3',190,14); P('GND',190,22); NC(194,18)
S('Sensor_Gas','SCD40-D-R2','U11','SCD40-D-R2',210,18,lcsc='C3659421',mpn='SCD40-D-R2',rp=(212.5,14.2),vp=(212.5,15),note='Niet plaatsen (DNP). Zelf solderen op 6 van de 20 printen',dnp=True); I2C(214,17,18,'r'); P('+3V3_A',210,15); P('GND',210,21)
T('Adressen: SHT40 0x44, SPA06 0x77, LTR-303 0x29, SCD40 0x62.\nU11 (SCD40) enkel voor werkkamer, 4 slaapkamers en woonkamer.\nCondensatoren elk vlak bij hun sensor plaatsen.',186,31)
P('+3V3',136,31); W((136,31),(151,31)); W((136,34),(151,34)); P('GND',136,34)
for i,v in enumerate(('100n','100n','100n','1u')): V(v,136+5*i,31)
P('+3V3_A',157,31); W((157,31),(162,31)); W((157,34),(162,34)); P('GND',157,34)
for i,v in enumerate(('100n','10u/25V')): V(v,157+5*i,31)
for x,nn in((168,'I2C_SDA'),(176,'I2C_SCL')): P('+3V3',x,30); V('2k2',x,30); W((x,33),(x,34)); L(nn,x,34,'d')
# ================= testpads
BOX(130,149,185,159.8,'15. Testpads (achterkant)')
TPS=['GND','GND','+VBR','+12V_IN','+12V','+5V','+3V3','+3V3_A','+5V_SW','+5V_UPS','UPS_OUT','ADC_12V','ADC_BAT','I2C_SDA','I2C_SCL','PIR','ROOK','SIREN','BUZZER','IR_TX','IR_RX','LED_WIT','RGB_DATA','5V_SW_EN']
for i,n in enumerate(TPS):
    X=132+2.2*i; X=round(X*2)/2
    S('Connector','TestPoint',f'TP{i+3}',n,X,154,fp='TestPoint:TestPoint_Pad_D1.5mm',rp=(X,152.0 if i%2 else 151.2),vp=(X,153),just='center',hideval=True); L(n,X,154,'d')
# ================= audio
BOX(130,43,228,76,'10. Geluid')
S(PL,'MP34DT05-A','U12','MP34DT05-A',142,57,lcsc='C2688664',mpn='MP34DT05TR-A',rp=(144.5,53.0),vp=(144.5,53.8)); P('+3V3_A',142,54); P('GND',142,60)
for nn,yy in(('MIC_CLK',57),('MIC_SD',58)): W((146,yy),(148,yy)); L(nn,148,yy)
W((138,56),(136,56),(136,60)); P('GND',136,60); CG('100k',147,58)
P('+5V',131,67); W((131,67),(137,67)); CG('1u',133,67); W((137,68),(136,68),(136,67)); S('Regulator_Linear','AP2112K-3.3','U16','AP2112K-3.3',140,68,lcsc='C51118',mpn='AP2112K-3.3TRG1',rp=(140,65),vp=(140,65.8),just='center'); P('GND',140,71)
W((143,67),(158,67)); CG('10u/25V',146,67); CG('100n',151,67); P('+3V3_A',158,67)
T('Aparte stabiele 3,3 V voor SCD40 en microfoon.',133,73)
x,y=188,59
S('Audio','MAX98357A','U13','MAX98357AETE+T',x,y,lcsc='C910544',mpn='MAX98357AETE+T',rp=(x+2.5,y+5.6),vp=(x+2.5,y+6.4)); P('+5V_SW',x,y-5)
W((x-1,y+5),(x+1,y+5)); P('GND',x-1,y+5)
for nn,yy in(('AMP_DIN',y-3),('AMP_BCLK',y-2),('AMP_LRCLK',y-1)): W((x-5,yy),(x-6,yy)); L(nn,x-6,yy,'l')
W((x-5,y+1),(x-17,y+1)); H('10k',x-20,y+1); L('AMP_SD',x-20,y+1,'l'); V('100k',x-15,y+1); P('GND',x-15,y+4)
W((x-5,y+2),(x-7,y+2),(x-7,y+3)); V('100k',x-7,y+3,dnp=True,side='l'); P('GND',x-7,y+6)
P('+5V_SW',198,47); W((198,47),(204,47)); CG('10u/25V',198,47); CG('100n',204,47)
W((193,56),(196,56)); H('220R 2A',196,56); W((199,56),(217,56)); CG('1n',203,56); W((193,57),(194,57),(194,64),(196,64)); H('220R 2A',196,64); W((199,64),(212,64),(212,57),(217,57)); CG('1n',203,64)
J2('J5','LUIDSPREKER',219,56); W((215,56),(215,55)); L('SPK_P',215,55,'u'); W((215,57),(215,58)); L('SPK_N',215,58,'d')
T('Uitgang is een brug: geen van beide\nluidsprekerdraden aan GND leggen.\nVersterking 9 dB; met R20 erbij 15 dB.',206,70)
# ================= RGB
BOX(130,79,228,95,'11. RGB-leds'); y=88
S('74xGxx','74AHCT1G125','U14','74AHCT1G125',146,y,fp='Package_TO_SOT_SMD:SOT-23-5',lcsc='C7484',mpn='SN74AHCT1G125DBVR',rp=(147.5,y+2),vp=(147.5,y+2.8))
L('RGB_DATA',139,y,'l'); W((139,y),(140,y)); P('+5V_SW',144,y-4); P('GND',144,y+4); W((146,y-4),(149,y-4)); P('GND',149,y-4)
W((151,y),(153,y)); H('330',153,y); W((156,y),(160,y))
for i in range(4):
    X=163+11*i
    S('LED','WS2812B',f'D{20+i}','WS2812B-V6',X,y,lcsc='C52941391',mpn='WS2812B-B-V6',rp=(X+1.2,y+3),vp=(X+1.2,y+3.8)); P('+5V_SW',X,y-3); P('GND',X,y+3)
    if i<3: W((X+3,y),(X+8,y))
NC(199,y)
P('+5V_SW',205,84); W((205,84),(225,84)); W((205,87),(225,87)); P('GND',205,87)
for i in range(5): V('100n',205+5*i,84)
# ================= outputs
BOX(130,98,228,147,'12. Uitgangen en ingangen')
def DRV(x,y,ref,net):
    FET('N',ref,x,y); L(net,x-9,y,'l','input'); H('100',x-9,y); W((x-6,y),(x-2,y)); V('10k',x-4,y); P('GND',x-4,y+3)
x,y=149,112; DRV(x,y,'Q3','SIREN'); P('GND',x+1,y+2); W((x+1,y-2),(x+1,y-4),(x+9,y-4),(x+9,y-5),(x+10,y-5)); V('SS14',x+4,y-7); P('+12V',x+4,y-7); W((x+4,y-7),(x+9,y-7),(x+9,y-6),(x+10,y-6)); J2('J6','SIRENE 12V',x+12,y-6)
x=184; DRV(x,y,'Q4','BUZZER'); P('GND',x+1,y+2); W((x+1,y-2),(x+1,y-4),(x+9,y-4),(x+9,y-5)); V('SS14',x+4,y-7,side='l'); W((x+4,y-7),(x+9,y-7)); V('2R2',x+9,y-10); P('+5V',x+9,y-10)
S(PL,'MLT-8530','BZ1','MLT-8530',x+10,y-6,lcsc='C94599',mpn='MLT-8530',rp=(x+10,y-3.4),vp=(x+10,y-2.6),just='left')
# smoke
P('+3V3',216,102); V('4k7',216,102); W((216,105),(222,105)); J2('J7','ROOK (1=COM 2=NC)',224,106,mir='x',rp=(224,102.4),vp=(224,103.2)); W((219,105),(219,106)); L('ROOK_IN',219,106,'d'); W((222,106),(221,106),(221,108)); P('GND',221,108)
H('10k',212,105); W((215,105),(216,105)); W((212,105),(208,105)); CG('100n',210,105); L('ROOK',208,105,'l','output')
# PIR
W((201,115),(203,115)); P('+5V',201,115); H('100',203,115); W((206,115),(222,115)); W((215,115),(215,114)); L('PIR_5V',215,114,'u'); W((221,116),(221,116)); CG('100u/10V',209,115)
S('Connector_Generic','Conn_01x03','J8','HC-SR501',224,116,fp='Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical',rp=(224,112.6),vp=(224,118.6),just='center')
W((222,117),(221,117),(221,119)); P('GND',221,119); W((222,116),(219,116),(219,122)); H('1k',216,122); L('PIR_OUT',219,122,'d'); W((216,122),(210,122)); CG('100n',212,122); L('PIR',210,122,'l','output')
T('J8 (pinheader): 1=5V  2=OUT  3=GND,\nrecht tegenover de header van de PIR.',205,127)
# emergency light
x,y=152,139
FET('N','Q5',x,y); L('LED_WIT',x-14,y,'l','input'); H('1k',x-12,y); W((x-14,y),(x-12,y)); V('100k',x-13,y); P('GND',x-13,y+3); W((x-9,y),(x-2,y))
for k in range(3): V('XL-2835UWC-05',x+1,y-5-3*k,kup=False)
P('+12V',x+1,y-11); W((x+1,y+2),(x+1,y+3)); V('6R8',x+1,y+3); P('GND',x+1,y+6)
S('Transistor_BJT','BC847','Q6','BC847C',x-4,y+3,mir='y',lcsc='C8664',mpn='BC847C,215',rp=(x-6,y+2.6),vp=(x-6,y+3.4),just='right')
W((x-5,y+1),(x-5,y)); W((x-2,y+3),(x+1,y+3)); P('GND',x-5,y+5)
T('Noodlicht: vaste stroom ca. 95 mA,\nongeacht 12 of 13,8 V. Dimbaar met PWM.',x+7,y+3)
# IR tx
x=185; DRV(x,y,'Q7','IR_TX'); P('GND',x+1,y+2)
for c in (1,8):
    V('100/1206',x+c,y-14)
    for k in range(3): V('XL-2835IR-T202',x+c,y-5-3*k,kup=False)
W((x+1,y-14),(x+8,y-14)); W((x+1,y-2),(x+8,y-2)); P('+12V',x+1,y-14)
# IR rx
x,y=206,138
S('Interface_Optical','IRM-H6xxT','U15','IRM-H638T',x,y,lcsc='C91447',mpn='IRM-H638T/TR2',rp=(x-1,y-4.4),vp=(x-1,y-3.6)); W((x+4,y),(x+6,y)); L('IR_RX',x+6,y,'r','output'); P('GND',x+4,y+2)
P('+3V3',222,y-5); V('100',222,y-5); W((x+4,y-2),(222,y-2)); CG('4u7',222,y-2); FLAG(217,y-2)
# ================= 16 extra buffers
BOX(231,6,266,40,'16. Extra buffers'); EX[0]=True
for yy,xs,nn,v in((12,(234,242,250,258),'+5V_SW','10u/25V'),(19,(234,242,250),'+12V','10u/25V'),(26,(234,),'+5V','10u/25V'),(26,(242,),'+3V3','10u/25V'),(26,(250,),'+3V3_A','1u')):
    for xx in xs: P(nn,xx,yy); CG(v,xx,yy)
T('C78-C81 bij de RGB-leds, C82 bij de IR-leds,\nC83 bij de sirene, C84 bij het noodlicht,\nC85 bij de zoemer, C86 bij de sensoren,\nC87 bij de microfoon.',232,32.5); EX[0]=False
# ================= 17 boost accu -> 11,65 V
BOX(231,43,266,97,'17. Accu naar 11,65 V, met afschakeling'); EX[0]=True; ex.update(R=49,C=87,D=23,L=5); x,y=244.5,54
W((234,53),(241.5,53)); L('VBAT',234,53,'u'); FLAG(238,53); CG('22u/25V',234,53); W((241.5,55),(240.5,55)); L('BAT_EN',240.5,55,'d','input')
S('Regulator_Switching','MT3608','U17','MT3608',x,y,fp='Package_TO_SOT_SMD:SOT-23-6',lcsc='C84817',mpn='MT3608',rp=(x+.5,y+2.8),vp=(x+.5,y+3.6)); P('GND',x,y+3)
W((240.5,53),(240.5,49.5),(243,49.5)); H('4u7H',243,49.5); W((246,49.5),(248.5,49.5),(248.5,53)); W((247.5,53),(248.5,53)); H('SS34',248.5,53); W((251.5,53),(262.5,53)); L('UPS_OUT',262.5,53,'u')
W((247.5,55),(249,55),(249,56),(252.5,56)); V('100k',252.5,53); V('5k1',252.5,56); V('330',252.5,59); P('GND',252.5,62)
CG('22u/25V',258,53); W((234,66),(235,66)); L('VBAT',234,66,'u'); CG('22u/25V',235,66)
L('UPS_OUT',242,66,'u'); W((242,66),(255,66)); CG('22u/25V',243,66); CG('22u/25V',249,66); CG('100n',255,66); EX[0]=False
T('Rechtstreeks uit de 18650 (schakelaar van het shield op OFF).\nUitgang: 0,6 V x (1 + 100k / 5,43k) = 11,65 V, dus lager dan\nde netspanning.',231.8,71.5)
W((242,79),(251,79),(251,80)); L('UPS_OUT',242,79,'l','input'); V('100k',246,79,side='l') if False else None
EX[0]=True; ex['R']=54
P('+3V3',238.5,83); V('10k',238.5,83,side='l'); W((236,86),(243,86)); L('BAT_EN',236,86,'l','input'); V('100k',246,79,side='l'); V('22k',241,86,side='r'); P('GND',241,89); EX[0]=False
W((246,82),(248,82)); W((246,82),(246,84)); FET('P','Q13',250,82,'x'); FET('N','Q14',245,86); P('GND',246,88); W((251,84),(254,84)); L('UPS_ACCU',254,84,'r','output')
T('Accu leeg: de ESP32 trekt BAT_EN laag (GPIO10, open drain).\nU17 stopt en Q13 opent. Zakt de 3,3 V onder 2,93 V, dan houdt\nU18 (blok 18) BAT_EN laag tot er weer netspanning of USB is.\nBij een herstart van de ESP32 houdt R55 de accu ingeschakeld.',231.8,91.3)
# ================= 18 accubeveiliging
BOX(231,99,266,140,'18. Accu: zekering, ompoling, vergrendeling'); EX[0]=True
L('ACCU_PLUS',237,105,'l'); W((237,105),(239,105)); H('3AT',239,105); W((242,105),(252,105)); L('VBAT',252,105,'r','output'); V('10k',246,105); W((246,108),(246,110))
S('Transistor_FET','AO3400A','Q15','AO3400A',246,112,rot=270,fp='Package_TO_SOT_SMD:SOT-23',lcsc='C20917',mpn='AO3400A',rp=(246,114.3),vp=(246,115.1),just='center')
P('GND',244,113); W((248,113),(250,113)); L('ACCU_MIN',250,113,'r')
T('Q15 geleidt enkel als de accu juist aangesloten is.\nOmgekeerd: gate op 0 V, interne diode spert.\nF4 beschermt tegen een fout op de print.',232,117.5)
P('+3V3',245,124); P('GND',245,132); L('BAT_EN',249,128,'r','output'); S(PL,'TLV803S','U18','TLV803S (2,93 V)',246,128,lcsc='C132016',mpn='TLV803SDBZR',fp='Package_TO_SOT_SMD:SOT-23',rp=(248.4,130.2),vp=(248.4,131)); CG('100n',238,125); P('+3V3',238,125)
T('U18 trekt BAT_EN laag zodra de 3,3 V onder 2,93 V zakt, en\nnog 200 ms nadat ze terug is. De ESP32 laat zijn pin pas los\nrond 2,44 V: de accu kan dan niet meer vanzelf inschakelen.',232,133.8)
EX[0]=False
# ----- junctions
def on(p,w):
    (ax,ay),(bx,by)=w
    return (ax==bx==p[0] and min(ay,by)<p[1]<max(ay,by)) or (ay==by==p[1] and min(ax,bx)<p[0]<max(ax,bx))
wires=[((round(a[0],3),round(a[1],3)),(round(b[0],3),round(b[1],3))) for a,b in dict.fromkeys(wires)]
cand={p for w in wires for p in w}|set(pinpts)
for p in sorted(cand):
    c=sum(p in w for w in wires)+pinpts.count(p)+2*sum(on(p,w) for w in wires)
    if c>=3: body.append(['junction',['at',g(p[0]),g(p[1])],['diameter','0'],['color','0','0','0','0'],U()])
for a,b in wires: body.append(['wire',['pts',['xy',g(a[0]),g(a[1])],['xy',g(b[0]),g(b[1])]],['stroke',['width','0'],['type','default']],U()])
sch=['kicad_sch',['version','20260306'],['generator',Q('eeschema')],['generator_version',Q('10.0')],['uuid',root],['paper',Q('User'),'690','420'],
 ['title_block',['title',Q('Ceiling node v4')],['date',Q('2026-12-30')],['rev',Q('4.8')],['comment','1',Q('ESP32-S3, 13,8 V, UPS met 18650, assemblage door JLCPCB')]],libs]+body+[['sheet_instances',['path',Q('/'),['page',Q('1')]]],['embedded_fonts','no']]
open(f'{O}/{N}.kicad_sch','w').write(dump(sch)+'\n')
for s in own: 
    pass
open(f'{O}/{N}.kicad_sym','w').write(dump(['kicad_symbol_lib',['version','20251024'],['generator',Q('kicad_symbol_editor')],['generator_version',Q('10.0')]]+own)+'\n')
open(O+'/sym-lib-table','w').write(f'(sym_lib_table\n\t(version 7)\n\t(lib (name "{N}")(type "KiCad")(uri "${{KIPRJMOD}}/{N}.kicad_sym")(options "")(descr ""))\n)\n')
open(O+'/fp-lib-table','w').write(f'(fp_lib_table\n\t(version 7)\n\t(lib (name "{N}")(type "KiCad")(uri "${{KIPRJMOD}}/{N}.pretty")(options "")(descr ""))\n)\n')
pads=''.join(f'\t(pad "{n}" smd rect (at {x} {y}) (size 2.3 2.3) (layers "F.Cu" "F.Mask" "F.Paste"))\n' for n,x,y in(('1',-3.55,-3.55),('2',-3.55,3.55),('MP',3.55,-3.55),('MP',3.55,3.55)))
ln=lambda a,b,l,w:f'\t(fp_rect (start {-a} {-b}) (end {a} {b}) (stroke (width {w}) (type solid)) (fill no) (layer "{l}"))\n'
open(f'{O}/{N}.pretty/MLT-8530.kicad_mod','w').write('(footprint "MLT-8530"\n\t(version 20241229)\n\t(generator "pcbnew")\n\t(layer "F.Cu")\n\t(descr "Huaneng MLT-8530 buzzer, land pattern from datasheet 5.2; sound port at +X side")\n\t(property "Reference" "REF**" (at 0 -5.8 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))\n\t(property "Value" "MLT-8530" (at 0 5.8 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))\n\t(attr smd)\n'+ln(4.25,4.25,'F.Fab',.1)+ln(4.95,4.95,'F.CrtYd',.05)+'\t(fp_circle (center -5.4 -3.5) (end -5.25 -3.5) (stroke (width 0.2) (type solid)) (fill no) (layer "F.SilkS"))\n'+pads+')\n')

def fpw(name,descr,attr,items,model=''):
    open(f'{O}/{N}.pretty/{name}.kicad_mod','w').write(f'(footprint "{name}"\n\t(version 20241229)\n\t(generator "pcbnew")\n\t(layer "F.Cu")\n\t(descr "{descr}")\n\t(attr {attr})\n'+items+model+')\n')
def txt(yr,yv,name): return f'\t(property "Reference" "REF**" (at 0 {yr} 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))\n\t(property "Value" "{name}" (at 0 {yv} 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))\n'
def rect(x1,y1,x2,y2,l,w): return f'\t(fp_rect (start {x1} {y1}) (end {x2} {y2}) (stroke (width {w}) (type solid)) (fill no) (layer "{l}"))\n'
for n in (2,):
    nm=f'KF350-3.5-{n}P'; w=3.5*n/2
    it=txt(-4.6,4.6,nm)+rect(-w,-3.5,w,3.4,'F.Fab',.1)+rect(-w-.05,-3.55,w+.05,3.45,'F.SilkS',.12)+rect(-w-.6,-3.8,w+.6,3.7,'F.CrtYd',.05)
    for i in range(n): it+=f'\t(pad "{i+1}" thru_hole {"rect" if i==0 else "circle"} (at {3.5*(i-(n-1)/2)} 0) (size 2 2) (drill 1.1) (layers "*.Cu" "*.Mask"))\n'
    off=-3.5*(n-1)/2
    md=f'\t(model "${{KICAD10_3DMODEL_DIR}}/TerminalBlock_Phoenix.3dshapes/TerminalBlock_Phoenix_PT-1,5-{n}-3.5-H_1x0{n}_P3.50mm_Horizontal.step" (offset (xyz {off} 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))\n'
    fpw(nm,'Kefa KF350 screw terminal 3.5mm, body 6.9mm deep, 8.8mm high, drawing 2021-03-13; wire entry at +Y','through_hole',it,md)
it=txt(-2.3,2.3,'LED_2835_IR')+rect(-1.75,-1.4,1.75,1.4,'F.Fab',.1)+rect(-2.1,-1.65,2.1,1.65,'F.CrtYd',.05)+'\t(fp_line (start -2.15 -1.3) (end -2.15 1.3) (stroke (width 0.15) (type solid)) (layer "F.SilkS"))\n\t(pad "1" smd rect (at -1.35 0) (size 1.0 2.3) (layers "F.Cu" "F.Mask" "F.Paste"))\n\t(pad "2" smd rect (at 0.8 0) (size 2.1 2.3) (layers "F.Cu" "F.Mask" "F.Paste"))\n'
fpw('LED_2835_IR','XINGLIGHT XL-2835IR-T202, 1=cathode (small pad) 2=anode (large pad), land pattern per datasheet p.8','smd',it,'')
# microfoon: massaring volgens tekening DM00231908, onderbroken waar de 4 sporen buiten moeten
pd=lambda n,x,y,w,h,l='"F.Cu" "F.Mask" "F.Paste"':f'\t(pad "{n}" smd rect (at {x} {y}) (size {w} {h}) (layers {l}))\n'
it=txt(-2.9,2.9,'MP34DT05-A')+rect(-1.5,-2,1.5,2,'F.Fab',.1)+rect(-1.75,-2.25,1.75,2.25,'F.CrtYd',.05)+'\t(fp_circle (center -1.95 -1.9) (end -1.8 -1.9) (stroke (width 0.2) (type solid)) (fill no) (layer "F.SilkS"))\n'
for n,x,y in(('1',-.425,-.675),('2',-.425,.675),('3',.425,.675),('4',.425,-.675)): it+=pd(n,x,y,.45,.95)
for s_ in(-1,1): it+=pd('5',0,s_*1.725,2.8,.35)+pd('5',s_*1.225,0,.35,.6)
for sx_ in(-1,1):
    for sy_ in(-1,1): it+=pd('5',sx_*1.225,sy_*1.4,.35,.4)
fpw('MP34DT05-A','ST MP34DT05-A top-port PDM microphone, HCLGA-4LD 3x4x1mm, ground ring opened for the 4 signal tracks','smd',it,'\t(model "${KIPRJMOD}/3d/mic.wrl" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))\n')
# elco 6,3x7,7 met soldeervlakken van 5 x 2,2 mm voor handsolderen (KiCad-versie: 3,5 x 1,6)
import re as _re
e_=open('/usr/share/kicad/footprints/Capacitor_SMD.pretty/CP_Elec_6.3x7.7.kicad_mod').read().replace('CP_Elec_6.3x7.7"','CP_Elec_6.3x7.7_HandSolder"')
e_=e_.replace('(at -2.7 0)','(at -3.45 0)').replace('(at 2.7 0)','(at 3.45 0)').replace('(size 3.5 1.6)','(size 5 2.2)')
assert e_.count('(size 5 2.2)')==2 and '(at -3.45 0)' in e_
i_=0; q_=''
while True: # courtyard en opdruk vervangen
    k_=e_.find('\n\t(fp_',i_)
    if k_<0: q_+=e_[i_:]; break
    d_=0; m_=k_+2
    while True:
        c_=e_[m_]; d_+=(c_=='(')-(c_==')'); m_+=1
        if d_==0: break
    bl_=e_[k_:m_]; q_+=e_[i_:k_]; i_=m_
    if 'F.CrtYd' not in bl_: q_+=bl_
q_=q_.rstrip()[:-1]+rect(-6.2,-3.6,6.2,3.6,'F.CrtYd',.05)+')\n'
q_=_re.sub(r'(\((?:start|end) -?3\.41 -?)1\.\d+\)',r'\g<1>1.5)',q_) #SILKFIX
open(f'{O}/{N}.pretty/CP_Elec_6.3x7.7_HandSolder.kicad_mod','w').write(q_)
if not os.path.exists(f'{O}/{N}.kicad_pro'): open(f'{O}/{N}.kicad_pro','w').write(json.dumps({"meta":{"filename":N+".kicad_pro","version":3},"schematic":{},"board":{}},indent=2))

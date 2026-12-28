import numpy as np
from shapely.geometry import Polygon,Point,LineString,box as sbox
from shapely.ops import unary_union
import pcbnew,math,xml.etree.ElementTree as ET,sys
N='ceiling-node-v4'; O='/tmp/claude-1000/s/099863721060/scratchpad/E/'+N; OX,OY=150,120
mm=lambda v:int(round(v*1e6)); VP=lambda x,y:pcbnew.VECTOR2I(mm(x+OX),mm(y+OY))
b=pcbnew.CreateEmptyBoard(); b.SetCopperLayerCount(4); b.SetFileName(f'{O}/{N}.kicad_pcb')
ds=b.GetDesignSettings(); ds.m_CopperEdgeClearance=mm(.4); ds.m_MinThroughDrill=mm(.2)
r=ET.parse('/tmp/claude-1000/s/099863721060/scratchpad/n4.xml').getroot()
netof={}; nets={}
for n in r.iter('net'):
    nm=n.get('name'); ni=pcbnew.NETINFO_ITEM(b,nm); b.Add(ni); nets[nm]=ni
    for x in n.findall('node'): netof[x.get('ref'),x.get('pin')]=nm
FP={}
for c in r.iter('comp'):
    ref=c.get('ref'); f=c.findtext('footprint')
    if not f or ':' not in f: continue
    l,nm=f.split(':'); lib=f'{O}/{l}.pretty' if l==N else f'/usr/share/kicad/footprints/{l}.pretty'
    fp=pcbnew.FootprintLoad(lib,nm); fp.SetFPID(pcbnew.LIB_ID(l,nm)); fp.SetReference(ref); fp.SetValue(c.findtext('value'))
    ts=c.findtext('tstamps') or (c.find('tstamps').text); fp.SetPath(pcbnew.KIID_PATH('/'+ts.split()[0]))
    for p in c.findall('property'):
        if p.get('name')=='dnp': fp.SetDNP(True)
        if p.get('name') in('LCSC','MPN'):
            fp.SetField(p.get('name'),p.get('value')); [q.SetVisible(False) for q in fp.GetFields() if q.GetName()==p.get('name')]
    for p in fp.Pads():
        k=netof.get((ref,p.GetNumber()))
        if k: p.SetNet(nets[k])
    b.Add(fp); FP[ref]=fp
def shape(layer,w=.1): s=pcbnew.PCB_SHAPE(b); s.SetLayer(layer); s.SetWidth(mm(w)); return s
def circ(x,y,rad,layer,w=.1): s=shape(layer,w); s.SetShape(pcbnew.SHAPE_T_CIRCLE); s.SetCenter(VP(x,y)); s.SetEnd(VP(x+rad,y)); b.Add(s)
def line(p,q,layer,w=.1): s=shape(layer,w); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(VP(*p)); s.SetEnd(VP(*q)); b.Add(s)
def arc(a,m,e,layer): s=shape(layer); s.SetShape(pcbnew.SHAPE_T_ARC); s.SetArcGeometry(VP(*a),VP(*m),VP(*e)); b.Add(s)
def text(t,x,y,layer,sz=1.2,rot=0):
    s=pcbnew.PCB_TEXT(b); s.SetText(t); s.SetPosition(VP(x,y)); s.SetLayer(layer); s.SetTextSize(pcbnew.VECTOR2I(mm(sz),mm(sz))); s.SetTextThickness(mm(sz*.14)); s.SetTextAngleDegrees(rot)
    if layer in(pcbnew.B_SilkS,pcbnew.B_Fab): s.SetMirrored(True)
    b.Add(s)
E_=pcbnew.Edge_Cuts; pol=lambda R,a:(R*math.cos(math.radians(a)),R*math.sin(math.radians(a)))
circ(0,0,50,E_); PIR=11.75; circ(0,0,PIR,E_)
# openingen voor de sirene: zo groot als de klemmen, de PIR-module en het gat van 70 mm toelaten
def rnd(g,q): return g.buffer(-q,32).buffer(q,32)
OPEN=[rnd(Point(0,0).buffer(32.3,256).intersection(sbox(*((16.9,-12.3,40,12.3) if s_>0 else (-40,-12.3,-16.9,12.3)))),2.0) for s_ in(1,-1)]
# thermisch eiland voor SHT40 en SPA06: 2 freessleuven, verbinding via een lange smalle arm
SL_A=LineString([(42.3,-22.75),(36.65,-22.75),(36.65,-13.45),(43.6,-13.45)]).buffer(.75,16)
SL_B=LineString([(47.0,-9.75),(38.5,-9.75)]).buffer(.75,16)
ISL=Polygon([(36.6,-22.8),(43.5,-22.8),(49,-15),(49,-9.7),(36.6,-9.7)])
def poly(g):
    c=list(g.simplify(.004).exterior.coords)
    for p_,q_ in zip(c,c[1:]):
        if math.hypot(p_[0]-q_[0],p_[1]-q_[1])>1e-4: line(p_,q_,E_)
[poly(g) for g in OPEN+[SL_A,SL_B]]
print('opening per kant mm2',round(OPEN[0].area),' vroeger 114')
# mechanical drawings
for x1,y1,x2,y2,la in((-16,-12,16,12,pcbnew.B_Fab),):
    for p,q in(((x1,y1),(x2,y1)),((x2,y1),(x2,y2)),((x2,y2),(x1,y2)),((x1,y2),(x1,y1))): line(p,q,la,.15)
circ(0,0,35,pcbnew.Cmts_User,.15); circ(0,0,33,pcbnew.Cmts_User,.15); circ(0,0,26,pcbnew.Cmts_User,.15)
# ---- placement engine
placed=[]  # (side set, x1,y1,x2,y2)
def rel(fp,rot,back):
    "courtyard box relative to origin, and pad positions"
    q=fp.Duplicate(False).Cast() if False else pcbnew.Cast_to_FOOTPRINT(fp.Duplicate(False)) if hasattr(pcbnew,'Cast_to_FOOTPRINT') else fp
    return q
def setpos(fp,x,y,rot,back):
    if back!=fp.IsFlipped(): fp.Flip(fp.GetPosition(),pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    fp.SetOrientationDegrees(rot); fp.SetPosition(VP(x,y))
def box(fp):
    fp.BuildCourtyardCaches(); c=fp.GetCourtyard(pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd)
    bb=c.BBox() if c.OutlineCount() else fp.GetBoundingBox(False)
    return (bb.GetLeft()/1e6-OX,bb.GetTop()/1e6-OY,bb.GetRight()/1e6-OX,bb.GetBottom()/1e6-OY)
Q_=.1; NQ=1010; qi=lambda v:int(math.floor((v+50.5)/Q_+1e-6))
gx=(np.arange(NQ)+.5)*Q_-50.5; GX,GY=np.meshgrid(gx,gx); GR=np.hypot(GX,GY)
import shapely
def blk_(g): return shapely.contains_xy(g,GX,GY)
OCC={False:(GR>48.95)|(GR<PIR+.5)|blk_(unary_union([g.buffer(1.0) for g in OPEN+[SL_A,SL_B]]+[ISL]))|((GY<-41.2)&(abs(GX)<24.1)),
     True:(GR>33)|((abs(GX)<16.4)&(abs(GY)<12.4))|blk_(unary_union([g.buffer(.3) for g in OPEN]))}
for sx in(-1,1):
    for sy in(-1,1): OCC[False]|=(abs(GX-sx*25.7)<4.2)&(abs(GY-sy*13.7)<1.9); OCC[True]|=(abs(GX-sx*27.4)<3.5)&(abs(GY-sy*14)<2)
def put(bk,x1,y1,x2,y2): OCC[bk][max(0,qi(y1)):qi(y2-1e-4)+1,max(0,qi(x1)):qi(x2-1e-4)+1]=True
def register(fp):
    bk=fp.IsFlipped(); q=(-10.2,-48.6,10.2,-21.9) if fp.GetReference()=='U7' else box(fp); put(bk,*q)
    for p in fp.Pads():
        if p.GetDrillSize().x>0:
            c=p.GetPosition(); hand=fp.GetReference()[0]=='J' and fp.GetReference()!='J4'
            s=max(p.GetSize().x,p.GetSize().y,p.GetDrillSize().x)/2e6+(.8 if hand else .25); put(not bk,c.x/1e6-OX-s,c.y/1e6-OY-s,c.x/1e6-OX+s,c.y/1e6-OY+s)
def rdist(bx,cx,cy):
    dx=max(bx[0]-cx,0,cx-bx[2]); dy=max(bx[1]-cy,0,cy-bx[3]); return math.hypot(dx,dy)
def ok(bx,bk,g=0): return not OCC[bk][qi(bx[1]+.05):qi(bx[3]-.05)+1,qi(bx[0]+.05):qi(bx[2]-.05)+1].any()
done=set()
def fix(ref,x,y,rot=0,back=False,chk=True):
    fp=FP[ref]; setpos(fp,x,y,rot,back)
    if chk and not ok(box(fp),back): print('CONFLICT vast',ref,[round(v,1) for v in box(fp)])
    register(fp); done.add(ref)
RAIL={'GND','+3V3','+5V','+12V','+12V_IN','+5V_SW','+3V3_A','+5V_UPS','I2C_SDA','I2C_SCL'}
def padpos(ref,num=None,net=None):
    return [(p.GetPosition().x/1e6-OX,p.GetPosition().y/1e6-OY) for p in FP[ref].Pads() if (num and p.GetNumber()==num) or (net and p.GetNetname()==net)]
def auto(ref,side,anchor=None,rng=45):
    fp=FP[ref]; tg=[]  # list of (padnumber, [targets])
    pn={p.GetNumber():p.GetNetname() for p in fp.Pads()}
    if anchor:
        r2,num=anchor; pp=padpos(r2,num); net=netof.get((r2,num)); k=[a for a,v in pn.items() if v==net]
        tg.append((k[0] if k else None,pp,3))
    for a,v in pn.items():
        if v and v not in RAIL:
            t=[q for d in done for q in padpos(d,net=v)]
            if t: tg.append((a,t,1))
    if not tg: raise SystemExit('geen anker '+ref)
    best=None; bk=side=='B'; I=np.zeros((NQ+1,NQ+1),np.int32); I[1:,1:]=OCC[bk].cumsum(0).cumsum(1)
    st=np.arange(-485,486,2)*.1; X,Y=np.meshgrid(st,st)
    for rot in(0,90,180,270):
        setpos(fp,0,0,rot,bk); B=box(fp); P={p.GetNumber():(p.GetPosition().x/1e6-OX,p.GetPosition().y/1e6-OY) for p in fp.Pads()}
        f=lambda v,e:np.clip(np.floor((v+50.5+e)/Q_).astype(int),0,NQ)
        x1,x2,y1,y2=f(X+B[0]-GAP/2,.02),f(X+B[2]+GAP/2,-.02)+1,f(Y+B[1]-GAP/2,.02),f(Y+B[3]+GAP/2,-.02)+1
        x2=np.minimum(x2,NQ); y2=np.minimum(y2,NQ)
        free=(I[y2,x2]-I[y1,x2]-I[y2,x1]+I[y1,x1])==0
        C=np.zeros_like(X)
        for a,T,w in tg:
            px,py=P.get(a,(0,0)); C=C+w*np.min([np.hypot(X+px-t[0],Y+py-t[1]) for t in T],axis=0)
        C=np.where(free,C,1e9); k=C.argmin()
        if C.flat[k]<1e8 and (best is None or C.flat[k]<best[0]-1e-6): best=(C.flat[k],float(X.flat[k]),float(Y.flat[k]),rot,bk)
    if not best: print('GEEN PLAATS',ref); return
    setpos(fp,*best[1:]); register(fp); done.add(ref); far.append((round(best[0],1),ref))
GAP=.3
far=[]
# ================= fixed parts, front (room side)
fix('U7',0,-35.5,0,chk=False)
fix('J4',0,46.6,0,chk=False)
fix('SW2',-12.5,41.6); fix('SW1',12.5,41.6)
for rf,x,y in(('D20',29,-29),('D21',29,29),('D22',-29,29),('D23',-29,-29)): fix(rf,x,y,0)
fix('D6',-19.5,33.6); fix('D7',0,33.6); fix('D8',19.5,33.6)
for rf,a in(('D9',0),('D12',60),('D10',120),('D13',180),('D11',240),('D14',300)): fix(rf,*[round(v,2) for v in pol(45.4,a)],rot=90-a)
fix('D15',0,-13.9,0); fix('J10',14,-39.1,0)
for bx in((-10,12.3,10,15.4),(-15.4,37.0,-9.6,38.6),(9.6,37.0,15.4,38.6)): put(False,*bx)
fix('U11',38.9,0,0); fix('BZ1',-38.9,0,180)
fix('U8',42.7,-19.6,0,chk=False); fix('C28',39.4,-20.7,180,chk=False); fix('U9',39.4,-17.5,90,chk=False); fix('C29',42.2,-16.3,90,chk=False); fix('C30',44.1,-16.3,90,chk=False)
fix('U10',32.9,-17.4,0); fix('U15',-38.4,-12.6,0); fix('U12',-37.4,-20.4,0)
for x,y in((29,-29),(29,29),(-29,29),(-29,-29)): put(False,x-4.7,y-2.4,x-3.4,y-.8)
# ================= achterkant: enkel klemmen (THT) en 2 elco's, zelf te solderen
wA=17.1
def row(refs,x,y,rot):
    for rf in refs:
        w=11.7 if rf in('J8','J9') else 8.2; fix(rf,x+w/2,y,rot,True); x+=w+.1
BOT=('J8','J6','J7','J1','J2'); TOP=('J3','J9','J5')
row(BOT,-22.45,wA,180); row(TOP,-14.15,-wA,0)
fix('C1',18.6,-18.8,90,True,chk=False); fix('C4',-18.6,-18.8,90,True,chk=False)
# ================= voorkant: voeding
fix('L3',-21.2,-20.4,180); fix('C18',-17.15,-17.35,180); fix('U4',-16.2,-20.4,180); fix('L2',22.0,-19.9); fix('U3',16.2,-19.9)
fix('F1',8.1,21.4); fix('F2',14.5,21.4); fix('F3',20.9,21.4)
fix('D1',8.7,26.2); fix('L5',18.4,27.4); fix('L4',37.0,23.9,180)
for k,q in enumerate(('Q9','Q10','Q11','Q12')): fix(q,27.0+4.3*k,18.0,0)
fix('L1',-8.0,27.6); fix('U2',-14.4,27.6); fix('D4',-8.0,21.4)
TPN={3:'GND',4:'GND',5:'VBR',6:'VIN',7:'12V',8:'5V',9:'3V3',10:'3V3A',11:'5VSW',12:'5VUPS',13:'UPS',14:'ADC12',15:'ADCB',16:'SDA',17:'SCL',18:'PIR',19:'ROOK',20:'SIR',21:'BUZ',22:'IRTX',23:'IRRX',24:'WIT',25:'RGB',26:'5VEN',1:'TXD',2:'RXD'}
order=[3,5,6,7,8,9,10,11,12,13,14,15,1,2, 4,16,17,19,18,20,21,24,23,22,25,26]
def okk(*a): return True
for k,n in enumerate(order):
    x,y=((k-6.5)*4.5,36.2) if k<14 else ((k-19.5)*4.0,40.4); rf=f'TP{n}'; setpos(FP[rf],-x,y,0,True); register(FP[rf]); done.add(rf); FP[rf].SetExcludedFromPosFiles(True)
# ================= automatisch, alles op de voorkant
def A(refs,*an): [auto(q,'F',an if an else None) for q in refs.split()]
for q,g in(('Q9','R39 R40'),('Q10','R41 R42'),('Q11','R43 R44'),('Q12','R45 R46')): A(g,q,'1')
A('C8','U2','6');A('C13','U3','6');
A('C6','U2','3');A('C11','U3','3');A('C16','U4','3');A('C9','L1','2');A('C14','L2','2');A('C19','L3','2')
A('C7','U2','3');A('C12','U3','3');A('C17','U4','3');A('C10','L1','2');A('C15','L2','2');A('C20','L3','2')
A('C56','U2','3');A('C57','U3','3');A('C58','U4','3');A('C63','L2','2');A('C66','L3','2')
A('Q3','J6','2');A('C83 C60 C62','J6','1')
A('D16 C74','J7','2');A('D17 C75','J8','2');A('C77 C76','J8','1');A('C47','J8','1');A('R29')
A('D18','J5','1');A('D19','J5','2');A('C71 C70 FB3','J9','1');A('C69 C68','J3','1')
A('C51 C50','L5','1');A('C54 C53 C52','L4','1');A('C55','L4','2')
A('Q8 R49','D15','1');A('R47 R48','Q8','1')
A('C67 C26','U7','2');A('C27','U7','3')
A('U13','J5','1');A('C38 C37','U13','7');A('FB1 FB2 C39 C40');A('R18 R19 R20')
A('Q1','J9','1');A('Q2 R7 R5 R6 U1');A('R3 R4 C3');A('C59','Q1','2')
A('C25','U7','2');A('R13 C72','U7','3');A('C73','U7','27');A('R14')
A('U6','J4','B6');A('R11 R12');A('D3','J4','B4')
A('C32 C33','U11','7');A('C31','U10','1');A('C86','U10','1');A('U16','C33','1');A('C34 C64','U16','1');A('C35','U16','5');A('R15','U10','6');A('R16','U10','4')
A('C49','U15','4');A('R38')
A('C36 C87','U12','1');A('R17','U12','4')
A('U14','D20','4');A('R21');A('C41','U14','5')
for c,d in(('C42 C78','D20'),('C43 C79','D21'),('C44 C80','D22'),('C45 C81','D23')): A(c,d,'1')
A('U5','L2','2');A('C21','U5','1');A('C22');A('C23','U5','6');A('R10');A('C24','U5','6')
A('Q4','BZ1','2');A('D5');A('R26');A('C85 C65','R26','1');A('R25 R24')
A('Q5','D6','1');A('R33 Q6 R31 R32');A('C84','D8','2')
A('Q7','D9','1');A('R34 R35 R36 R37');A('C82 C61','R36','1')
A('R23 R22');A('R1','L4','2');A('R2 C2')
A('R8 R9 C5');A('R27 R28 C46');A('R30 C48');A('D2','L4','2')
print('niet geplaatst:',sorted(set(FP)-done)); print('verste:',sorted(far)[-12:])
# ---- labels
for rf,f in FP.items():
    f.Value().SetVisible(False); t=f.Reference(); t.SetTextSize(pcbnew.VECTOR2I(mm(.8),mm(.8))); t.SetTextThickness(mm(.12))
    if (rf[0] in 'RC' and rf not in('C1','C4')) or rf[:2]=='FB' or rf[0]=='J' or rf in('SW1','SW2','D15'): t.SetVisible(False)
LB={'J1':('+','-'),'J2':('+','-'),'J7':('COM','NC'),'J8':('5V','OUT','GND'),'J9':('OUT+','OUT-','BAT+'),'J3':('5V+','5V-'),'J6':('+','-'),'J5':('SPK','SPK')}
NM={'J1':'13,8V','J2':'13,8V','J7':'ROOK','J8':'PIR','J9':'UPS UIT','J3':'UPS IN','J6':'SIRENE','J5':'LUIDSPR.'}
for rf,l in LB.items():
    sg=1 if rf in BOT else -1; xs=[]
    for i,t in enumerate(l):
        x,y=padpos(rf,str(i+1))[0]; xs.append(x); text(t,x,sg*22.1,pcbnew.B_SilkS,.8)
    text(NM[rf],sum(xs)/len(xs),sg*23.8,pcbnew.B_SilkS,.8 if rf=='J5' else 1.0)
[text(t,10.6,-39.1+2.54*i-(1.15 if i==6 else 0),pcbnew.B_SilkS,.8) for i,t in enumerate(('GND','5V','3V3','IO39','IO40','IO41','IO42'))]
for k,n in enumerate(order):
    x,y=((k-6.5)*4.5,36.2) if k<14 else ((k-19.5)*4.0,40.4); text(TPN[n],-x,y+1.65,pcbnew.B_SilkS,.8)
text('BOOT',-12.5,37.8,pcbnew.F_SilkS,1); text('RESET',12.5,37.8,pcbnew.F_SilkS,1)
text('ceiling-node v4',0,13.2,pcbnew.F_SilkS,1.1); text('David Steeman 2027',0,14.9,pcbnew.F_SilkS,1.1)
# ---- reference labels: free spot next to the part
def bbx(q): return (q.GetLeft()/1e6-OX,q.GetTop()/1e6-OY,q.GetRight()/1e6-OX,q.GetBottom()/1e6-OY)
obs={False:[],True:[]}
for rf,f in FP.items():
    if rf[:2]!='TP':
        g=box(f) if rf!='U7' else (-9.2,-48.4,9.2,-22); m=.2 if rf!='J4' else 0
        obs[f.IsFlipped()].append((g[0]+m,g[1]+m,g[2]-m,g[3]-m))
    for p in f.Pads():
        q=bbx(p.GetBoundingBox()); q=(q[0]-.12,q[1]-.12,q[2]+.12,q[3]+.12)
        for bk in(False,True):
            if p.GetDrillSize().x>0 or p.IsOnLayer(pcbnew.B_Cu if bk else pcbnew.F_Cu): obs[bk].append(q)
    for g in f.GraphicalItems():
        if g.GetLayer()in(pcbnew.F_SilkS,pcbnew.B_SilkS) and rf!='U7': obs[g.GetLayer()==pcbnew.B_SilkS].append(bbx(g.GetBoundingBox())) if g.GetBoundingBox().GetWidth()<4e6 or g.GetBoundingBox().GetHeight()<.4e6 else None
for d in b.GetDrawings():
    if d.GetClass()=='PCB_TEXT' and d.GetLayer()in(pcbnew.F_SilkS,pcbnew.B_SilkS): obs[d.GetLayer()==pcbnew.B_SilkS].append(bbx(d.GetBoundingBox()))
def freeT(q,bk):
    if max(math.hypot(x,y) for x in(q[0],q[2]) for y in(q[1],q[3]))>49.3 or rdist(q,0,0)<PIR+.4: return False
    if bk and q[0]<16 and q[2]>-16 and q[1]<12 and q[3]>-12: return False
    if not bk and any(sbox(*q).distance(z_)<.3 for z_ in [SL_A,SL_B]): return False
    if any(sbox(*q).distance(z_)<.4 for z_ in OPEN): return False
    return not any(q[0]<o[2] and q[2]>o[0] and q[1]<o[3] and q[3]>o[1] for o in obs[bk])
hid=[]
for rf,f in FP.items():
    t=f.Reference()
    if not t.IsVisible() or rf[:2]=='TP': t.SetVisible(False); continue
    bk=f.IsFlipped(); B=box(f) if rf!='U7' else (-9.2,-48.4,9.2,-22); cx,cy=(B[0]+B[2])/2,(B[1]+B[3])/2; best=None
    for rot in(0,90):
        t.SetTextAngleDegrees(rot); t.SetPosition(VP(0,0)); q=bbx(t.GetBoundingBox()); w,h=(q[2]-q[0]),(q[3]-q[1]); ox,oy=(q[0]+q[2])/2,(q[1]+q[3])/2
        for gap in(0,.3,.7,1.2,1.8,2.5,3.5,4.5):
            for u in range(-6,7):
                for x,y in((cx+u*.4,B[1]-h/2-gap),(cx+u*.4,B[3]+h/2+gap),(B[0]-w/2-gap,cy+u*.4),(B[2]+w/2+gap,cy+u*.4)):
                    c=gap*3+abs(u)*.4+(.6 if rot else 0)
                    if best and c>=best[0]: continue
                    if freeT((x-w/2,y-h/2,x+w/2,y+h/2),bk): best=(c,x-ox,y-oy,rot,(x-w/2,y-h/2,x+w/2,y+h/2))
    if best: t.SetKeepUpright(False); t.SetTextAngleDegrees(best[3]); t.SetPosition(VP(best[1],best[2])); obs[bk].append(best[4])
    else: t.SetVisible(False); hid.append(rf)
for rf,x,y in(('U9',39.4,-15.2),('U8',42.8,-18.05),('U10',32.9,-15.65),('L3',-25.4,-20.4)):
    t=FP[rf].Reference(); t.SetTextAngleDegrees(0); t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); t.SetPosition(VP(x,y))
print('labels zonder plaats:',hid)
import os
os.makedirs(O+'/3d',exist_ok=True)
def wrl(name,parts):
    o='#VRML V2.0 utf8\n'
    for (cx,cy,cz),dim,col in parts:
        g=f'Box {{ size {dim[0]/2.54} {dim[1]/2.54} {dim[2]/2.54} }}' if len(dim)==3 else f'Sphere {{ radius {dim[0]/2.54} }}'
        o+=f'Transform {{ translation {cx/2.54} {cy/2.54} {cz/2.54} children [ Shape {{ appearance Appearance {{ material Material {{ diffuseColor {col} ambientIntensity 0.2 specularColor 0 0 0 }} }} geometry {g} }} ] }}\n'
    open(f'{O}/3d/{name}.wrl','w').write(o)
def addmodel(fp,name):
    fp.Models().clear(); m=pcbnew.FP_3DMODEL(); m.m_Filename='${KIPRJMOD}/3d/'+name+'.wrl'; fp.Models().push_back(m)
blk='.15 .15 .15'; sil='.5 .5 .53'; wit='.8 .8 .72'
B3={'buzzer':(('BZ1',),8.5,8.5,3,blk,0,0),'usb':(('J4',),8.94,7.3,3.2,sil,0,0),'knop':(('SW1','SW2'),5.1,5.1,1.5,sil,0,0),'led2835':(('D6','D7','D8'),3.5,2.8,.7,wit,0,0),'sht40':(('U8',),1.5,1.5,.54,blk,0,0),'irm':(('U15',),0,0,3,blk,0,0),'ltr303':(('U10',),2,2,.7,wit,0,0)}
for nm,(refs,w,h,z,col,_a,_b) in B3.items():
    f=FP[refs[0]].Duplicate(False); f=FP[refs[0]]; r0=f.GetOrientationDegrees(); f.SetOrientationDegrees(0); p0=f.GetPosition()
    bb=None
    for g in f.GraphicalItems():
        if g.GetLayer()==pcbnew.F_Fab and g.GetClass()=='PCB_SHAPE':
            q=g.GetBoundingBox()
            if bb is None: bb=pcbnew.BOX2I(q.GetPosition(),q.GetSize())
            else: bb.Merge(q)
    cx=(bb.GetCenter().x-p0.x)/1e6; cy=(bb.GetCenter().y-p0.y)/1e6
    print('fab',nm,round(bb.GetWidth()/1e6,2),round(bb.GetHeight()/1e6,2),'midden',round(cx,2),round(cy,2))
    if not w: w,h=bb.GetWidth()/1e6,bb.GetHeight()/1e6
    f.SetOrientationDegrees(r0)
    parts=[((cx,-cy,z/2),(w,h,z),col)]
    if nm=='knop': parts.append(((cx,-cy,z),(2.4,2.4,.6),blk))
    if nm=='buzzer': parts.append(((cx,-cy,3),(1.5,1.5,.06),sil))
    wrl(nm,parts)
    for rf in refs: addmodel(FP[rf],nm)
exec(open('/tmp/claude-1000/s/099863721060/scratchpad/mod3d.py').read())
wrl('ptc1812',[((0,0,.5),(4.55,3.24,1.0),'.12 .3 .16'),((-2.0,0,.5),(.6,3.26,1.02),sil),((2.0,0,.5),(.6,3.26,1.02),sil)])
for rf in('F1','F2','F3'): addmodel(FP[rf],'ptc1812')
wrl('hcsr501',[((0,0,-1.6-1.5-.8),(32,24,1.6),'.1 .3 .6'),((0,0,-1.6-.75),(23,23,1.5),wit),((0,0,0),(11.4,),wit),((-9,5,-9),(6,6,9),blk),((9,-4,-7),(9,5,3),blk)])
m1=pcbnew.FOOTPRINT(b); m1.SetReference('M1'); m1.SetValue('HC-SR501'); m1.Reference().SetVisible(False); m1.Value().SetVisible(False); m1.SetBoardOnly(True); m1.SetExcludedFromBOM(True); m1.SetExcludedFromPosFiles(True); b.Add(m1); m1.SetPosition(VP(0,0)); addmodel(m1,'hcsr501')
z=pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowZoneFills(True); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False); z.SetZoneName('antenne')
ls=pcbnew.LSET()
for l in (pcbnew.F_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu,pcbnew.B_Cu): ls.AddLayer(l)
z.SetLayerSet(ls); o=z.Outline(); o.NewOutline()
for p in((-24,-50),(24,-50),(24,-42.2),(-24,-42.2)): o.Append(VP(*p))
b.Add(z)
z=pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetDoNotAllowTracks(False); z.SetDoNotAllowVias(False); z.SetDoNotAllowZoneFills(True); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False); z.SetZoneName('eiland'); z.SetLayerSet(ls); o=z.Outline(); o.NewOutline()
for p in((35.9,-23.5),(43.9,-23.5),(49.6,-15),(49.6,-9.0),(35.9,-9.0)): o.Append(VP(*p))
b.Add(z)
b.BuildConnectivity(); pcbnew.SaveBoard(b.GetFileName(),b)

# white solder mask, black silkscreen
p=b.GetFileName(); t=open(p).read(); lay='(stackup (layer "F.SilkS" (type "Top Silk Screen") (color "Black")) (layer "F.Paste" (type "Top Solder Paste")) (layer "F.Mask" (type "Top Solder Mask") (color "White") (thickness 0.01))'
for n,th in(('F.Cu',.035),('d1',.2104),('In1.Cu',.0152),('d2',1.065),('In2.Cu',.0152),('d3',.2104),('B.Cu',.035)):
    lay+=f' (layer "{n}" (type "copper") (thickness {th}))' if 'Cu' in n else f' (layer "dielectric {n[1]}" (type "{"core" if n=="d2" else "prepreg"}") (thickness {th}) (material "FR4") (epsilon_r 4.4) (loss_tangent 0.02))'
lay+=' (layer "B.Mask" (type "Bottom Solder Mask") (color "White") (thickness 0.01)) (layer "B.Paste" (type "Bottom Solder Paste")) (layer "B.SilkS" (type "Bottom Silk Screen") (color "Black")) (copper_finish "ENIG") (dielectric_constraints no))'
assert '(stackup' not in t; t=t.replace('(setup','(setup '+lay,1); open(p,'w').write(t)

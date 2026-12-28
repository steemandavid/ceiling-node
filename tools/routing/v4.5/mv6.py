# mv6.py in uit : IR-leds naar XL-2835IR, USB naar de ESP32-kant, microfoon en kleine onderdelen mee verplaatst
import sys,re,xml.etree.ElementTree as ET
IN,OUT=sys.argv[1:3]
src=open('place5.py').read()
import numpy as np,pcbnew,math,shapely
from shapely.geometry import Polygon,Point,LineString,box as sbox
from shapely.ops import unary_union
OX,OY=150,120; mm=lambda v:int(round(v*1e6)); VP=lambda x,y:pcbnew.VECTOR2I(mm(x+OX),mm(y+OY))
N='ceiling-node-v4'; O='E/'+N; b=pcbnew.LoadBoard(IN)
def line(*a,**k): pass
def cut(a,z): i=src.index(a); return src[i:src.index(z,i)]
KEEP=[]
PIR=11.75; E_=None; pol=lambda R,a:(R*math.cos(math.radians(a)),R*math.sin(math.radians(a)))
exec(cut('def rnd(g,q)','def poly(g)')); exec(cut('def rel(fp','done=set()').replace('def rel','def rel_'))
r=ET.parse('n4.xml').getroot(); netof={(x.get('ref'),x.get('pin')):n.get('name') for n in r.iter('net') for x in n.findall('node')}
FP={f.GetReference():f for f in b.GetFootprints()}
IR=['D9','D10','D11','D12','D13','D14']; AWAY=['J4','U6','R11','R12','D3','U12','C36','C87','R17']+IR
EXTRA=sys.argv[3].split(',') if len(sys.argv)>3 else []
props={c.get('ref'):c for c in r.iter('comp')}
for ref in IR+['R36','R37']:
    f=FP[ref]; c=props[ref]; f.SetValue(c.findtext('value'))
    for p in c.findall('property'):
        if p.get('name') in('LCSC','MPN'): f.SetField(p.get('name'),p.get('value')); [q.SetVisible(False) for q in f.GetFields() if q.GetName()==p.get('name')]
    if ref in IR:
        g=pcbnew.FootprintLoad(O+'/'+N+'.pretty','LED_2835_IR'); g.SetFPID(pcbnew.LIB_ID(N,'LED_2835_IR')); g.SetReference(ref); g.SetValue(c.findtext('value')); g.SetPath(f.GetPath())
        for p in c.findall('property'):
            if p.get('name') in('LCSC','MPN'): g.SetField(p.get('name'),p.get('value')); [q.SetVisible(False) for q in g.GetFields() if q.GetName()==p.get('name')]
        for p in g.Pads(): p.SetNet(b.FindNet(netof[ref,p.GetNumber()]))
        t=g.Reference(); t.SetTextSize(pcbnew.VECTOR2I(mm(.8),mm(.8))); t.SetTextThickness(mm(.12)); g.Value().SetVisible(False)
        b.Remove(f); KEEP.append(f); b.Add(g); FP[ref]=g
        g.Models().clear(); m=pcbnew.FP_3DMODEL(); m.m_Filename='${KIPRJMOD}/3d/led2835.wrl'; g.Models().push_back(m)
def cpoly(fp):
    fp.BuildCourtyardCaches(); c=fp.GetCourtyard(pcbnew.F_CrtYd); o=c.Outline(0); return Polygon([(o.CPoint(j).x/1e6-OX,o.CPoint(j).y/1e6-OY) for j in range(o.PointCount())])
_reg=register
def register(fp):
    a=fp.GetOrientationDegrees()%90
    if min(a,90-a)>1:
        bk=fp.IsFlipped(); OCC[bk]|=blk_(cpoly(fp).buffer(.05))
        for p in fp.Pads():
            if p.GetDrillSize().x>0: c=p.GetPosition(); put(not bk,c.x/1e6-OX-1.2,c.y/1e6-OY-1.2,c.x/1e6-OX+1.2,c.y/1e6-OY+1.2)
    else: _reg(fp)
done=set(); far=[]
exec(cut('RAIL={','# ================= fixed parts').replace('GAP=.3','GAP=.2'))
for a in((-10,12.3,10,15.4),(-15.4,37.0,-9.6,38.6),(9.6,37.0,15.4,38.6)): put(False,*a)
old={r_:FP[r_].GetPosition() for r_ in AWAY+EXTRA if r_ in FP}
fixed=[]
def fixp(ref,x,y,rot): 
    f=FP[ref]; f.SetOrientationDegrees(rot); f.SetPosition(VP(x,y)); fixed.append(ref)
TH=210; fixp('J4',*pol(46.6,TH),(90-TH)%360)
for rf,a,R in(('D9',0,46.6),('D12',60,46.0),('D10',120,46.0),('D13',180,46.6),('D11',240,46.0),('D14',300,46.0)): fixp(rf,*pol(R,a),90-a)
fixp('C24',18.35,-36.5,90); fixp('Q7',46.5,3.97,180)
# botsingen van de vaste onderdelen met de rest
P_={r_:cpoly(f) for r_,f in FP.items() if not f.IsFlipped() and r_[:2]!='TP' and r_ not in('M1','U7','J10','FC1') and f.GetCourtyard(pcbnew.F_CrtYd).OutlineCount()}
P_['U7']=sbox(-9.4,-48.4,9.4,-22)
hit={o for x in fixed for o in P_ if o!=x and o not in AWAY and P_[x].intersection(P_[o]).area>.02}
print('botst met vaste:',hit)
mvs=[x for x in AWAY if x not in fixed]+sorted(hit|set(EXTRA))
for r_,f in FP.items():
    if r_ in mvs or r_=='M1' or r_=='FC1' or r_[:2]=='TP' : continue
    if r_ in fixed: register(f); done.add(r_); continue
    register(f); done.add(r_)
for r_ in FP:
    if r_[:2]=='TP': done.add(r_)
exec(open('mvrules.py').read())
print('niet geplaatst',[x for x in mvs if x not in done]); print('verste',sorted(far)[::-1][:12])
for r_ in mvs: f=FP[r_]; print(r_,round(f.GetPosition().x/1e6-OX,1),round(f.GetPosition().y/1e6-OY,1),f.GetOrientationDegrees())
b.BuildConnectivity(); pcbnew.SaveBoard(OUT,b)

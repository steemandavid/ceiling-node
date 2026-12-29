# mv7.py in uit : v4.6, omvormer accu -> 11,65 V erbij, J9 wordt accuklem
import sys,pcbnew,xml.etree.ElementTree as ET
IN,OUT=sys.argv[1:3]; b=pcbnew.LoadBoard(IN); mm=lambda v:int(round(v*1e6)); VP=lambda x,y:pcbnew.VECTOR2I(mm(x+150),mm(y+120)); N='ceiling-node-v4'
r=ET.parse('n4.xml').getroot(); comp={c.get('ref'):c for c in r.iter('comp')}
netof={(x.get('ref'),x.get('pin')):n.get('name') for n in r.iter('net') for x in n.findall('node')}
for n in sorted(set(netof.values())):
    if not b.FindNet(n): b.Add(pcbnew.NETINFO_ITEM(b,n)); print('nieuw net',n)
FP={f.GetReference():f for f in b.GetFootprints()}; tmpl={'C':'C10','L':'L1','D':'D2','R':'R1'}
import math
TXY=(43.3,45.4); FPK=[]
def place(ref,x,y,a): f=FP[ref]; f.SetOrientationDegrees(a); f.SetPosition(VP(x,y))
b.Remove(FP.pop('L3')) if False else None
OLD=FP['L3']
import json; EXTRA={k:tuple(v) for k,v in json.load(open('extra.json')).items()}
POS={'L3':(-22.1,-19.5,180),'R53':(-16.5,-14.98,90),'R54':(-14.6,-17.1,270),**EXTRA}
for ref,(x,y,a) in POS.items():
    c=comp[ref]; l,n=c.findtext('footprint').split(':'); src=next((f for f in FP.values() if f.GetFPIDAsString()==l+':'+n),None)
    if src: f=pcbnew.Cast_to_FOOTPRINT(src.Duplicate(False)) if hasattr(pcbnew,'Cast_to_FOOTPRINT') else src.Duplicate(False)
    else: f=pcbnew.FootprintLoad('/usr/share/kicad/footprints/'+l+'.pretty',n); f.SetFPID(pcbnew.LIB_ID(l,n)); print('uit bibliotheek',ref,n)
    f.SetReference(ref); f.SetValue(c.findtext('value')); f.SetDNP(False); b.Add(f); FP[ref]=f
    for p in c.findall('property'):
        if p.get('name') in('LCSC','MPN'): f.SetField(p.get('name'),p.get('value'))
    if not any(p.get('name')=='MPN' for p in c.findall('property')) and f.HasField('MPN'): f.SetField('MPN','')
    for q in f.GetFields():
        if q.GetName() not in('Reference',): q.SetVisible(False)
    t=f.Reference(); t.SetVisible(True); t.SetTextSize(pcbnew.VECTOR2I(mm(.8),mm(.8))); t.SetTextThickness(mm(.12))
    f.SetOrientationDegrees(a); f.SetPosition(VP(x,y))
b.Remove(OLD)
# klemmen: J9 wordt 2-polig naast J3, J8 wordt pinheader in het midden, rest symmetrisch
for r_ in('J8','J9'): b.Remove(FP.pop(r_))
def nieuw(ref,x,y,a,like=None):
    c=comp[ref]; l,n=c.findtext('footprint').split(':')
    if like: f=pcbnew.Cast_to_FOOTPRINT(FP[like].Duplicate(False)) if hasattr(pcbnew,'Cast_to_FOOTPRINT') else FP[like].Duplicate(False)
    else: f=pcbnew.FootprintLoad('/usr/share/kicad/footprints/'+l+'.pretty',n); f.SetFPID(pcbnew.LIB_ID(l,n))
    f.SetReference(ref); f.SetValue(c.findtext('value')); b.Add(f); FP[ref]=f
    if not like: f.SetPosition(VP(0,0)); f.Flip(VP(0,0),pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    f.SetOrientationDegrees(a); f.SetPosition(VP(x,y)); return f
nieuw('J9',-2.95,-17.1,FP['J3'].GetOrientationDegrees(),'J3')
h=nieuw('J8',2.54,14.3,90)
if FP['J8'].FindPadByNumber('3').GetPosition().x>FP['J8'].FindPadByNumber('1').GetPosition().x: h.SetOrientationDegrees(270)
for q in h.GetFields(): q.SetVisible(False)
for r_,x in(('J6',-16.6),('J7',-8.35),('J1',8.35),('J2',16.6)): place(r_,x,17.1,FP[r_].GetOrientationDegrees())
place('C20',-22.0,-15.2,0); place('R24',-26.5,-18.3,FP['R24'].GetOrientationDegrees()); place('C68',-14.15,-14.1,180)
for ref,f in FP.items():
    c=comp.get(ref)
    if c is None: continue
    ts=(c.find('sheetpath').get('tstamps') if c.find('sheetpath') is not None else '/')
    f.SetPath(pcbnew.KIID_PATH(ts+c.findtext('tstamps').split()[0])); f.SetValue(c.findtext('value'))
    for p in f.Pads():
        n=netof.get((ref,p.GetNumber()))
        if n and p.GetNetname()!=n: print(ref,p.GetNumber(),p.GetNetname(),'->',n); p.SetNet(b.FindNet(n))
for r_ in('U4',):
    for p in comp[r_].findall('property'):
        if p.get('name') in('LCSC','MPN'): FP[r_].SetField(p.get('name'),p.get('value'))
    for q in FP[r_].GetFields():
        if q.GetName() in('LCSC','MPN'): q.SetVisible(False)

for d in list(b.GetDrawings()):
    if d.GetClass()!='PCB_TEXT': continue
    p=d.GetPosition(); x,y,t=p.x/1e6-150,p.y/1e6-120,d.GetText()
    if d.IsOnLayer(pcbnew.B_SilkS) and (20<abs(y)<25) and abs(x)<25: b.Remove(d); FPK.append(d)
    elif t=='ceiling-node v4': d.SetPosition(VP(0,TXY[0]))
    elif t.startswith(('David','2027')): d.SetPosition(VP(0,TXY[1]))
def tx(t,x,y,s_=1.0):
    q=pcbnew.PCB_TEXT(b); q.SetText(t); q.SetLayer(pcbnew.B_SilkS); q.SetMirrored(True); q.SetTextSize(pcbnew.VECTOR2I(mm(s_),mm(s_))); q.SetTextThickness(mm(.15)); q.SetPosition(VP(x,y)); b.Add(q)
for r_,l in dict(J3=('5V+','GND'),J9=('GND','BAT+'),J5=('+','-'),J6=('+','-'),J7=('COM','NC'),J1=('+','-'),J2=('+','-')).items():
    for p in FP[r_].Pads(): q=p.GetPosition(); y=q.y/1e6-120; tx(l[int(p.GetNumber())-1],q.x/1e6-150,y+(5 if y>0 else -5))
for t,x,y in(('18650-SHIELD',-6.5,-23.8),('LUIDSPR.',10.05,-23.8),('SIRENE',-16.6,23.8),('ROOK',-8.35,23.8),('13,8V',8.35,23.8),('13,8V',16.6,23.8)): tx(t,x,y)
for p in FP['J8'].Pads(): q=p.GetPosition(); tx({'1':'5V','2':'OUT','3':'GND'}[p.GetNumber()],q.x/1e6-150,16.7,.8)
tx('PIR',0,18.1)
b.BuildConnectivity(); pcbnew.SaveBoard(OUT,b)

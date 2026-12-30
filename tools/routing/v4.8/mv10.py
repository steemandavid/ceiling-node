# mv10.py in uit : v4.8, F4, Q15, R58, U18, C94 erbij; netten bijwerken
import sys,pcbnew,xml.etree.ElementTree as ET
IN,OUT=sys.argv[1:3]; b=pcbnew.LoadBoard(IN); mm=lambda v:int(round(v*1e6)); VP=lambda x,y:pcbnew.VECTOR2I(mm(x+150),mm(y+120))
r=ET.parse('n4.xml').getroot(); comp={c.get('ref'):c for c in r.iter('comp')}
netof={(x.get('ref'),x.get('pin')):n.get('name') for n in r.iter('net') for x in n.findall('node')}
for n in sorted(set(netof.values())):
    if not b.FindNet(n): b.Add(pcbnew.NETINFO_ITEM(b,n)); print('nieuw net',n)
FP={f.GetReference():f for f in b.GetFootprints()}
POS={'F4':(2.55,-17.1,0),'Q15':(-13.45,-9.6,90),'R58':(-13.45,-6.75,0),'U18':(-24.75,17.25,90),'C94':(-24.75,14.45,0)}
for a in sys.argv[3:]: k,v=a.split('='); POS[k]=tuple(map(float,v.split(',')))
for ref,(x,y,a) in POS.items():
    c=comp[ref]; l,n=c.findtext('footprint').split(':'); src=next((f for f in FP.values() if f.GetFPIDAsString()==l+':'+n and not f.IsFlipped()),None)
    if src: f=pcbnew.Cast_to_FOOTPRINT(src.Duplicate(False)) if hasattr(pcbnew,'Cast_to_FOOTPRINT') else src.Duplicate(False)
    else: f=pcbnew.FootprintLoad('/usr/share/kicad/footprints/'+l+'.pretty',n); f.SetFPID(pcbnew.LIB_ID(l,n)); print('uit bibliotheek',ref,n)
    f.SetReference(ref); f.SetValue(c.findtext('value')); f.SetDNP(False); b.Add(f); FP[ref]=f
    have={p.get('name'):p.get('value') for p in c.findall('property')}
    for k in('LCSC','MPN'):
        if k in have or f.HasField(k): f.SetField(k,have.get(k,''))
    for q in f.GetFields():
        if q.GetName()!='Reference': q.SetVisible(False)
    t=f.Reference(); t.SetVisible(True); t.SetTextSize(pcbnew.VECTOR2I(mm(.8),mm(.8))); t.SetTextThickness(mm(.12))
    f.SetOrientationDegrees(a); f.SetPosition(VP(x,y))
for ref,f in FP.items():
    c=comp.get(ref)
    if c is None: continue
    ts=(c.find('sheetpath').get('tstamps') if c.find('sheetpath') is not None else '/')
    f.SetPath(pcbnew.KIID_PATH(ts+c.findtext('tstamps').split()[0])); f.SetValue(c.findtext('value'))
    for p in f.Pads():
        n=netof.get((ref,p.GetNumber()))
        if n and p.GetNetname()!=n: print(ref,p.GetNumber(),p.GetNetname(),'->',n); p.SetNet(b.FindNet(n))
C=[]
from shapely.geometry import Polygon
for f in b.GetFootprints():
    if f.GetReference()=='M1' or f.IsFlipped(): continue
    f.BuildCourtyardCaches(); c=f.GetCourtyard(pcbnew.F_CrtYd)
    if c.OutlineCount(): o=c.Outline(0); C.append((f.GetReference(),Polygon([(o.CPoint(j).x,o.CPoint(j).y) for j in range(o.PointCount())])))
for i,(r1,g) in enumerate(C):
    for r2,h in C[i+1:]:
        if (r1 in POS or r2 in POS) and g.intersects(h): print('OVERLAP',r1,r2,round(g.intersection(h).area/1e12,3))
b.BuildConnectivity(); pcbnew.SaveBoard(OUT,b)

# mv11.py in uit : v4.9. U5, U1, Q1, Q2 enz. weg; +5V_SW wordt +5V; D25 erbij; Q15 in de plus; R10 naar U2
import sys,math,json,pcbnew,xml.etree.ElementTree as ET
from shapely.geometry import Polygon,box
from shapely import affinity
IN,OUT=sys.argv[1:3]; b=pcbnew.LoadBoard(IN); mm=lambda v:int(round(v*1e6)); VP=lambda x,y:pcbnew.VECTOR2I(mm(x+150),mm(y+120)); G=[]
r=ET.parse('n4.xml').getroot(); comp={c.get('ref'):c for c in r.iter('comp')}
netof={(x.get('ref'),x.get('pin')):n.get('name') for n in r.iter('net') for x in n.findall('node')}
for n in sorted(set(netof.values())):
    if not b.FindNet(n): b.Add(pcbnew.NETINFO_ITEM(b,n)); print('nieuw net',n)
for t in b.GetTracks():
    m={'+5V_SW':'+5V','5V_SW_EN':'LAAD_EN'}.get(t.GetNetname())
    if m: t.SetNet(b.FindNet(m))
FP={f.GetReference():f for f in b.GetFootprints()}
for k in list(FP):
    if k not in comp and k!='M1': print('weg',k); b.Remove(FP[k]); G.append(FP.pop(k))
def cy(f):
    f.BuildCourtyardCaches(); c=f.GetCourtyard(f.GetLayer() and pcbnew.B_CrtYd if f.IsFlipped() else pcbnew.F_CrtYd)
    if not c.OutlineCount(): return None
    o=c.Outline(0); return Polygon([(o.CPoint(j).x/1e6-150,o.CPoint(j).y/1e6-120) for j in range(o.PointCount())])
d=pcbnew.Cast_to_FOOTPRINT(FP['D24'].Duplicate(False)); d.SetReference('D25'); d.SetValue('SS34'); b.Add(d); FP['D25']=d
es=pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(es,True); o=es.Outline(0)
P=lambda v:(v.x/1e6-150,v.y/1e6-120)
bd=Polygon([P(o.CPoint(j)) for j in range(o.PointCount())],[[P(es.Hole(0,k).CPoint(j)) for j in range(es.Hole(0,k).PointCount())] for k in range(es.HoleCount(0))]).buffer(-.5)
holes=[box(p.GetPosition().x/1e6-150-1.15,p.GetPosition().y/1e6-120-1.15,p.GetPosition().x/1e6-150+1.15,p.GetPosition().y/1e6-120+1.15) for f in FP.values() if f.IsFlipped() for p in f.Pads() if p.GetDrillSize().x]
keep=[Polygon([P(z.Outline().Outline(0).CPoint(j)) for j in range(z.Outline().Outline(0).PointCount())]) for z in b.Zones() if z.GetIsRuleArea()]
def plaats(ref,tx,ty,angs,rmax):
    f=FP[ref]; obs=[c for k,g in FP.items() if k not in(ref,'M1') and not g.IsFlipped() for c in [cy(g)] if c]+holes+keep; best=None
    for a in angs:
        f.SetOrientationDegrees(a); f.SetPosition(VP(0,0)); c0=cy(f)
        n=int(rmax/.1)
        for i in range(-n,n+1):
            for j in range(-n,n+1):
                x,y=tx+i*.1,ty+j*.1; q=math.hypot(i,j)*.1
                if best and q>=best[0]: continue
                c=affinity.translate(c0,x,y)
                if bd.contains(c) and not any(c.intersects(z) and c.intersection(z).area>1e-6 for z in obs): best=(q,round(x,2),round(y,2),a)
    f.SetOrientationDegrees(best[3]); f.SetPosition(VP(best[1],best[2])); print(ref,'->',best)
plaats('D25',-12.2,-26.5,(90,270,0,180),8)
plaats('R10',-17.3,26.4,(0,90,180,270),10)
CH=[]
for ref,f in FP.items():
    c=comp.get(ref)
    if c is None: continue
    ts=(c.find('sheetpath').get('tstamps') if c.find('sheetpath') is not None else '/')
    f.SetPath(pcbnew.KIID_PATH(ts+c.findtext('tstamps').split()[0])); f.SetValue(c.findtext('value'))
    have={p.get('name'):p.get('value') for p in c.findall('property')}
    if ref in('D25','Q15'):
        for k in('LCSC','MPN'):
            if k in have or f.HasField(k): f.SetField(k,have.get(k,''))
        for q in f.GetFields():
            if q.GetName()!='Reference': q.SetVisible(False)
    for p in f.Pads():
        n=netof.get((ref,p.GetNumber()))
        if n and p.GetNetname()!=n: print(ref,p.GetNumber(),p.GetNetname(),'->',n); p.SetNet(b.FindNet(n)); CH.append([ref,p.GetNumber()])
for d in list(b.GetDrawings()):
    if d.GetClass()=='PCB_TEXT':
        t=d.GetText(); q=P(d.GetPosition())
        if t in('5VSW',): b.Remove(d); G.append(d); print('tekst weg',t)
        elif t=='5VEN': d.SetText('LAAD')
        elif t=='GND' and abs(q[0]+4.7)<.1 and abs(q[1]+22.1)<.1: d.SetText('leeg')
        elif abs(q[1]+24)<6 and d.IsOnLayer(pcbnew.B_SilkS): print('tekst',repr(t),[round(v,2) for v in q])
json.dump(CH+[['D25','1'],['D25','2'],['R10','1'],['R10','2']],open('E/ch.json','w')); b.BuildConnectivity(); pcbnew.SaveBoard(OUT,b)

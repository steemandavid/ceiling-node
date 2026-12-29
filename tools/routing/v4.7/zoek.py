import pcbnew,json,sys
from shapely.geometry import box,Point,Polygon
b=pcbnew.LoadBoard('E/d0.kicad_pcb'); New=['Q13','Q14','R56','R57','R55']; ob=[]; lab=[]
P=lambda v:(v.x/1e6-150,v.y/1e6-120); bb=lambda q:box(q.GetLeft()/1e6-150,q.GetTop()/1e6-120,q.GetRight()/1e6-150,q.GetBottom()/1e6-120)
for f in b.GetFootprints():
    if f.GetReference() in New: continue
    c=f.GetCourtyard(pcbnew.F_CrtYd)
    for i in range(c.OutlineCount()): ob.append(Polygon([P(c.Outline(i).CPoint(j)) for j in range(c.Outline(i).PointCount())]).buffer(0))
    for p in f.Pads():
        if p.GetDrillSize().x and f.IsFlipped(): ob.append(Point(P(p.GetPosition())).buffer(p.GetSize().x/2e6+.15))
    if not f.IsFlipped() and f.Reference().IsVisible(): lab.append(bb(f.Reference().GetBoundingBox()))
for z in b.Zones():
    if z.GetIsRuleArea(): o=z.Outline().Outline(0); ob.append(Polygon([P(o.CPoint(j)) for j in range(o.PointCount())]).buffer(.3))
def free(g,o): return Point(0,0).buffer(48.6).contains(g) and g.distance(Point(0,0))>12.6 and not any(k.intersects(g) for k in o)
S={'Q':(3.96,3.5),'R':(3.06,1.56)}; ex={}; tgt={'Q13':(-33,23)}
for r in New:
    cx,cy=tgt.get(r) or ex['Q13'][:2]; best=None
    for w,h,a in((*S[r[0]],0),(*S[r[0]][::-1],90)):
        for i in range(-190,40):
            for j in range(-60,190):
                x,y=i*.25,j*.25; d=((x-cx)**2+(y-cy)**2)**.5
                if (best is None or d<best[0]) and d<20:
                    g=box(x-w/2,y-h/2,x+w/2,y+h/2)
                    if free(g,ob): best=(d,x,y,a,g)
    ex[r]=best[1:4]; ob.append(best[4])
print(ex); json.dump(ex,open('extra.json','w'))
for w,h,nm in((13.9,1.7,'v4 1.0'),(11.2,1.4,'v4 .8'),(17.7,1.7,'DS 1.0'),(14.2,1.4,'DS .8')):
    print(nm,'x=0:',[j*.25 for j in range(-190,190) if free(box(-w/2,j*.25-h/2,w/2,j*.25+h/2),ob+lab)][:12],'elders:',[(i*.5,j*.5) for j in range(-95,95) for i in range(-80,80) if free(box(i*.5-w/2,j*.5-h/2,i*.5+w/2,j*.5+h/2),ob+lab)][:10])

import sys,math,pcbnew; IN,OUT,W=sys.argv[1],sys.argv[2],sys.argv[3].split(',')
from shapely.geometry import Polygon,Point,LineString,box as sbox
OX,OY=150,120; mm=lambda v:int(round(v*1e6)); VP=lambda x,y:pcbnew.VECTOR2I(mm(x+OX),mm(y+OY)); PIR=11.75
src=open('place5.py').read(); cut=lambda a,z: src[src.index(a):src.index(z,src.index(a))]
exec(cut('def rnd(g,q)','ISL=')); exec(cut('def rdist(','def ok('))
def box(fp):
    fp.BuildCourtyardCaches(); c=fp.GetCourtyard(pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd); q=c.BBox() if c.OutlineCount() else fp.GetBoundingBox(False); return (q.GetLeft()/1e6-OX,q.GetTop()/1e6-OY,q.GetRight()/1e6-OX,q.GetBottom()/1e6-OY)
b=pcbnew.LoadBoard(IN); FP={f.GetReference():f for f in b.GetFootprints() if f.GetReference()!='M1'}
code=cut('def bbx(q)','hid=[]').replace("if rf[:2]!='TP':","if rf[:2]!='TP' and rf not in ROT:")
ROT={r for r,f in FP.items() if min(f.GetOrientationDegrees()%90,90-f.GetOrientationDegrees()%90)>1}
exec(code)
def tile(f):
    f.BuildCourtyardCaches(); o=f.GetCourtyard(pcbnew.F_CrtYd).Outline(0); g=Polygon([(o.CPoint(j).x/1e6-OX,o.CPoint(j).y/1e6-OY) for j in range(o.PointCount())]); x0,y0,x1,y1=g.bounds; s=.3
    x=x0
    while x<x1:
        y=y0
        while y<y1:
            if g.intersects(sbox(x,y,x+s,y+s)): yield (x,y,x+s,y+s)
            y+=s
        x+=s
for r in ROT: obs[False]+=list(tile(FP[r]))
for r,f in FP.items():
    if f.Reference().IsVisible() and r not in W: obs[f.IsFlipped()].append(bbx(f.Reference().GetBoundingBox()))
hid=[]; loop=src[src.index("for rf,f in FP.items():\n    t=f.Reference()\n    if not t.IsVisible()"):src.index("for rf,x,y in(('U9',39.4")]
loop=loop.replace("for rf,f in FP.items():","for rf,f in [(r,FP[r]) for r in W]:",1); [FP[r].Reference().SetVisible(True) for r in W]
exec(loop); print('zonder plaats',hid); pcbnew.SaveBoard(OUT,b)

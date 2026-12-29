# finish.py in.kicad_pcb ses uit.kicad_pcb : import, resterende verbindingen, verbreden, vlakken, stikvia's
import pcbnew,math,sys,collections,numpy as np
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely.prepared import prep
from numba import njit
from PIL import Image,ImageDraw
IN,SES,OUT=sys.argv[1:4]; mm=lambda v:int(round(v*1e6)); OX,OY=150,120
b=pcbnew.LoadBoard(IN); b.SetCopperLayerCount(4)
if SES!='-': print('import',pcbnew.ImportSpecctraSES(b,SES))
L=[pcbnew.F_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu,pcbnew.B_Cu]; EDGE=.32
exec(open('/tmp/claude-1000/s/099863721060/scratchpad/klassen.py').read())
def cl(n): return NC_.get(n.GetNetname(),'Default')
CLS={n.GetNetname():cl(n) for n in b.GetNetInfo().NetsByNetcode().values()}
def P(v): return (v.x/1e6-OX,v.y/1e6-OY)
def ps(s): return unary_union([Polygon([P(s.Outline(i).CPoint(j)) for j in range(s.Outline(i).PointCount())]).buffer(0) for i in range(s.OutlineCount())])
def isvia(t): return t.Type()==pcbnew.PCB_VIA_T
def geom(t):
    if isvia(t): return Point(P(t.GetPosition())).buffer(t.GetWidth(pcbnew.F_Cu)/2e6)
    if t.Type()==pcbnew.PCB_ARC_T: raise SystemExit('arc')
    return LineString([P(t.GetStart()),P(t.GetEnd())]).buffer(max(t.GetWidth()/2e6,.01))
pads=[]; holes=[]
for p in b.GetPads():
    h=p.GetDrillSize()
    if h.x: holes.append((Point(P(p.GetPosition())).buffer(max(h.x,h.y)/2e6),p.GetNetname()))
    if p.GetAttribute()==pcbnew.PAD_ATTRIB_NPTH:
        g=Point(P(p.GetPosition())).buffer(max(h.x,h.y)/2e6+.05); [pads.append((g,i,'#npth',p)) for i in range(4)]; continue
    for i,l in enumerate(L):
        if p.IsOnLayer(l): pads.append((ps(p.GetEffectivePolygon(l,pcbnew.ERROR_OUTSIDE)),i,p.GetNetname() or '#nc',p))
# bordrand
es=pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(es,True)
o=es.Outline(0); board=Polygon([P(o.CPoint(j)) for j in range(o.PointCount())],[[P(es.Hole(0,k).CPoint(j)) for j in range(es.Hole(0,k).PointCount())] for k in range(es.HoleCount(0))])
keep=[ps(z.Outline()) for z in b.Zones() if z.GetIsRuleArea() and z.GetDoNotAllowTracks() and z.IsOnLayer(L[0])]
NOPL=[ps(z.Outline()) for z in b.Zones() if z.GetIsRuleArea() and z.GetDoNotAllowZoneFills() and z.IsOnLayer(L[0])]
FZ=[(ps(z.Outline()),[i for i in range(4) if z.IsOnLayer(L[i])],z.GetDoNotAllowTracks(),z.GetDoNotAllowVias()) for f in b.GetFootprints() for z in f.Zones() if z.GetIsRuleArea()]+[(ps(z.Outline()),[3],True,True) for z in b.Zones() if z.GetIsRuleArea() and not z.IsOnLayer(L[0])]
plane=lambda p: board.contains(p) and not any(k.distance(p)<.35 for k in NOPL)
G=.05; N=2020; O0=-50.5; ix=lambda v:int(round((v-O0)/G))
def ras(gs):
    im=Image.new('1',(N,N)); d=ImageDraw.Draw(im)
    for g in gs:
        for q in (g.geoms if hasattr(g,'geoms') else [g]):
            if q.is_empty or q.geom_type!='Polygon': continue
            d.polygon([((x-O0)/G,(y-O0)/G) for x,y in q.exterior.coords],fill=1)
            for h in q.interiors: d.polygon([((x-O0)/G,(y-O0)/G) for x,y in h.coords],fill=0)
    return np.array(im,dtype=np.uint8)
def items(): return pads+[(geom(t),i,t.GetNetname(),t) for t in b.GetTracks() for i in range(4) if t.IsOnLayer(L[i])]
def outside(m): return 1-ras([board.buffer(-m)])
@njit
def dij_(bl,vb,src,dst,vc,sf,vs):
    n=bl.shape[1]; INF=1e9; D=np.full((4,n,n),INF,np.float32); Pp=np.full((4,n,n),-1,np.int32); cap=60000000
    hk=np.empty(cap,np.float32); hv=np.empty(cap,np.int32); sz=0
    for l in range(4):
        for y in range(n):
            for x in range(n):
                if src[l,y,x] and not bl[l,y,x]:
                    D[l,y,x]=0; hk[sz]=0; hv[sz]=l*n*n+y*n+x; sz+=1
    while sz>0:
        k=hk[0]; v=int(hv[0]); sz-=1; lk=hk[sz]; lv=hv[sz]; i=0
        while True:
            c=2*i+1
            if c>=sz: break
            if c+1<sz and hk[c+1]<hk[c]: c+=1
            if hk[c]>=lk: break
            hk[i]=hk[c]; hv[i]=hv[c]; i=c
        hk[i]=lk; hv[i]=lv
        l=v//(n*n); r=v%(n*n); y=r//n; x=r%n
        if k>D[l,y,x]: continue
        if dst[l,y,x]: return float(k),v,Pp
        for m in range(12):
            if m<8:
                dx=(1,-1,0,0,1,1,-1,-1)[m]; dy=(0,0,1,-1,1,-1,1,-1)[m]; nx=x+dx; ny=y+dy; nl=l
                if nx<0 or ny<0 or nx>=n or ny>=n or bl[nl,ny,nx]: continue
                c2=k+(1.0 if m<4 else 1.4142)*(1.0+sf[nl,ny,nx])
            else:
                nl=m-8; nx=x; ny=y
                if nl==l or vb[y,x] or (bl[nl,y,x] and nl!=1): continue
                if nl==1: continue
                c2=k+vc+vs[y,x]
            if c2<D[nl,ny,nx]-1e-4:
                D[nl,ny,nx]=c2; Pp[nl,ny,nx]=v; i=sz; sz+=1; kv=nl*n*n+ny*n+nx
                if sz>=cap: return -2.0,0,Pp
                while i>0:
                    p=(i-1)//2
                    if hk[p]<=c2: break
                    hk[i]=hk[p]; hv[i]=hv[p]; i=p
                hk[i]=c2; hv[i]=kv
    return -1.0,0,Pp
ZF=np.zeros((4,N,N),np.float32); ZV=np.zeros((N,N),np.float32)
def dij(*a):
    k,v,Pp=dij_(*a); out=[v]; Pp=Pp.reshape(-1)
    while k>=0 and Pp[v]>=0: v=int(Pp[v]); out.append(v)
    return k,out
def anch(o):
    if hasattr(o,'GetNumber') or isvia(o): return [Point(P(o.GetPosition()))]
    return [Point(P(o.GetStart())),Point(P(o.GetEnd()))]
def clusters(net,its):
    own=[(g,i,o) for g,i,n,o in its if n==net]; ids={}
    par=list(range(len(own)+1)); PL=len(own)
    def f(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    for k,(g,i,o) in enumerate(own):
        key=o.m_Uuid.AsString()
        if key in ids: par[f(k)]=f(ids[key])
        ids[key]=k
        if net=='GND' and i==1 and plane(g.centroid): par[f(k)]=f(PL)
    t=STRtree([g for g,_,_ in own])
    for k,(g,i,o) in enumerate(own):
        for j in t.query(g):
            if own[j][1]==i and j!=k and (any(own[j][0].distance(q)<1e-4 for q in anch(o)) or any(g.distance(q)<1e-4 for q in anch(own[j][2]))): par[f(k)]=f(j)
    c=collections.defaultdict(list)
    for k in range(len(own)): c[f(k)].append(own[k])
    return list(c.values())
def addtrack(net,a,c,l,w):
    t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(mm(a[0]+OX),mm(a[1]+OY))); t.SetEnd(pcbnew.VECTOR2I(mm(c[0]+OX),mm(c[1]+OY))); t.SetLayer(L[l]); t.SetWidth(mm(w)); t.SetNet(b.FindNet(net)); b.Add(t)
def addvia(net,x,y,d=.6,h=.3):
    v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(mm(x+OX),mm(y+OY))); v.SetWidth(mm(d)); v.SetDrill(mm(h)); v.SetNet(b.FindNet(net)); b.Add(v)
def connect(net,verbose=True):
    w0,c0=WC[CLS[net]]
    for _ in range(40):
        its=items(); cs=clusters(net,its)
        if len(cs)<2: return True
        cs.sort(key=len); done=False
        for w,vd in [(w0,.6),(.6,.6),(.4,.6),(.3,.6),(.25,.6),(.2,.6),(.2,.5),(.15,.5)]:
            if w>w0 or (w==w0 and (w,vd)!=(w0,.6) and w!=.2): continue
            ob=[[],[],[],[]]; vo=[]
            for g,i,n,o in its:
                if n==net: continue
                c=max(c0,WC[CLS.get(n,'Default')][1]) if not n.startswith('#n') else .2
                ob[i].append(g.buffer(c+w/2+.01,4)); vo.append(g.buffer(c+vd/2+.01,4))
            for k in keep: [x.append(k.buffer(w/2)) for x in ob]; vo.append(k.buffer(vd/2))
            for g,n in holes: vo.append(g.buffer(.25+.15+.02))
            for t in b.GetTracks():
                if isvia(t): vo.append(Point(P(t.GetPosition())).buffer(.15+.15+.27))
            for g,i,n,o in pads:
                if n==net and o.GetDrillSize().x==0: vo.append(g.buffer(vd/2-.05))   # geen via in soldeervlak
            bl=np.stack([ras(x)|outside(EDGE+w/2) for x in ob]); bl[1]=1; vb=ras(vo)|outside(EDGE+vd/2)
            for s in cs[:-1]:
                sr=np.stack([ras([g.buffer(-.06) for g,i,_ in s if i==l]) for l in range(4)]); ds=np.stack([ras([g.buffer(-.06) for q in cs if q is not s for g,i,_ in q if i==l]) for l in range(4)])
                if net=='GND' :
                    pass
                k,path=dij(bl,vb,sr,ds,30.0,ZF,ZV)
                if net=='GND':
                    # rechtstreeks naar het massavlak: dichtste plaats voor een via
                    free=np.stack([(1-vb)*(1 if l!=1 else 0) for l in range(4)]).astype(np.uint8); k2,p2=dij(bl,vb,sr,free,30.0,ZF,ZV)
                    if k2>=0 and (k<0 or k2+20<k): k,path=k2,p2; gv=True
                    else: gv=False
                if k<0: continue
                pts=[(v//(N*N),(v%(N*N))%N*G+O0,(v%(N*N))//N*G+O0) for v in path]
                st=0
                for q in range(1,len(pts)):
                    if pts[q][0]!=pts[q-1][0]:
                        addvia(net,pts[q][1],pts[q][2],vd)
                run=[pts[0]]
                def flush(r):
                    if len(r)>1: addtrack(net,r[0][1:],r[-1][1:],r[0][0],w)
                for q in range(1,len(pts)):
                    if len(run)>=2 and (pts[q][0]!=run[-1][0] or abs((run[-1][1]-run[-2][1])-(pts[q][1]-run[-1][1]))>1e-6 or abs((run[-1][2]-run[-2][2])-(pts[q][2]-run[-1][2]))>1e-6): flush(run); run=[run[-1]] if pts[q][0]==run[-1][0] else []
                    elif run and pts[q][0]!=run[-1][0]: run=[]
                    run.append(pts[q])
                flush(run)
                if net=='GND' and gv: addvia(net,pts[0][1],pts[0][2],vd)
                if verbose: print(f'  {net}: {k*G:.1f} mm, breedte {w}, via {vd}')
                done=True; break
            if done: break
        if not done: print('  NIET GELUKT',net,len(cs)); return False
    return False
GONE=[]
def rip(f):
    r=[t for t in list(b.GetTracks()) if f(t)]; s={t.GetNetname() for t in r}; [b.Remove(t) for t in r]; GONE.extend(r); return s

HF=np.zeros((4,N,N),np.float32)
def prune():
    n=0
    for net in {t.GetNetname() for t in b.GetTracks()}:
        for c in clusters(net,items_net(net)):
            if not any(hasattr(o,'GetNumber') for _,_,o in c):
                for u in {o.m_Uuid.AsString():o for _,_,o in c}.values(): b.Remove(u); GONE.append(u); n+=1
    return n
def items_net(net): return [q for q in pads if q[2]==net]+[(geom(t),i,net,t) for t in b.GetTracks() if t.GetNetname()==net for i in range(4) if t.IsOnLayer(L[i])]
LOCK=set(); FONLY=set()
def ero(g):
    for e in(.085,.06,.03):
        q=g.buffer(-e)
        if not q.is_empty: return q
    return g

import cv2
ISLP=[k for k,zz in [(ps(z.Outline()),z) for z in b.Zones() if z.GetIsRuleArea()] if zz.GetZoneName()=='eiland'][0]
ISLR=ras([ISLP]).astype(bool); ISLN={'+3V3','GND','I2C_SDA','I2C_SCL'}
LEV=[1.5,1.0,.6,.5,.4,.3,.25,.2,.15]
LC={'Default':(0,0,1.5,.15),'Mid':(0,0,.6,.1)}; LCP=(.35,0,0,.35)
BL0=outside(EDGE+.02)
U13P=box(*[f(P(q.GetPosition())[k] for q in b.FindFootprintByReference('U13').Pads()) for f,k in((min,0),(min,1),(max,0),(max,1))]).buffer(.3)
def edt(r): return cv2.distanceTransform((1-r).astype(np.uint8),cv2.DIST_L2,5)*G
def soft(net,pen):
    wt,c0,wm=WC[CLS[net]]; ripped=set()
    for _ in range(250):
        its=items(); cs=clusters(net,its)
        if len(cs)<2: return True,ripped
        cs.sort(key=len); ok=False
        for wm_ in ([wm] if wm<=.15 else [wm,.2,.15]):
            vd=.6; hard=[[],[],[],[]]; hv=[]; so=[[],[],[],[]]; sv=[]; trk=[]
            for g,i,n,o in its:
                if n==net: continue
                c=max(c0,WC[CLS.get(n,'Default')][1]) if not n.startswith('#n') else .2
                if hasattr(o,'GetNumber') or n in LOCK: hard[i].append(g.buffer(c+.02,6)); hv.append(g.buffer(c+vd/2+.035,6))
                else: so[i].append(g.buffer(c+.01,6)); sv.append(g.buffer(c+vd/2+.035,6)); trk.append((g,i,n,o,c))
            for k in keep: [x.append(k) for x in hard]; hv.append(k.buffer(vd/2))
            for g,n in holes: hv.append(g.buffer(.42))
            for g,ls,nt,nv in FZ:
                if nt: [hard[i].append(g) for i in ls]
                if nv: hv.append(g.buffer(vd/2+.03))
            for t in b.GetTracks():
                if isvia(t) and t.GetNetname()==net: hv.append(Point(P(t.GetPosition())).buffer(.57))
                elif isvia(t): (hv if t.GetNetname() in LOCK else sv).append(Point(P(t.GetPosition())).buffer(.57))
            for g,i,n,o in pads:
                if n==net and o.GetDrillSize().x==0: hv.append(g.buffer(vd/2-.05))
            hw=np.stack([edt(ras(x)|BL0) for x in hard])-.03
            hwi=np.where(ISLR[None],np.minimum(hw,.1),hw); lim=np.where(ISLR,.074,wm_/2)
            bl=(hwi<lim[None]).astype(np.uint8); bl[1]=1
            if net not in ISLN: bl|=ISLR[None].astype(np.uint8)
            tw=np.minimum(wt/2,hwi); neck=np.where(ISLR[None],0,1-tw/(wt/2))
            vb=ras(hv)|outside(EDGE+.04+vd/2)
            if net in FONLY: bl[2]=1; bl[3]=1; vb[:]=1
            S=np.stack([edt(ras(x))<tw[l]+.01 if x else np.zeros((N,N),bool) for l,x in enumerate(so)]).astype(np.float32); V=ras(sv).astype(np.float32)
            lc=np.array(LC.get(CLS[net],LCP),np.float32)[:,None,None]
            sf=(S*pen+HF+2.5*neck+lc).astype(np.float32); vs=V*pen*12
            s=cs[0]; onI=net=='GND' and any(ISLP.contains(g.centroid) or U13P.contains(g.centroid) for g,_,_ in s)
            sr=np.stack([ras([ero(g) for g,i,_ in s if i==l]) for l in range(4)])
            ds=np.stack([ras([ero(g) for q in cs if q is not s for g,i,_ in q if i==l and (net!='GND' or (onI and (ISLP.contains(g.centroid) or U13P.contains(g.centroid))))]) for l in range(4)])
            if net=='GND': NP=ras([k.buffer(.7) for k in NOPL]); ds=np.stack([ds[l]|((1-vb)*(1-NP) if l!=1 else 0*vb) for l in range(4)]).astype(np.uint8)
            k,path=dij(bl,vb,sr,ds,24.0,sf,vs.astype(np.float32))
            if k<0: continue
            I=[(v//(N*N),(v%(N*N))//N,(v%(N*N))%N) for v in path]
            pts=[(l,x*G+O0,y*G+O0) for l,y,x in I]
            if len(pts)==1 and net!='GND':
                addtrack(net,pts[0][1:],(pts[0][1]+.01,pts[0][2]),pts[0][0],.2); ok=True; break
            W_=[]
            for l,y,x in I:
                w=2*tw[l,y,x]+1e-6; W_.append(next((v for v in LEV if v<=wt and v<=w),.15))
            # geen korte brede stukjes tussen smalle
            q=0
            while q<len(W_):
                e=q
                while e+1<len(W_) and W_[e+1]==W_[q] and I[e+1][0]==I[q][0]: e+=1
                L_=W_[q-1] if q and I[q-1][0]==I[q][0] else 0; R_=W_[e+1] if e+1<len(W_) and I[e+1][0]==I[q][0] else 0
                m=max(L_,R_)
                if (L_<W_[q] and R_<W_[q]) and m and (e-q)*G<1.0: 
                    for u in range(q,e+1): W_[u]=m
                    q=max(0,q-1)
                    while q>0 and W_[q-1]==m and I[q-1][0]==I[q][0]: q-=1
                    if W_[q]==m and (e-q)*G>=1.0: q=e+1
                    continue
                q=e+1
            new=[]; vias=[]; a0=0
            for q in range(1,len(pts)):
                if pts[q][0]!=pts[q-1][0]:
                    if q-1>a0: new.append((pts[a0],pts[q-1],W_[a0] if False else min(W_[a0:q])))
                    vias.append(pts[q]); a0=q; continue
                if q-1>a0:
                    d1=(I[q][1]-I[q-1][1],I[q][2]-I[q-1][2]); d0=(I[q-1][1]-I[q-2][1],I[q-1][2]-I[q-2][2])
                    if d1!=d0 or W_[q]!=W_[q-1]: new.append((pts[a0],pts[q-1],min(W_[a0:q]))); a0=q-1
            if len(pts)-1>a0: new.append((pts[a0],pts[-1],min(W_[a0:])))
            if net=='GND' and not (onI and any(ds[l,y,x] and not vb[y,x]==0 for l,y,x in I[:1])): vias.append(pts[0])
            ng=[[],[],[],[]]
            for a,z,w in new: ng[a[0]].append(LineString([a[1:],z[1:]]).buffer(w/2))
            vg=[Point(v[1:]).buffer(vd/2) for v in vias]
            U=[prep(unary_union(ng[l]+vg)) if ng[l]+vg else None for l in range(4)]; Uv=[Point(v[1:]).buffer(.15) for v in vias]
            kill={}
            for g,i,n,o,c in trk:
                if U[i] and U[i].intersects(g.buffer(c-.004)): kill[o.m_Uuid.AsString()]=(o,n)
                elif isvia(o) and any(q.distance(Point(P(o.GetPosition())))<.15+.25 for q in Uv): kill[o.m_Uuid.AsString()]=(o,n)
            for o,n in kill.values(): b.Remove(o); GONE.append(o); ripped.add(n)
            for a,z,w in new: addtrack(net,a[1:],z[1:],a[0],w)
            if kill:
                for l in range(4): HF[l]+=ras(ng[l]+vg)*.6
            for v in vias: addvia(net,v[1],v[2],vd)
            ok=True; break
        if not ok: return False,ripped
    return False,ripped
def negotiate(todo,limit=1500,tmax=3000):
    import time; t0=time.time(); q=collections.deque(todo); cnt=collections.Counter(); n=0
    while q and n<limit and time.time()-t0<tmax:
        net=q.popleft(); cnt[net]+=1; n+=1
        ok,r=soft(net,3+4*cnt[net]); 
        if not ok: print('  vast',net); q.append(net) if cnt[net]<6 else None
        for x in r:
            if x not in q: q.append(x)
        if n%20==0: prune(); print(f'  {n} stappen, {time.time()-t0:.0f}s, wachtrij {len(q)}',flush=True)
    prune(); return list(q)

def violators():
    its=items(); T=STRtree([g for g,_,_,_ in its]); r={}
    inner=board.buffer(-.3005)
    for g,i,n,o in its:
        if hasattr(o,'GetNumber'): continue
        if not inner.contains(g): r[o.m_Uuid.AsString()]=o; continue
        for j in T.query(g.buffer(.25)):
            h,k,m,q=its[j]
            if k!=i or m==n: continue
            c=max(WC[CLS[n]][1],WC[CLS.get(m,'Default')][1]) if not m.startswith('#n') else .15
            if g.distance(h)<c-.0001: r[o.m_Uuid.AsString()]=o; break
        else:
            for k in keep+[z for z,ls,nt,nv in FZ if i in ls and (nt if not isvia(o) else nv)]:
                if k.distance(g)<1e-6 and k.intersection(g).area>1e-5: r[o.m_Uuid.AsString()]=o
    ids=set(r); return rip(lambda t:t.m_Uuid.AsString() in ids),len(ids)
def tidy():
    tot=0
    for _ in range(60):
        kill=[]
        for net in {t.GetNetname() for t in b.GetTracks()}:
            own=items_net(net); T=STRtree([g for g,_,_,_ in own])
            for t in [t for t in b.GetTracks() if t.GetNetname()==net]:
                u=t.m_Uuid.AsString()
                if isvia(t):
                    p=Point(P(t.GetPosition())); la={own[j][1] for j in T.query(p) if own[j][3].m_Uuid.AsString()!=u and own[j][0].distance(p)<.01}
                    if net=='GND' and plane(p): la.add(1)
                    if len(la)<2: kill.append(t)
                else:
                    l=[i for i in range(4) if t.IsOnLayer(L[i])][0]
                    for e in(t.GetStart(),t.GetEnd()):
                        p=Point(P(e))
                        if not any(own[j][1]==l and own[j][3].m_Uuid.AsString()!=u and own[j][0].distance(p)<.001 for j in T.query(p)): kill.append(t); break
        for t in kill: b.Remove(t); GONE.append(t)
        tot+=len(kill)
        if not kill: break
    return tot

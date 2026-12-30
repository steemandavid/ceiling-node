# vp.py in - uit : extra via's naast alleenstaande via's van het accucircuit
import sys; exec(open('/tmp/claude-1000/s/099863721060/scratchpad/grid2.py').read())
def ok(net,p,q,la,w,d):
    c0=WC[CLS[net]][1]; g=LineString([p,q]).buffer(w/2); v=Point(q).buffer(d/2)
    if not board.buffer(-.4).contains(v): return False
    if any(k.distance(v)<.05 for k in keep) or any(nv_ and z.distance(v)<.05 for z,ls,nt,nv_ in FZ): return False
    if any(h.distance(Point(q))<.15+.27 for h,n in holes): return False
    for t in b.GetTracks():
        if isvia(t) and math.dist(P(t.GetPosition()),q)<.58: return False
    for h,i,n,o in its:
        if n==net:
            if hasattr(o,'GetNumber') and o.GetDrillSize().x==0 and h.distance(v)<.05: return False
            continue
        c=max(c0,WC[CLS.get(n,'Default')][1]) if not n.startswith('#n') else .2
        if n=='GND' and False: continue
        if h.distance(v)<c+.005 or (i in la and h.distance(g)<c+.005): return False
    return True
for net in('ACCU_PLUS','ACCU_MIN','VBAT','UPS_OUT','UPS_ACCU','UPS_12V'):
    vs=[P(t.GetPosition()) for t in b.GetTracks() if isvia(t) and t.GetNetname()==net]
    seen=[]
    for p in vs:
        near=[q for q in vs if math.dist(p,q)<1.6]
        its=items(); pp=Point(p)
        la={i:max([o.GetWidth()/1e6 for g,j,n,o in its if n==net and j==i and not hasattr(o,'GetNumber') and not isvia(o) and g.distance(pp)<1e-3] or [0]) for i in(0,2,3)}
        la=[i for i,w in la.items() if w>=.3]
        if len(near)>=3 or len(la)<2: continue
        n=0
        for r in(.62,.7,.8,.95,1.1,1.3):
            for a in range(24):
                q=(p[0]+r*math.cos(a*math.pi/12),p[1]+r*math.sin(a*math.pi/12))
                if n<3-len(near) and ok(net,p,q,la,.6,.6): addvia(net,*q); [addtrack(net,p,q,i,.6) for i in la]; vs.append(q); n+=1; its=items()
        print(net,[round(v,2) for v in p],'buren',len(near),'lagen',la,'erbij',n)
q15=[p for p in b.FindFootprintByReference('Q15').Pads() if p.GetNumber()=='2'][0]; p=P(q15.GetPosition()); its=items(); n=0
for r in(.9,1.0,1.1,1.2,1.35,1.5,1.7):
    for a in range(24):
        q=(p[0]+r*math.cos(a*math.pi/12),p[1]+r*math.sin(a*math.pi/12))
        if n<3 and ok('GND',p,q,[0],.5,.6): addvia('GND',*q); addtrack('GND',p,q,0,.5); n+=1; its=items()
print('Q15 GND',p,n,[(round(P(t.GetPosition())[0],2),round(P(t.GetPosition())[1],2)) for t in b.GetTracks() if isvia(t) and t.GetNetname()=='GND' and math.dist(P(t.GetPosition()),p)<1.8])
b.BuildConnectivity(); pcbnew.SaveBoard(OUT,b)

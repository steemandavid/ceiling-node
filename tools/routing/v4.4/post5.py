import sys; exec(open('/tmp/claude-1000/s/099863721060/scratchpad/grid2.py').read().replace('EDGE=.32','EDGE=.45'))
SW=['Net-(U%d-%s)'%(u,k) for k in('SW','BST') for u in(2,3,4)]; LOCK|=set(SW)
def mv(r,x,y): b.FindFootprintByReference(r).SetPosition(pcbnew.VECTOR2I(mm(x+OX),mm(y+OY)))
mv('C1',18.6,-18.8); mv('C4',-18.6,-18.8); mv('C18',-17.15,-17.35)
def lab(r,x,y): t=b.FindFootprintByReference(r).Reference(); t.SetTextAngleDegrees(0); t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); t.SetPosition(pcbnew.VECTOR2I(mm(x+OX),mm(y+OY)))
lab('U10',32.9,-19.45 if 0 else -15.65)
for d in b.GetDrawings():
    if d.GetClass()=='PCB_TEXT' and d.GetText() in('GND','5V','3V3','IO39','IO40','IO41','IO42') and abs(d.GetPosition().x/1e6-OX-17.6)<.1: y=d.GetPosition().y/1e6-OY; d.SetPosition(pcbnew.VECTOR2I(mm(10.6+OX),mm(y-(1.15 if d.GetText()=='IO42' else 0)+OY)))
pads[:]=[(ps(o.GetEffectivePolygon(L[i],pcbnew.ERROR_OUTSIDE)) if n!='#npth' else g,i,n,o) for g,i,n,o in pads]
if '--rip' in sys.argv: rip(lambda t:t.GetNetname()=='RXD0'); rip(lambda t:isvia(t) and abs(P(t.GetPosition())[0]+11.75)<.01 and abs(P(t.GetPosition())[1]-41.4)<.01)
nets=[n.GetNetname() for n in b.GetNetInfo().NetsByNetcode().values() if n.GetNetname()]
for it in range(6):
    if it: violators(); prune(); tidy()
    todo=[n for n in nets if len(clusters(n,items_net(n)))>1]; print('ronde',it,todo,flush=True)
    if not todo: break
    negotiate(todo,tmax=300)
# sporen gladstrijken: trapjes vervangen door rechte stukken waar de afstand het toelaat
def smooth():
    n0=len(b.GetTracks()); its=items(); T=STRtree([g for g,_,_,_ in its]); inner=board.buffer(-.32); tot=0
    for net in nets:
        if net in SW: continue
        for l in(0,2,3):
            seg=[t for t in b.GetTracks() if t.GetNetname()==net and not isvia(t) and t.IsOnLayer(L[l])]
            K=lambda p:(round(p[0],3),round(p[1],3)); adj=collections.defaultdict(list)
            for t in seg:
                for e in(t.GetStart(),t.GetEnd()): adj[K(P(e))].append(t)
            stop={K(P(t.GetPosition())) for t in b.GetTracks() if isvia(t) and t.GetNetname()==net}
            own=[g for g,i,n,o in pads if n==net and i==l]
            node=lambda k: len(adj[k])!=2 or k in stop or adj[k][0].GetWidth()!=adj[k][1].GetWidth()
            seen=set()
            for t in seg:
                if t.m_Uuid.AsString() in seen: continue
                ch=[t]; seen.add(t.m_Uuid.AsString()); pts=[K(P(t.GetStart())),K(P(t.GetEnd()))]
                for side in(1,0):
                    while True:
                        k=pts[-1] if side else pts[0]
                        if node(k): break
                        nx=[u for u in adj[k] if u.m_Uuid.AsString() not in seen]
                        if not nx: break
                        u=nx[0]; seen.add(u.m_Uuid.AsString()); ch.append(u); q=K(P(u.GetEnd())) if K(P(u.GetStart()))==k else K(P(u.GetStart()))
                        pts.append(q) if side else pts.insert(0,q)
                if len(pts)<3: continue
                w=t.GetWidth()/1e6; c0=WC[CLS[net]][1]
                def free(a,c):
                    g=LineString([a,c]).buffer(w/2)
                    if not inner.contains(g): return False
                    if net not in ISLN and g.intersects(ISLP): return False
                    if any(k.intersects(g) for k in keep) or any(nt and l in ls and z.intersects(g) for z,ls,nt,_ in FZ): return False
                    for j in T.query(g.buffer(.25)):
                        h,i,m,o=its[j]
                        if i!=l or m==net: continue
                        if g.distance(h)<(max(c0,WC[CLS.get(m,'Default')][1]) if not m.startswith('#n') else .2)+.003: return False
                    return True
                chid={u.m_Uuid.AsString() for u in ch}; og=[LineString([a,c]).buffer(w/2) for a,c in zip(pts,pts[1:])]
                oth=[(g,o) for g,i_,n,o in its if n==net and i_==l and o.m_Uuid.AsString() not in chid and g.distance(LineString(pts))<w/2+1e-3]
                def touch(gs,ps_): return [any(gg.distance(q)<1e-4 for q in anch(o) for gg in gs) or any(g.distance(Point(q))<1e-4 for q in ps_) for g,o in oth]
                t0=touch(og,pts); forced=set(); A0=[q for g,o in oth for q in anch(o) if any(gg.distance(q)<5e-4 for gg in og)]
                for (g,o),x_ in zip(oth,t0):
                    if not x_: continue
                    for q in anch(o):
                        if any(gg.distance(q)<1e-4 for gg in og): forced.add(min(range(len(pts)),key=lambda k:q.distance(Point(pts[k]))))
                    if hasattr(o,'GetNumber'):
                        ins=[k for k in range(len(pts)) if g.distance(Point(pts[k]))<1e-4]
                        if ins and not(0 in ins or len(pts)-1 in ins): forced.add(ins[len(ins)//2])
                new=[pts[0]]; i=0
                while i<len(pts)-1:
                    j=min([k for k in forced if k>i]+[len(pts)-1])
                    while j>i+1:
                        ln=LineString([pts[i],pts[j]])
                        if max(ln.distance(Point(q)) for q in pts[i:j+1])<.3 and free(pts[i],pts[j]) : break
                        j-=1
                    new.append(pts[j]); i=j
                if len(new)<len(pts) and all(y or not x_ for x_,y in zip(t0,touch([LineString([a,c]).buffer(w/2) for a,c in zip(new,new[1:])],new))) and all(LineString(new).distance(q)<w/2-.01 or LineString(pts).distance(q)>=w/2-.01 for q in A0) and all(LineString(new).distance(q)<w/2+4e-4 for q in A0):
                    tot+=len(pts)-len(new)
                    for u in ch: b.Remove(u); GONE.append(u)
                    for a,c in zip(new,new[1:]): addtrack(net,a,c,l,w)
                    its=[q for q in its if not(q[2]==net and q[1]==l and not hasattr(q[3],'GetNumber') and not isvia(q[3]))]+[(geom(u),l,net,u) for u in b.GetTracks() if u.GetNetname()==net and not isvia(u) and u.IsOnLayer(L[l])]; T=STRtree([g for g,_,_,_ in its])
    print('gladgestreken',tot,'segmenten',n0,'->',len(b.GetTracks()),flush=True)
pcbnew.SaveBoard(OUT+'.pre',b); smooth(); v,c=violators(); prune(); tidy(); todo=[n for n in nets if len(clusters(n,items_net(n)))>1]; print('na gladstrijken',c,todo)
if todo: negotiate(todo,tmax=300)
print('open',[n for n in nets if len(clusters(n,items_net(n)))>1]); pcbnew.SaveBoard(OUT,b)

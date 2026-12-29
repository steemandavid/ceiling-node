import sys; exec(open('/tmp/claude-1000/s/099863721060/scratchpad/grid2.py').read().replace('EDGE=.32','EDGE=.45'))
SW=['Net-(U%d-%s)'%(u,k) for k in('SW','BST') for u in(2,3,4)]+['Net-(D24-A)']; LOCK|=set(SW)
pads[:]=[(ps(o.GetEffectivePolygon(L[i],pcbnew.ERROR_OUTSIDE)) if n!='#npth' else g,i,n,o) for g,i,n,o in pads]
nets=[n.GetNetname() for n in b.GetNetInfo().NetsByNetcode().values() if n.GetNetname()]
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
def heal():
    n_=0
    for net in sorted({t.GetNetname() for t in b.GetTracks()}):
        for l in(0,2,3):
            own=[(g,o) for g,i,n,o in items_net(net) if i==l]; add=[]
            uid=lambda o:o.m_Uuid.AsString()
            for g,o in own:
                if hasattr(o,'GetNumber') or isvia(o): continue
                for p,far in zip(anch(o),anch(o)[::-1]):
                    ct=[(h,q) for h,q in own if uid(q)!=uid(o) and (h.distance(p)<1e-4 or any(g.distance(a)<1e-4 for a in anch(q)))]
                    if any((hasattr(q,'GetNumber') or isvia(q)) and h.distance(p)<1e-4 or any(a.distance(p)<1e-3 for a in anch(q)) for h,q in ct): continue
                    # onderdelen die aan het andere uiteinde hangen niet meetellen
                    reach=[far]; R=set()
                    for _ in range(4):
                        for h,q in own:
                            if uid(q) in R or uid(q)==uid(o) or hasattr(q,'GetNumber'): continue
                            if any(a.distance(r)<1e-3 for a in anch(q) for r in reach): R.add(uid(q)); reach+=anch(q)
                    c=[(p.distance(a),a) for h,q in ct if uid(q) not in R for a in ([a for a in anch(q)] if hasattr(q,'GetNumber') or isvia(q) else [LineString(anch(q)).interpolate(LineString(anch(q)).project(p))] if q.GetLength()>0 else anch(q))]
                    if c:
                        d,a=min(c,key=lambda x:x[0])
                        if 1e-3<=d<.8: add.append((p,a,o.GetWidth()/1e6))
            for p,a,w in add: addtrack(net,(p.x,p.y),(a.x,a.y),l,min(w,.5)); n_+=1
    print('gaatjes gedicht',n_)

LOCK|={'USB_DP','USB_DM'}; SW+=['USB_DP','USB_DM']
bad=lambda:[n for n in nets if len(clusters(n,items_net(n)))>1]
def widen():
    its=items(); T=STRtree([g for g,_,_,_ in its]); inner=board.buffer(-.36); n_=0; mm_=0
    for t in sorted([t for t in b.GetTracks() if not isvia(t)],key=lambda t:-t.GetLength()):
        net=t.GetNetname(); W0,c0,_=WC[CLS[net]]; w=t.GetWidth()/1e6
        if net in('USB_DP','USB_DM') or w>=W0-.001 or t.GetLength()<1e4: continue
        l=[i for i in range(4) if t.IsOnLayer(L[i])][0]; ln=LineString([P(t.GetStart()),P(t.GetEnd())])
        if ISLP.intersects(ln): continue
        for v in [W0]+[x for x in(1.2,1.0,.8,.6,.5,.4,.3,.25,.2) if w+.01<x<W0]:
            g=ln.buffer(v/2)
            if not inner.contains(g) or any(k.intersects(g) for k in keep) or any(nt and l in ls and z.intersects(g) for z,ls,nt,_ in FZ): continue
            if any(its[j][1]==l and its[j][2]!=net and its[j][0].distance(g)<(max(c0,WC[CLS.get(its[j][2],'Default')][1]) if not its[j][2].startswith('#n') else .2)+.002 for j in T.query(g.buffer(.25))): continue
            t.SetWidth(mm(v)); n_+=1; mm_+=ln.length
            its=[q if q[3].m_Uuid.AsString()!=t.m_Uuid.AsString() else (g,l,net,t) for q in its]; T=STRtree([g_ for g_,_,_,_ in its]); break
    print('verbreed',n_,round(mm_,1),'mm',flush=True)



ng=[(geom(t),i,t) for t in b.GetTracks() if t.GetNetname()=='GND' and not isvia(t) for i in range(4) if t.IsOnLayer(L[i])]+[(g,i,o) for g,i,n,o in pads if n=='GND' and i!=1]
print('losse massavias weg',len([1 for _ in [0]]),rip(lambda t:isvia(t) and t.GetNetname()=='GND' and not any(g.distance(geom(t))<.02 for g,_,_ in ng)))
def pl(net,l,w,*p): [addtrack(net,a,c,l,w) for a,c in zip(p,p[1:])]
SWN='Net-(U4-SW)'; BS='Net-(U4-BST)'; FB='Net-(U4-FB)'
rip(lambda t:t.GetNetname() in(SWN,BS,FB)); LOCK.add(FB); SW.append(FB)
pl(SWN,0,.8,(-17.5,-20.4),(-19.6,-20.4)); pl(SWN,0,.8,(-17.95,-17.35),(-19.4,-17.35))
pl(BS,0,.3,(-17.34,-19.45),(-17.0,-18.5),(-16.38,-17.6))
pl(FB,0,.2,(-15.06,-19.45),(-14.6,-18.6),(-14.6,-17.93),(-14.8,-17.93),(-15.5,-17.23),(-15.5,-16.5),(-16.2,-15.8),(-16.5,-15.8))
LOC=box(-40,18,-32.5,31.5)
rip(lambda t:t.GetNetname() in('Net-(J1-Pin_1)','Net-(J2-Pin_1)','Net-(J2-Pin_2)','ROOK_IN','PIR_OUT','PIR_5V','Net-(D4-A)','UPS_12V','UPS_ACCU') or (t.GetNetname()=='UPS_OUT' and not LOC.contains(geom(t))))
rip(lambda t:t.GetNetname()=='VBAT' and geom(t).intersects(unary_union([box(-5.5,-19,5,-15)])))
MINE={t.m_Uuid.AsString() for t in b.GetTracks() if t.GetNetname() in(SWN,BS,FB)}
its=items(); mg=[(g,i,n) for g,i,n,o in its if (not hasattr(o,'GetNumber') and o.m_Uuid.AsString() in MINE) or (hasattr(o,'GetNumber') and o.GetParentFootprint().GetReference() in('L3','C18','U4','R53','R54','C20','R24','C68','Q13','Q14','R55','R56','R57'))]
def hits(t):
    if t.m_Uuid.AsString() in MINE: return False
    g=geom(t); n=t.GetNetname()
    return any(t.IsOnLayer(L[i]) and m!=n and h.distance(g)<.16 for h,i,m in mg) or (isvia(t) and any(i==0 and m==n and h.distance(g)<.01 for h,i,m in mg if n!='GND' or True))
print('geruimd',rip(hits)); print('sperzone',violators()); print('snoei',prune())
for it in range(9):
    if it: violators(); prune()
    td=sorted(bad(),key=lambda n:-WC[CLS[n]][0]); print('ronde',it,td,flush=True)
    if not td: break
    negotiate(td,tmax=700); pcbnew.SaveBoard(OUT,b)
heal(); smooth(); heal(); widen(); print('open',bad(),violators(),bad()); pcbnew.SaveBoard(OUT,b)

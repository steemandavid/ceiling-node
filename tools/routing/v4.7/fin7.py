import sys; exec(open('/tmp/claude-1000/s/099863721060/scratchpad/grid2.py').read())
pass
# extra via's naast elke via in de voedingssporen
na=0; nv=0
for net in sorted({t.GetNetname() for t in b.GetTracks() if WC[CLS[t.GetNetname()]][0]>=1.0}):
    c0=WC[CLS[net]][1]; its=items(); ob=[[],[],[],[]]; vo=[]
    for g,i,n,o in its:
        if n==net:
            if hasattr(o,'GetNumber') and o.GetDrillSize().x==0: vo.append(g.buffer(.25))
            continue
        c=max(c0,WC[CLS.get(n,'Default')][1]) if not n.startswith('#n') else .2
        ob[i].append(g.buffer(c+.33)); vo.append(g.buffer(c+.33))
    for k in keep: [x.append(k.buffer(.33)) for x in ob]; vo.append(k.buffer(.33))
    for g,ls,nt,nv_ in FZ:
        if nt: [ob[i].append(g.buffer(.33)) for i in ls]
        if nv_: vo.append(g.buffer(.33))
    for g,n in holes: vo.append(g.buffer(.45))
    vb=ras(vo)|outside(EDGE+.35)|ISLR.astype(np.uint8); bl=np.stack([ras(x)|outside(EDGE+.33) for x in ob])
    allv=[P(t.GetPosition()) for t in b.GetTracks() if isvia(t)]
    for t in [t for t in b.GetTracks() if isvia(t) and t.GetNetname()==net]:
        p=P(t.GetPosition()); nv+=1; ok_=0; pp=Point(p)
        la={i:max([o.GetWidth()/1e6 for g,i2,n,o in its if n==net and i2==i and not hasattr(o,'GetNumber') and not isvia(o) and g.distance(pp)<1e-3] or [0]) for i in range(4) if i!=1}
        la=[i for i,w in la.items() if w>=.5]
        if len(la)<2: continue
        for a in range(8):
            q=(p[0]+.75*math.cos(a*math.pi/4),p[1]+.75*math.sin(a*math.pi/4))
            if vb[ix(q[1]),ix(q[0])] or any(math.hypot(q[0]-x,q[1]-y)<.6 for x,y in allv): continue
            if any(bl[i][ix(p[1]+(q[1]-p[1])*s/8),ix(p[0]+(q[0]-p[0])*s/8)] for i in la for s in range(9)): continue
            addvia(net,*q); allv.append(q); [addtrack(net,p,q,i,.6) for i in la]; na+=1; ok_+=1
            if ok_==2: break
print('extra voedingsvias',na,'bij',nv)
gc=b.FindNet('GND').GetNetCode()
for z in [z for z in b.Zones() if not z.GetIsRuleArea()]: b.Remove(z); GONE.append(z)
for l,nm in((pcbnew.F_Cu,'GND_F'),(pcbnew.In1_Cu,'GND_In1'),(pcbnew.In2_Cu,'GND_In2'),(pcbnew.B_Cu,'GND_B')):
    z=pcbnew.ZONE(b); ls=pcbnew.LSET(); ls.AddLayer(l); z.SetLayerSet(ls); z.SetZoneName(nm); o=z.Outline(); o.NewOutline()
    for a in range(180): o.Append(pcbnew.VECTOR2I(mm(49.4*math.cos(math.radians(2*a))+OX),mm(49.4*math.sin(math.radians(2*a))+OY)))
    z.SetNetCode(gc); z.SetLocalClearance(mm(.2)); z.SetMinThickness(mm(.2)); z.SetThermalReliefGap(mm(.25)); z.SetThermalReliefSpokeWidth(mm(.4)); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); b.Add(z)
its=items(); hv=[]
for g,i,m,o in its:
    if m=='GND' and not hasattr(o,'GetNumber'): continue
    hv.append(g.buffer(.3+(.2 if m!='GND' else 0)+.02,4))
for g,_ in holes: hv.append(g.buffer(.45))
for t in b.GetTracks():
    if isvia(t): hv.append(Point(P(t.GetPosition())).buffer(1.0))
for k in keep: hv.append(k.buffer(.5))
for g,ls,nt,nv_ in FZ:
    if nv_: hv.append(g.buffer(.33))
hv.append(ISLP.buffer(.5)); vb=ras(hv)|outside(.8); ns=0; pl=[]
for y in np.arange(-48,48.1,.8):
    for x in np.arange(-48,48.1,.8):
        if vb[ix(y),ix(x)] or any((x-a)**2+(y-c)**2<2.3**2 for a,c in pl): continue
        pl.append((x,y)); addvia('GND',x,y); ns+=1
print('stikvias',ns)
for p in b.FindFootprintByReference('J4').Pads():
    if p.GetNetname()=='GND' and p.GetNumber() in('A1','B12','A12','B1'): p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
b.SetLayerType(pcbnew.In1_Cu,pcbnew.LT_POWER)
ds=b.GetDesignSettings(); ds.m_CopperEdgeClearance=mm(.36); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); ds.m_CopperEdgeClearance=mm(.299); b.BuildConnectivity(); print('open',b.GetConnectivity().GetUnconnectedCount(False)); pcbnew.SaveBoard(OUT,b)
# breedtes
for net in sorted({t.GetNetname() for t in b.GetTracks()},key=lambda n:-WC[CLS[n]][0]):
    if WC[CLS[net]][0]<.5 or net=='GND': continue
    h=collections.Counter()
    for t in b.GetTracks():
        if t.GetNetname()==net and not isvia(t): h[round(t.GetWidth()/1e6,2)]+=t.GetLength()/1e6
    print(f'{net:20s}',{k:round(v,1) for k,v in sorted(h.items(),reverse=True)})

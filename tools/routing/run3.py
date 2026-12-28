import sys; exec(open('/tmp/claude-1000/s/099863721060/scratchpad/finish.py').read())
TG={'Ingang':1.6,'V12':1.4,'V5':1.0,'Mid':.5}
# verbreden
its=items(); T=STRtree([g for g,_,_,_ in its]); ins=board.buffer(-.33); n=0
NW={}
cand=[t for t in b.GetTracks() if not isvia(t) and CLS[t.GetNetname()] in TG and t.GetNetname()!='GND']
for t in cand:
    net=t.GetNetname(); lay=[i for i in range(4) if t.IsOnLayer(L[i])][0]; line=LineString([P(t.GetStart()),P(t.GetEnd())]); w=t.GetWidth()/1e6; c0=WC[CLS[net]][1]
    lim=TG[CLS[net]]
    for j in T.query(line.buffer(1.3)):
        g,i,m,o=its[j]
        if i!=lay or m==net: continue
        c=max(c0,WC[CLS.get(m,'Default')][1]) if not m.startswith('#n') else .2
        extra=0
        if m in CLS and CLS[m] in TG and not hasattr(o,'GetNumber') and not isvia(o): # ook buur kan verbreden: verwerk met actuele breedte
            u=NW.get(o.m_Uuid.AsString(),0); extra=max(0,(u-o.GetWidth()/1e6)/2) if u else 0
        lim=min(lim,2*(g.distance(line)-extra-c-.01))
    for k in keep: lim=min(lim,2*k.distance(line))
    for k,ls,nt,_ in FZ:
        if nt and lay in ls: lim=min(lim,2*k.distance(line)-.01)
    lim=min(lim,2*ins.boundary.distance(line))
    lim=math.floor(lim*20)/20
    if lim>w: NW[t.m_Uuid.AsString()]=lim; n+=1
for t in cand:
    u=NW.get(t.m_Uuid.AsString())
    if u: t.SetWidth(mm(u))
print('verbreed',n,'van',len(cand))
# vlakken
gc=b.FindNet('GND').GetNetCode()
for z in [z for z in b.Zones() if not z.GetIsRuleArea()]: b.Remove(z); GONE.append(z)
for l,nm in((pcbnew.F_Cu,'GND_F'),(pcbnew.In1_Cu,'GND_In1'),(pcbnew.In2_Cu,'GND_In2'),(pcbnew.B_Cu,'GND_B')):
    z=pcbnew.ZONE(b); ls=pcbnew.LSET(); ls.AddLayer(l); z.SetLayerSet(ls); z.SetZoneName(nm); o=z.Outline(); o.NewOutline()
    for a in range(180): o.Append(pcbnew.VECTOR2I(mm(49.4*math.cos(math.radians(2*a))+OX),mm(49.4*math.sin(math.radians(2*a))+OY)))
    z.SetNetCode(gc); z.SetLocalClearance(mm(.2)); z.SetMinThickness(mm(.2)); z.SetThermalReliefGap(mm(.25)); z.SetThermalReliefSpokeWidth(mm(.4)); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); b.Add(z)
# stikvia's
its=items(); hv=[]
for g,i,m,o in its:
    if m=='GND' and not hasattr(o,'GetNumber'): continue
    hv.append(g.buffer(.3+(.2 if m!='GND' else 0)+.02,4))
for g,_ in holes: hv.append(g.buffer(.45))
for t in b.GetTracks():
    if isvia(t): hv.append(Point(P(t.GetPosition())).buffer(1.1))
for k in keep: hv.append(k.buffer(.5))
hv+= [box(41.5,-17.8,48.8,-8.4),Point(-31.11,0).buffer(1.5)]+[Point(sx*26.7,sy*12.5).buffer(3.8) for sx in(-1,1) for sy in(-1,1)]
vb=ras(hv)|outside(.8); ns=0; placed=[]
for y in np.arange(-48,48.1,1.0):
    for x in np.arange(-48,48.1,1.0):
        if vb[ix(y),ix(x)] or any((x-a)**2+(y-c)**2<2.4**2 for a,c in placed): continue
        placed.append((x,y)); addvia('GND',x,y); ns+=1
print('stikvias',ns)
for r,ns_ in(('J4',('A1','B12','A12','B1')),('C41',('2',))):
    for p in b.FindFootprintByReference(r).Pads():
        if p.GetNumber() in ns_ and p.GetNetname()=='GND': p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
ds=b.GetDesignSettings(); old=ds.m_CopperEdgeClearance; ds.m_CopperEdgeClearance=mm(.36)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); ds.m_CopperEdgeClearance=mm(.3); b.BuildConnectivity(); print('open',b.GetConnectivity().GetUnconnectedCount(False)); pcbnew.SaveBoard(OUT,b)

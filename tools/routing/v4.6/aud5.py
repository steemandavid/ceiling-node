import sys; sys.argv=['x',sys.argv[1],'-','/dev/null']; exec(open('/tmp/claude-1000/s/099863721060/scratchpad/grid2.py').read())
for net in [n for k in('Ingang','V12','V1') for n in KL[k]]:
    tot=0; nar=[]
    for l in(0,2,3):
        its=[(g,o) for g,i,n,o in items_net(net) if i==l]
        if not its: continue
        U=unary_union([g for g,_ in its]); padU=unary_union([g for g,o in its if hasattr(o,'GetNumber')]) if its else None
        E=U.buffer(-.29).buffer(.30)
        for g,o in its:
            if hasattr(o,'GetNumber') or isvia(o) or o.GetLength()==0: continue
            ln=LineString(anch(o)); tot+=ln.length; r=ln.difference(E).difference(padU)
            for q in (r.geoms if hasattr(r,'geoms') else [r]):
                if q.length>.05: nar.append((q,L[l]))
    M=unary_union([q.buffer(.05) for q,_ in nar]) if nar else None
    ps_=[] if M is None else sorted([(round(g.area/.1,1),tuple(round(v,1) for v in g.centroid.coords[0])) for g in (M.geoms if hasattr(M,'geoms') else [M])],reverse=True)
    print(f'{net:16s} lengte {tot:6.1f} mm, smaller dan 0,6: {sum(p[0] for p in ps_):5.1f} mm',ps_[:4])
sw=['Net-(U%d-SW)'%k for k in(2,3,4)]
for n in sw+['USB_DP','USB_DM']: print(n,[ (b.GetLayerName(L[l]),round(sum(t.GetLength() for t in b.GetTracks() if t.GetNetname()==n and not isvia(t) and t.IsOnLayer(L[l]))/1e6,1)) for l in range(4)],'vias',sum(isvia(t) and t.GetNetname()==n for t in b.GetTracks()))
print('In1 sporen',sum(not isvia(t) and t.IsOnLayer(pcbnew.In1_Cu) for t in b.GetTracks()),[ (z.GetZoneName(),z.GetFilledPolysList(l).OutlineCount(),round(z.GetFilledArea()/1e12)) for z in b.Zones() if not z.GetIsRuleArea() for l in [z.GetLayer()]])

# w18.py in uit : via die in soldeervlak J10-3 valt weg, losse eindjes weg, massavlakken opnieuw vullen
import sys,pcbnew; IN,OUT=sys.argv[1:3]; b=pcbnew.LoadBoard(IN); G=[]; mm=lambda v:int(round(v*1e6)); V=pcbnew.VECTOR2I
j=b.FindFootprintByReference('J10')
for t in list(b.GetTracks()):
    if t.Type()==pcbnew.PCB_VIA_T:
        for p in j.Pads():
            if p.GetNetname()==t.GetNetname() and (t.GetPosition()-p.GetPosition()).EuclideanNorm()<.85e6:
                q=t.GetPosition(); print('via',t.GetNetname(),q); b.Remove(t); G.append(t)
                for l in(pcbnew.F_Cu,pcbnew.In2_Cu,pcbnew.B_Cu):
                    if any(s.Type()!=pcbnew.PCB_VIA_T and s.IsOnLayer(l) and q in(s.GetStart(),s.GetEnd()) for s in b.GetTracks()):
                        n=pcbnew.PCB_TRACK(b); n.SetStart(q); n.SetEnd(p.GetPosition()); n.SetLayer(l); n.SetWidth(mm(.2)); n.SetNet(p.GetNet()); b.Add(n)
                break
los=sys.argv[3:]
for t in list(b.GetTracks()):
    if t.m_Uuid.AsString() in los: print('los weg',t.GetNetname(),t.GetLayerName(),t.GetStart(),t.GetEnd(),t.GetWidth()); b.Remove(t); G.append(t)
for net,l,a,c,w in(('+5V',pcbnew.In2_Cu,(158.2,88.25),(157.5,88.1),1.0),('ROOK',pcbnew.B_Cu,(142.5,90.75),(142.55,90.5),.2)):   # rechtstreeks verbinden waar ze elkaar enkel overlapten
    n=pcbnew.PCB_TRACK(b); n.SetStart(V(mm(a[0]),mm(a[1]))); n.SetEnd(V(mm(c[0]),mm(c[1]))); n.SetLayer(l); n.SetWidth(mm(w)); n.SetNet(b.FindNet(net)); b.Add(n)
ds=b.GetDesignSettings(); ds.m_CopperEdgeClearance=mm(.36); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); ds.m_CopperEdgeClearance=mm(.299)
b.BuildConnectivity(); print('open',b.GetConnectivity().GetUnconnectedCount(False)); pcbnew.SaveBoard(OUT,b)

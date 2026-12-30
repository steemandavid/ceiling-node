import pcbnew,math
b=pcbnew.LoadBoard('E/h7.kicad_pcb'); P=lambda v:(v.x/1e6-150,v.y/1e6-120); G=[]
for t in list(b.GetTracks()):
    if t.GetNetname()!='+12V_IN': continue
    if t.Type()==pcbnew.PCB_VIA_T: h=math.dist(P(t.GetPosition()),(25.92,-14.92))<.02
    else: h=t.GetLength()<8e5 and min(math.dist(P(t.GetStart()),(25.92,-14.92)),math.dist(P(t.GetEnd()),(25.92,-14.92)))<.02
    if h: b.Remove(t); G.append(t)
p=[p for p in b.FindFootprintByReference('J3').Pads() if p.GetNumber()=='2'][0]
f=getattr(p,'SetLocalThermalSpokeWidthOverride',None) or p.SetThermalSpokeWidth; f(int(1.0e6))
b.BuildConnectivity(); print('open',b.GetConnectivity().GetUnconnectedCount(False)); pcbnew.SaveBoard('E/h8.kicad_pcb',b)

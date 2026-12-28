import pcbnew,subprocess,re,sys,json
A,Z=sys.argv[1:3]; mm=lambda v:int(round(v*1e6))
b=pcbnew.LoadBoard(A); f=b.FindFootprintByReference('L3'); o=pcbnew.LoadBoard(sys.argv[3]).FindFootprintByReference('L3').Reference()
f.Reference().SetPosition(o.GetPosition()); f.Reference().SetTextAngle(o.GetTextAngle()); pcbnew.SaveBoard(Z,b)
def drc():
    subprocess.run(['kicad-cli','pcb','drc','--severity-all','--format','json','-o','/tmp/claude-1000/s/099863721060/scratchpad/B/x.json',Z],capture_output=True); return json.load(open('/tmp/claude-1000/s/099863721060/scratchpad/B/x.json'))
bad=set(); tot=0
for it in range(40):
    d=drc(); u={i['uuid'] for v in d['violations'] if v['type'] in('track_dangling','via_dangling') for i in v['items']}-bad
    if not u: break
    b=pcbnew.LoadBoard(Z); keep=[]; n0=b.GetConnectivity().GetUnconnectedCount(False)
    for t in list(b.GetTracks()):
        if t.m_Uuid.AsString() in u:
            b.Remove(t); b.BuildConnectivity(); keep.append(t)
            if b.GetConnectivity().GetUnconnectedCount(False)>n0: b.Add(t); b.BuildConnectivity(); bad.add(t.m_Uuid.AsString())
            else: tot+=1
    pcbnew.SaveBoard(Z,b)
b=pcbnew.LoadBoard(Z); ds=b.GetDesignSettings(); ds.m_CopperEdgeClearance=mm(.36); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); ds.m_CopperEdgeClearance=mm(.299); b.BuildConnectivity(); pcbnew.SaveBoard(Z,b)
print('opgeruimd',tot,'behouden',len(bad),'open',b.GetConnectivity().GetUnconnectedCount(False))

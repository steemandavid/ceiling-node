import pcbnew,subprocess,json,sys,shutil
A,Z=sys.argv[1:3]; W='E/ceiling-node-v4/ceiling-node-v4.kicad_pcb'; shutil.copy(A,W); shutil.copy('E/klas.kicad_pro',W[:-3]+'pro'); bad=set(); tot=0
for it in range(30):
    subprocess.run(['kicad-cli','pcb','drc','--severity-all','--format','json','-o','E/x.json',W],capture_output=True); d=json.load(open('E/x.json'))
    u={i['uuid'] for v in d['violations'] if v['type'] in('track_dangling','via_dangling') for i in v['items']}-bad
    if not u: break
    json.dump([list(u),list(bad)],open('E/u.json','w')); r=subprocess.run(['python3','dang1.py',W],capture_output=True,text=True); q=json.load(open('E/u.json')); bad=set(q[0]); tot+=q[1]; shutil.copy('E/klas.kicad_pro',W[:-3]+'pro')
b=pcbnew.LoadBoard(W); ds=b.GetDesignSettings(); ds.m_CopperEdgeClearance=int(.36e6); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); ds.m_CopperEdgeClearance=int(.299e6); b.BuildConnectivity(); print('verwijderd',tot,'houden',len(bad),'open',b.GetConnectivity().GetUnconnectedCount(False)); pcbnew.SaveBoard(Z,b)

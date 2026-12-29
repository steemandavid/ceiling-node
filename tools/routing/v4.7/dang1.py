import pcbnew,json,sys
u,bad=map(set,json.load(open('E/u.json'))); tot=0; W=sys.argv[1]
b=pcbnew.LoadBoard(W); b.BuildConnectivity(); n0=b.GetConnectivity().GetUnconnectedCount(False); k=[]
for t in list(b.GetTracks()):
    if t.m_Uuid.AsString() in u:
        b.Remove(t); b.BuildConnectivity(); k.append(t)
        if b.GetConnectivity().GetUnconnectedCount(False)>n0: b.Add(t); b.BuildConnectivity(); bad.add(t.m_Uuid.AsString())
        else: tot+=1
pcbnew.SaveBoard(W,b); json.dump([list(bad),tot],open('E/u.json','w'))

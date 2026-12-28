import pcbnew,json,sys
F=sys.argv[1]; d=json.load(open(sys.argv[2])); u={i['uuid'] for v in d['violations'] if v['type'] in('track_dangling','via_dangling') for i in v['items']}
b=pcbnew.LoadBoard(F); r=[t for t in b.GetTracks() if t.m_Uuid.AsString() in u and (t.Type()==pcbnew.PCB_VIA_T or t.GetLength()<1.2e6)]
[b.Remove(t) for t in r]; print(len(r)); pcbnew.SaveBoard(F,b)

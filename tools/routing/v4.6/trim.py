# trim.py in uit : resterende stompjes inkorten tot het laatste contactpunt; overbodige via's vervangen
import pcbnew,sys,json,subprocess,shutil,math
from shapely.geometry import LineString,Point
A,Z=sys.argv[1:3]; W='E/ceiling-node-v4/ceiling-node-v4.kicad_pcb'; shutil.copy(A,W); shutil.copy('E/klas.kicad_pro',W[:-3]+'pro')
def drc():
    subprocess.run(['kicad-cli','pcb','drc','--severity-all','--format','json','-o','E/x.json',W],capture_output=True); d=json.load(open('E/x.json'))
    return {i['uuid'] for v in d['violations'] if v['type'] in('track_dangling','via_dangling') for i in v['items']}
u=drc(); b=pcbnew.LoadBoard(W); P=lambda v:(v.x/1e6,v.y/1e6); V=lambda p:pcbnew.VECTOR2I(int(round(p[0]*1e6)),int(round(p[1]*1e6))); KEEP=[]
via=lambda t:t.Type()==pcbnew.PCB_VIA_T
for t in list(b.GetTracks()):
    if t.m_Uuid.AsString() not in u: continue
    net=t.GetNetCode(); oth=[o for o in b.GetTracks() if o.GetNetCode()==net and o.m_Uuid.AsString()!=t.m_Uuid.AsString()]
    if via(t):
        c=P(t.GetPosition()); r=t.GetWidth(pcbnew.F_Cu)/2e6; hit=[o for o in oth if not via(o) and LineString([P(o.GetStart()),P(o.GetEnd())]).distance(Point(c))<r+o.GetWidth()/2e6]
        ls={o.GetLayer() for o in hit}; print('via',t.GetNetname(),[b.GetLayerName(l) for l in ls],len(hit))
        if len(ls)==1:
            for o in hit:
                e=min((P(o.GetStart()),P(o.GetEnd())),key=lambda p:math.dist(p,c))
                if math.dist(e,c)>1e-3: n=pcbnew.PCB_TRACK(b); n.SetStart(V(e)); n.SetEnd(V(c)); n.SetLayer(o.GetLayer()); n.SetWidth(o.GetWidth()); n.SetNet(t.GetNet()); b.Add(n)
            b.Remove(t); KEEP.append(t)
        continue
    a,c=P(t.GetStart()),P(t.GetEnd()); ln=LineString([a,c]); w=t.GetWidth()/2e6; cs=[]
    G=[]
    for o in oth:
        if via(o): G.append((Point(P(o.GetPosition())),o.GetWidth(pcbnew.F_Cu)/2e6))
        elif o.GetLayer()==t.GetLayer(): G.append((LineString([P(o.GetStart()),P(o.GetEnd())]) if o.GetLength() else Point(P(o.GetStart())),o.GetWidth()/2e6))
    pd=[p for p in b.GetPads() if p.GetNetCode()==net and p.IsOnLayer(t.GetLayer())]
    for p in pd: G.append((Point(P(p.GetPosition())),min(p.GetSize().x,p.GetSize().y)/2e6))
    for g,r in G:
        if g.distance(ln)<r+w-1e-3:
            from shapely.ops import nearest_points
            q=nearest_points(ln,g)[0]; cs.append((ln.project(q),(q.x,q.y)))
    cs.sort(); 
    if len(cs)<2: print('?',t.GetNetname(),len(cs)); continue
    print('spoor',t.GetNetname(),round(ln.length,2),'->',round(cs[-1][0]-cs[0][0],2)); t.SetStart(V(cs[0][1])); t.SetEnd(V(cs[-1][1]))
b.BuildConnectivity(); print('open',b.GetConnectivity().GetUnconnectedCount(False)); pcbnew.SaveBoard(Z,b)

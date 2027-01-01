# snoei.py in - uit : verwijdert dode takken (ook met dubbele via's en lusjes) die geen soldeervlak meer voeden
import sys; exec(open('/tmp/claude-1000/s/099863721060/scratchpad/grid2.py').read())
import networkx as nx
tot=collections.Counter(); mmw=collections.Counter()
def graaf(net):
    own=items_net(net); G_=nx.Graph(); uid=lambda o:o.m_Uuid.AsString(); obj={}
    for g,i,n,o in own: obj[uid(o)]=o; G_.add_node(uid(o))
    T=STRtree([g for g,_,_,_ in own])
    for k,(g,i,_,o) in enumerate(own):
        for j in T.query(g):
            h,i2,_,q=own[j]
            if i2==i and uid(q)!=uid(o) and (any(h.distance(a)<1e-4 for a in anch(o)) or any(g.distance(a)<1e-4 for a in anch(q))): G_.add_edge(uid(o),uid(q))
    return G_,obj
for net in sorted({t.GetNetname() for t in b.GetTracks()}):
    if net not in('+12V','+12V_IN','+3V3','+5V','ADC_12V'): continue   # enkel netten waarvan onderdelen vervielen
    for _ in range(200):
        G_,obj=graaf(net); pad={u for u,o in obj.items() if hasattr(o,'GetNumber')}
        if len(pad)<2: kill=set(obj)-pad
        else:
            kill=set(); art=set(nx.articulation_points(G_))
            for blk in nx.biconnected_components(G_):
                a=blk&art
                if len(a)<=1 and not (blk-a)&pad: kill|=blk-a
        if not kill: break
        for u in kill:
            t=obj[u]; tot[net]+=1
            if not isvia(t): mmw[net]+=t.GetLength()/1e6
            b.Remove(t); GONE.append(t)
print('weg',dict(tot)); print('mm',{k:round(v,1) for k,v in mmw.items()})
nets=[n.GetNetname() for n in b.GetNetInfo().NetsByNetcode().values() if n.GetNetname()]
print('open',[n for n in nets if len(clusters(n,items_net(n)))>1]); b.BuildConnectivity(); pcbnew.SaveBoard(OUT,b)

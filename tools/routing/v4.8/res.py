import pcbnew,sys,math,numpy as np,collections
# weerstand tussen twee pads over sporen en via's (zonder vlakken)
RHO=1.72e-5*1.1 # ohm mm, warm
TH={0:.035,1:.0152,2:.0152,3:.035}
def R(f,net,a,c,show=False):
    b=pcbnew.LoadBoard(f); L=[pcbnew.F_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu,pcbnew.B_Cu]; P=lambda p:(p.x/1e6-150,p.y/1e6-120)
    nodes=[]; E=[]
    def nd(p,l):
        for i,(q,m) in enumerate(nodes):
            if m==l and math.dist(p,q)<.02: return i
        nodes.append((p,l)); return len(nodes)-1
    tr=[t for t in b.GetTracks() if t.GetNetname()==net]; pts=collections.defaultdict(list)
    for t in tr:
        if t.Type()==pcbnew.PCB_VIA_T:
            for l in(0,2,3): pts[l].append(P(t.GetPosition()))
        else:
            l=[i for i in range(4) if t.IsOnLayer(L[i])][0]; pts[l]+=[P(t.GetStart()),P(t.GetEnd())]
    pads=[p for p in b.GetPads() if p.GetNetname()==net]; ref=lambda p:p.GetParentFootprint().GetReference()+'.'+p.GetNumber()
    for t in tr:
        if t.Type()==pcbnew.PCB_VIA_T:
            q=P(t.GetPosition()); n=[nd(q,l) for l in(0,2,3)]; E+=[(n[0],n[1],.8e-3),(n[1],n[2],.5e-3)]; continue
        l=[i for i in range(4) if t.IsOnLayer(L[i])][0]; s,e=P(t.GetStart()),P(t.GetEnd()); D=math.dist(s,e); w=t.GetWidth()/1e6
        if D<1e-6: continue
        on={(0,s),(round(D,3),e)}; J=[]
        for q in set(pts[l]):
            k=((q[0]-s[0])*(e[0]-s[0])+(q[1]-s[1])*(e[1]-s[1]))/D; kk=min(max(k,0),D); f_=(s[0]+(e[0]-s[0])*kk/D,s[1]+(e[1]-s[1])*kk/D)
            if math.dist(q,f_)<w/2+.02: on.add((round(kk,3),f_)); J.append((q,f_))
        on=sorted(on)
        for q,f_ in J:
            if math.dist(q,f_)>.02: E.append((nd(q,l),nd(f_,l),2e-4))
        for (u,p),(v,q) in zip(on,on[1:]): E.append((nd(p,l),nd(q,l),RHO*max(v-u,.01)/w/TH[l]))
    pn={}
    for p in pads:
        i=len(nodes); nodes.append((None,-1)); pn[ref(p)]=i
        for l in(0,2,3):
            if p.IsOnLayer(L[l]):
                for j,(q,m) in list(enumerate(nodes)):
                    if m==l and q and p.HitTest(pcbnew.VECTOR2I(int((q[0]+150)*1e6),int((q[1]+120)*1e6)),int(.12e6)): E.append((i,j,1e-4))
    N=len(nodes); G=np.eye(N)*1e-9
    for i,j,r in E: g=1/r; G[i,i]+=g; G[j,j]+=g; G[i,j]-=g; G[j,i]-=g
    I=np.zeros(N); I[pn[a]]=1; I[pn[c]]=-1; V=np.linalg.solve(G,I); return round((V[pn[a]]-V[pn[c]])*1e3,1)
if __name__=='__main__':
    old='E/f0.kicad_pcb'; new=sys.argv[1]
    for net,oa,na,c in(('VBAT','J9.2','F4.2','L6.1'),('UPS_OUT','D24.1','D24.1','Q13.2'),('UPS_ACCU','Q13.3','Q13.3','FB3.2'),('UPS_12V','FB3.1','FB3.1','Q1.3'),('+12V','D2.1','D2.1','U3.3'),('+12V','Q1.2','Q1.2','J6.1'),('+5V_UPS','L1.2','L1.2','J3.1'),('+3V3','L3.2','L3.2','U7.2'),('+5V','L2.2','L2.2','U5.1'),('+12V_IN','L4.2','L4.2','D2.2')):
        print(net,c,'v4.7',R(old,net,oa,c),'nu',R(new,net,na,c),'mohm')
    print('ACCU_MIN',R(new,'ACCU_MIN','J9.1','Q15.3'))

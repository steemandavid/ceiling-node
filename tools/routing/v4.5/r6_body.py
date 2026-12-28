SW=['Net-(U%d-%s)'%(u,k) for k in('SW','BST') for u in(2,3,4)]; LOCK|=set(SW)
pads[:]=[(ps(o.GetEffectivePolygon(L[i],pcbnew.ERROR_OUTSIDE)) if n!='#npth' else g,i,n,o) for g,i,n,o in pads]
nets=[n.GetNetname() for n in b.GetNetInfo().NetsByNetcode().values() if n.GetNetname()]
R_={'USB_DP','USB_DM','VBUS','Net-(J4-CC1)','Net-(J4-CC2)','MIC_CLK','MIC_SD','+3V3_A'}|{n for n in nets if any(n=='Net-(D%d-%s)'%(d,c) for d in(9,10,11,12,13,14) for c in'AK')}
print('opnieuw',sorted(R_)); rip(lambda t:t.GetNetname() in R_)
def pl(net,l,w,*p): [addtrack(net,a,c,l,w) for a,c in zip(p,p[1:])]
pl('USB_DP',0,.2,(-35.05,-19.24),(-35.05,-18.1),(-35.05,-16.96)); pl('USB_DM',0,.2,(-33.15,-19.24),(-33.15,-18.1),(-33.15,-16.96)); addvia('USB_DP',-35.05,-18.1); addvia('USB_DM',-33.15,-18.1)
pl('USB_DP',3,.2,(-35.05,-18.1),(-34.45,-17.5),(-32.2,-17.5),(-31.0,-18.7),(-11.5,-18.7),(-6.95,-23.25),(-6.95,-24.25)); addvia('USB_DP',-6.95,-24.25); pl('USB_DP',0,.2,(-6.95,-24.25),(-8.75,-24.25))
pl('USB_DM',3,.2,(-33.15,-18.1),(-32.15,-19.1),(-11.67,-19.1),(-7.6,-23.17),(-7.6,-25.52)); addvia('USB_DM',-7.6,-25.52); pl('USB_DM',0,.2,(-7.6,-25.52),(-8.75,-25.52))
LOCK|={'USB_DP','USB_DM'}
UG=[(geom(t),i,isvia(t),t) for t in b.GetTracks() if t.GetNetname() in('USB_DP','USB_DM') for i in range(4) if t.IsOnLayer(L[i])]
def botst(t):
    if t.GetNetname() in('USB_DP','USB_DM'): return False
    g=geom(t); c=WC[CLS[t.GetNetname()]][1]+.005
    if isvia(t) and any(v and math.hypot(P(t.GetPosition())[0]-P(u.GetPosition())[0],P(t.GetPosition())[1]-P(u.GetPosition())[1])<.56 for _,_,v,u in UG): return True
    return any(t.IsOnLayer(L[i]) and h.distance(g)<c for h,i,_,_ in UG)
print('geruimd',rip(botst)); violators(); prune(); print('usb-delen',[len(clusters(n,items_net(n))) for n in('USB_DM','USB_DP')])
LOCK-={'USB_DP','USB_DM'}
for n in('USB_DM','USB_DP'): print(n,soft(n,.3))
LOCK|={'USB_DP','USB_DM'}
for n in('Net-(J4-CC1)','Net-(J4-CC2)','VBUS'): print(n,soft(n,1),flush=True)
for it in range(4):
    if it: violators(); prune()
    todo=sorted([n for n in nets if len(clusters(n,items_net(n)))>1],key=lambda n:-WC[CLS[n]][0]); print('ronde',it,todo,flush=True)
    if not todo: break
    negotiate(todo,tmax=900)
    pcbnew.SaveBoard(OUT,b)
print('open',[n for n in nets if len(clusters(n,items_net(n)))>1]); pcbnew.SaveBoard(OUT,b)

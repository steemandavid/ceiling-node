import sys; exec(open('/tmp/claude-1000/s/099863721060/scratchpad/grid2.py').read().replace('EDGE=.32','EDGE=.45'))
SW=['Net-(U%d-%s)'%(u,k) for k in('SW','BST') for u in(2,3,4)]; LOCK|=set(SW)
pads[:]=[(ps(o.GetEffectivePolygon(L[i],pcbnew.ERROR_OUTSIDE)) if n!='#npth' else g,i,n,o) for g,i,n,o in pads]
nets=[n.GetNetname() for n in b.GetNetInfo().NetsByNetcode().values() if n.GetNetname()]

LOCK|={'USB_DP','USB_DM'}
for x in(43.07,45.53):
    for y,z in((8.9,8.57),(11.7,12.03)): addtrack('GND',(x,y),(x,z),0,.3)
print(violators(),prune())
for it in range(4):
    if it: violators(); prune()
    todo=sorted([n for n in nets if len(clusters(n,items_net(n)))>1],key=lambda n:-WC[CLS[n]][0]); print('ronde',it,todo,flush=True)
    if not todo: break
    negotiate(todo,tmax=250)
    pcbnew.SaveBoard(OUT,b)
print('open',[n for n in nets if len(clusters(n,items_net(n)))>1]); pcbnew.SaveBoard(OUT,b)

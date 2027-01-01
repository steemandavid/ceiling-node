import sys; exec(open('/tmp/claude-1000/s/099863721060/scratchpad/grid2.py').read().replace('EDGE=.32','EDGE=.45'))
LOCK|={'Net-(U%d-%s)'%(u,k) for k in('SW','BST') for u in(3,4)}|{'Net-(U4-FB)','USB_DP','USB_DM'}
nets=[n.GetNetname() for n in b.GetNetInfo().NetsByNetcode().values() if n.GetNetname()]
bad=lambda:[n for n in nets if len(clusters(n,items_net(n)))>1]
print('snoei',prune())
for n in bad(): print(n,[sorted({o.GetParentFootprint().GetReference()+'.'+o.GetNumber() for _,_,o in c if hasattr(o,'GetNumber')}) for c in clusters(n,items_net(n))])
if bad(): print('rest',negotiate(bad(),tmax=400))
print('open',bad(),'sperzone',violators()); b.BuildConnectivity(); pcbnew.SaveBoard(OUT,b)

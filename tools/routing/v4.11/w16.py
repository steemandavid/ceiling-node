import sys; exec(open('/tmp/claude-1000/s/099863721060/scratchpad/grid2.py').read().replace('EDGE=.32','EDGE=.45'))
LOCK|={'Net-(U%d-%s)'%(u,k) for k in('SW','BST') for u in(3,4)}|{'Net-(U4-FB)','USB_DP','USB_DM'}
nets=[n.GetNetname() for n in b.GetNetInfo().NetsByNetcode().values() if n.GetNetname() and not n.GetNetname().startswith('unconnected')]
bad=lambda:[n for n in nets if len(clusters(n,items_net(n)))>1]
print('conflict',violators()); B0=bad(); print('te doen',B0); print('rest',negotiate(B0,tmax=900))
print('snoei',prune()); print('open',bad(),'sperzone',violators()); b.BuildConnectivity(); pcbnew.SaveBoard(OUT,b)

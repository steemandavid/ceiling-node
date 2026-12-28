import sys; exec(open('/tmp/claude-1000/s/099863721060/scratchpad/finish.py').read())
f=b.FindFootprintByReference('L3')
if '--L3' in sys.argv:
    rip(lambda t: t.GetNetname() in('Net-(U4-SW)','Net-(U4-BST)') or (t.GetNetname()=='+3V3' and geom(t).intersects(box(-22.5,-22.5,-12.5,-17))))
    f.SetOrientationDegrees(f.GetOrientationDegrees()+180)
    pads[:]=[(ps(o.GetEffectivePolygon(L[i],pcbnew.ERROR_OUTSIDE)) if n!='#npth' else g,i,n,o) for g,i,n,o in pads]
if '--L3' not in sys.argv: rip=rip
SW=['Net-(U%d-%s)'%(u,k) for k in('SW','BST') for u in(2,3,4)]
if '--L3' in sys.argv: rip(lambda t:t.GetNetname() in SW)
FONLY|=set(SW)
q=[]
for n in SW:
    ok,r=soft(n,.3); print(n,ok,r); LOCK.add(n); q+=[x for x in r if x not in q]
nets=[n.GetNetname() for n in b.GetNetInfo().NetsByNetcode().values() if n.GetNetname()]
import time; t0=time.time()
for it in range(8):
    v,c=violators(); prune(); tidy(); todo=[n for n in nets if len(clusters(n,items_net(n)))>1]; print('ronde',it,'fouten',c,'open',len(todo),flush=True)
    if not todo: break
    negotiate(sorted(todo,key=lambda n:(-WC[CLS[n]][0],n=='GND')))
print('open',[n for n in nets if len(clusters(n,items_net(n)))>1],'opgeruimd',tidy()); pcbnew.SaveBoard(OUT,b)

import json,sys,os; T_='/tmp/claude-1000/s/099863721060/scratchpad/'; exec(open(T_+'klassen.py').read())
p_=T_+'E/ceiling-node-v4/ceiling-node-v4.kicad_pro'; p=json.load(open(p_)); base=p['net_settings']['classes'][0]
p['net_settings']['classes']=[{**base,'name':k,'track_width':w,'clearance':c,'priority':2147483647 if k=='Default' else 0} for k,(w,c,_) in WC.items()]
p['net_settings']['netclass_patterns']=[{'netclass':k,'pattern':n} for n,k in NC_.items()]; json.dump(p,open(p_,'w'),indent=2)
exec(open(T_+'grid2.py').read())
import time
OUT_=OUT; SW=['Net-(U%d-%s)'%(u,k) for k in('SW','BST') for u in(2,3,4)]; FONLY|=set(SW)
nets=[n.GetNetname() for n in b.GetNetInfo().NetsByNetcode().values() if n.GetNetname()]
for n in SW:
    if len(clusters(n,items_net(n)))>1: ok,r=soft(n,.3); print(n,ok,r)
    LOCK.add(n)
for it in range(8):
    v,c=violators() if it else (0,0); prune(); tidy(); todo=[n for n in nets if len(clusters(n,items_net(n)))>1]; print('ronde',it,'fouten',c,'open',len(todo),todo if len(todo)<15 else '',flush=True)
    if not todo: break
    negotiate(sorted(todo,key=lambda n:(n not in ISLN or n=='GND',-WC[CLS[n]][0],n=='GND')),tmax=int(os.environ.get('TM','2400'))); pcbnew.SaveBoard(OUT_,b)
print('open',[n for n in nets if len(clusters(n,items_net(n)))>1]); pcbnew.SaveBoard(OUT_,b)

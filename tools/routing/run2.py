import sys; exec(open('/tmp/claude-1000/s/099863721060/scratchpad/finish.py').read())
import json,os
if SES!='-':
    inner=board.buffer(-.3); s=rip(lambda t: not inner.contains(geom(t).buffer(-.004)))
    s|=rip(lambda t: not isvia(t) and t.GetLayer()==pcbnew.In1_Cu)
    prune()
nets=[n.GetNetname() for n in b.GetNetInfo().NetsByNetcode().values() if n.GetNetname()]
todo=[n for n in nets if len(clusters(n,items_net(n)))>1]; todo.sort(key=lambda n:(-WC[CLS[n]][0],n=='GND')); print('te leggen',len(todo))
left=negotiate(todo); print('wachtrij',left)
print('open',[n for n in nets if len(clusters(n,items_net(n)))>1]); pcbnew.SaveBoard(OUT,b)

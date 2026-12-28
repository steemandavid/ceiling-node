import pcbnew,sys,collections
b=pcbnew.LoadBoard(sys.argv[1]); mm=lambda v:int(round(v*1e6))
def lab(r,x,y,a=0): t=b.FindFootprintByReference(r).Reference(); t.SetTextAngleDegrees(a); t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); t.SetPosition(pcbnew.VECTOR2I(mm(x+150),mm(y+120)))
lab('U10',35.1,-17.4,90); lab('L3',-25.4,-20.4,90)
D='/home/john/claudecode/projects/ceiling-node/ceiling-node-v4/ceiling-node-v4.pretty'
for r in('C1','C4'):
    f=b.FindFootprintByReference(r); 
    for g in list(f.GraphicalItems()):
        if g.GetClass()!='PCB_SHAPE' or g.GetLayer()not in(pcbnew.B_SilkS,pcbnew.F_SilkS): continue
        s,e=g.GetStart(),g.GetEnd(); c=f.GetPosition()
        for get,st in((g.GetStart,g.SetStart),(g.GetEnd,g.SetEnd)):
            p=get(); q=p-c
            if abs(abs(q.x)-1.06e6)<2e4: st(pcbnew.VECTOR2I(c.x+(1 if q.x>0 else -1)*mm(1.5),p.y))
pcbnew.SaveBoard(sys.argv[2],b)

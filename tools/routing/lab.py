import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1])
for r in('D2','D1'):
    f=b.FindFootprintByReference(r); t=f.Reference(); t.SetPosition(pcbnew.VECTOR2I(f.GetPosition().x,138900000)); t.SetTextAngle(pcbnew.EDA_ANGLE(0,pcbnew.DEGREES_T)); t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
t=b.FindFootprintByReference('D1').Reference(); t.SetPosition(pcbnew.VECTOR2I(t.GetPosition().x,138650000)); t.SetTextSize(pcbnew.VECTOR2I(800000,800000)); t.SetTextThickness(120000)
b.SetLayerType(pcbnew.In1_Cu,pcbnew.LT_POWER)
pcbnew.SaveBoard(sys.argv[1],b)

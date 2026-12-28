import pcbnew,json,math,sys
D='/tmp/claude-1000/s/099863721060/scratchpad/B/ceiling-node-v4/ceiling-node-v4'; T='/tmp/claude-1000/s/099863721060/scratchpad/B/'
mm=lambda v:int(round(v*1e6)); OX,OY=150,120; VP=lambda x,y:pcbnew.VECTOR2I(mm(x+OX),mm(y+OY))
CL={'Default':(.2,.15,[]),'Ingang':(.8,.2,['Net-(J1-Pin_1)','Net-(J2-Pin_1)','Net-(J2-Pin_2)','Net-(D1-A1)','Net-(D1-A2)','IN_A','IN_B','+VBR']),
'V12':(.6,.15,['+12V','+12V_IN','UPS_12V','UPS_OUT','Net-(D4-A)','Net-(U2-SW)','Net-(U3-SW)','Net-(U4-SW)','+5V_UPS']),
'V5':(.4,.15,['+5V','+5V_SW','+3V3','VBUS']),'Mid':(.35,.15,['+3V3_A','GND','PIR_5V','SPK_P','SPK_N','Net-(U13-OUTP)','Net-(U13-OUTN)','Net-(BZ1-+)','Net-(BZ1--)','Net-(D6-A)','Net-(D6-K)','Net-(D7-A)','Net-(D10-A)','Net-(D10-K)','Net-(D11-A)','Net-(D12-A)','Net-(D12-K)','Net-(D13-A)','Net-(D14-A)'])}
p=json.load(open(D+'.kicad_pro'))
def cls(n,w,c): return {"name":n,"track_width":w,"clearance":c,"via_diameter":.6,"via_drill":.3,"microvia_diameter":.3,"microvia_drill":.1,"diff_pair_width":.2,"diff_pair_gap":.2,"diff_pair_via_gap":.25,"wire_width":6,"bus_width":12,"line_style":0,"pcb_color":"rgba(0, 0, 0, 0.000)","schematic_color":"rgba(0, 0, 0, 0.000)","priority":2147483647 if n=='Default' else 0}
p["net_settings"]={"classes":[cls(n,w,c) for n,(w,c,_) in CL.items()],"meta":{"version":4},"net_colors":None,"netclass_assignments":None,"netclass_patterns":[{"netclass":n,"pattern":q} for n,(_,_,l) in CL.items() for q in l]}
p["board"]={"design_settings":{"rules":{"min_clearance":.1,"min_track_width":.15,"min_via_diameter":.45,"min_through_hole_diameter":.2,"min_via_annular_width":.1,"min_hole_to_hole":.25,"min_hole_clearance":.2,"min_copper_edge_clearance":.3,"min_silk_clearance":0.0,"min_text_height":.7,"min_text_thickness":.08}}}
json.dump(p,open(D+'.kicad_pro','w'),indent=2)
b=pcbnew.LoadBoard(D+'.kicad_pcb')
for t in list(b.GetTracks()): b.Remove(t)
for z in list(b.Zones()):
    if not z.GetIsRuleArea() or z.GetZoneName()=='SHT40': b.Remove(z)
gnd=b.FindNet('GND').GetNetCode()
def zone(layers,poly,name,net=None,keep=False,prio=0):
    z=pcbnew.ZONE(b); ls=pcbnew.LSET(); [ls.AddLayer(l) for l in layers]; z.SetLayerSet(ls); z.SetZoneName(name); o=z.Outline(); o.NewOutline(); [o.Append(VP(*q)) for q in poly]
    if keep: z.SetIsRuleArea(True); z.SetDoNotAllowZoneFills(True); z.SetDoNotAllowTracks(False); z.SetDoNotAllowVias(False); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    else: z.SetNetCode(net); z.SetLocalClearance(mm(.2)); z.SetMinThickness(mm(.2)); z.SetThermalReliefGap(mm(.25)); z.SetThermalReliefSpokeWidth(mm(.4)); z.SetAssignedPriority(prio); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    b.Add(z); return z
circle=[(49.6*math.cos(math.radians(a*3)),49.6*math.sin(math.radians(a*3))) for a in range(120)]
cu=(pcbnew.F_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu,pcbnew.B_Cu)
zone(cu,[(42.4,-17.2),(47.5,-17.2),(48.5,-9),(42.4,-9)],'SHT40',keep=True)
zone((pcbnew.In1_Cu,),circle,'GND_In1',gnd)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.BuildConnectivity(); pcbnew.SaveBoard(D+'.kicad_pcb',b)
print(pcbnew.ExportSpecctraDSN(b,T+'n.dsn'))
for n in('+12V','IN_A','GND','SDA'): 
    k=b.FindNet(n); print(n,k.GetNetClassName() if k else None)

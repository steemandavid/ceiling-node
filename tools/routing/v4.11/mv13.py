# mv13.py in uit : v4.11. J10 van 1x7 naar 2x5, met GPIO2, GPIO10 en GPIO16 erbij
import sys,pcbnew,xml.etree.ElementTree as ET
IN,OUT=sys.argv[1:3]; b=pcbnew.LoadBoard(IN); G=[]; mm=lambda x,y:pcbnew.VECTOR2I(int(round(x*1e6)),int(round(y*1e6)))
r=ET.parse('n4.xml').getroot(); comp={c.get('ref'):c for c in r.iter('comp')}
netof={(x.get('ref'),x.get('pin')):n.get('name') for n in r.iter('net') for x in n.findall('node')}
for n in sorted(set(netof.values())):
    if not b.FindNet(n): b.Add(pcbnew.NETINFO_ITEM(b,n)); print('nieuw net',n)
for t in list(b.GetTracks()):
    if t.GetNetname() in('IO39','IO40','IO41','IO42'): b.Remove(t); G.append(t)
o=b.FindFootprintByReference('J10'); f=pcbnew.FootprintLoad('/usr/share/kicad/footprints/Connector_PinHeader_2.54mm.pretty','PinHeader_2x05_P2.54mm_Vertical')
f.SetFPID(pcbnew.LIB_ID('Connector_PinHeader_2.54mm','PinHeader_2x05_P2.54mm_Vertical')); f.SetReference('J10'); f.SetValue(o.GetValue()); f.SetPosition(mm(161.46,80.9)); f.SetAttributes(o.GetAttributes()); f.SetDNP(True)
f.SetPath(pcbnew.KIID_PATH('/'+comp['J10'].findtext('tstamps').split()[0])); f.Reference().SetVisible(False); f.Value().SetVisible(False)
b.Remove(o); G.append(o); b.Add(f)
for g in b.GetFootprints():
    for p in g.Pads():
        n=netof.get((g.GetReference(),p.GetNumber()))
        if n and p.GetNetname()!=n: print(g.GetReference(),p.GetNumber(),p.GetNetname(),'->',n); p.SetNet(b.FindNet(n))
d0=None
for d in list(b.GetDrawings()):
    if d.GetClass()=='PCB_TEXT' and abs(d.GetPosition().x-160.6e6)<1e4 and 80e6<d.GetPosition().y<95.5e6 and d.GetLayer()==pcbnew.B_SilkS: d0=d0 or d; b.Remove(d); G.append(d)
for i,(a,c) in enumerate((('IO2','GND'),('IO42','5V'),('IO41','3V3'),('IO10','IO39'),('IO16','IO40'))):
    for t,x in((a,158.1),(c,167.35)):
        q=pcbnew.PCB_TEXT(b); q.SetText(t); q.SetLayer(pcbnew.B_SilkS); q.SetMirrored(True); q.SetTextSize(d0.GetTextSize()); q.SetTextThickness(d0.GetTextThickness()); q.SetPosition(mm(x,80.9+2.54*i)); b.Add(q)
b.BuildConnectivity(); pcbnew.SaveBoard(OUT,b)

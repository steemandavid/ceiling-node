# mv12.py in uit : v4.10. Accushield vervalt: onderdelen, sporen en teksten van lader, omvormer en accubeveiliging weg
import sys,pcbnew,xml.etree.ElementTree as ET
IN,OUT=sys.argv[1:3]; b=pcbnew.LoadBoard(IN); G=[]; P=lambda v:(round(v.x/1e6-150,2),round(v.y/1e6-120,2))
r=ET.parse('n4.xml').getroot(); comp={c.get('ref'):c for c in r.iter('comp')}
netof={(x.get('ref'),x.get('pin')):n.get('name') for n in r.iter('net') for x in n.findall('node')}
for n in sorted(set(netof.values())):
    if not b.FindNet(n): b.Add(pcbnew.NETINFO_ITEM(b,n)); print('nieuw net',n)
weg=[]; zone=[]
for f in list(b.GetFootprints()):
    k=f.GetReference()
    if k not in comp and k!='M1':
        weg.append((k,P(f.GetPosition()),f.IsFlipped())); zone+=[p.GetEffectivePolygon(l,pcbnew.ERROR_OUTSIDE) for p in f.Pads() if p.GetNetname()=='GND' for l in(pcbnew.F_Cu,pcbnew.B_Cu) if p.IsOnLayer(l)]; b.Remove(f); G.append(f)
print('weg',len(weg),weg)
oud={'BAT_EN','ADC_BAT','LAAD_EN'}; levend=set(netof.values()); n_=0; via=0
for t in list(b.GetTracks()):
    if t.GetNetname() not in levend or t.GetNetname() in oud: b.Remove(t); G.append(t); n_+=1
pd=[p for p in b.GetPads() if p.GetNetname()=='GND']
for f in b.GetFootprints():
    c=comp.get(f.GetReference())
    if c is None: continue
    f.SetPath(pcbnew.KIID_PATH('/'+c.findtext('tstamps').split()[0])); f.SetValue(c.findtext('value'))
    for p in f.Pads():
        n=netof.get((f.GetReference(),p.GetNumber()))
        if n and p.GetNetname()!=n: print(f.GetReference(),p.GetNumber(),p.GetNetname(),'->',n); p.SetNet(b.FindNet(n))
for d in list(b.GetDrawings()):
    if d.GetClass()=='PCB_TEXT':
        q=P(d.GetPosition())
        if d.GetText() in('LAAD','ADCB','UPS','5VUPS','5V+','18650-SHIELD','leeg','BAT+') or q==(-8.3,-22.1): b.Remove(d); G.append(d); print('tekst weg',d.GetText())
print('sporen weg',n_); b.BuildConnectivity(); print('open',b.GetConnectivity().GetUnconnectedCount(False)); pcbnew.SaveBoard(OUT,b)

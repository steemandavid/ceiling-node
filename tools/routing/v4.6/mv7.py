# mv7.py in uit : v4.6, omvormer accu -> 11,65 V erbij, J9 wordt accuklem
import sys,pcbnew,xml.etree.ElementTree as ET
IN,OUT=sys.argv[1:3]; b=pcbnew.LoadBoard(IN); mm=lambda v:int(round(v*1e6)); VP=lambda x,y:pcbnew.VECTOR2I(mm(x+150),mm(y+120)); N='ceiling-node-v4'
r=ET.parse('n4.xml').getroot(); comp={c.get('ref'):c for c in r.iter('comp')}
netof={(x.get('ref'),x.get('pin')):n.get('name') for n in r.iter('net') for x in n.findall('node')}
for n in sorted(set(netof.values())):
    if not b.FindNet(n): b.Add(pcbnew.NETINFO_ITEM(b,n)); print('nieuw net',n)
FP={f.GetReference():f for f in b.GetFootprints()}; tmpl={'C':'C10','L':'L1','D':'D2','R':'R1'}
POS={'L6':(-42.0,12.6,270),'U17':(-42.0,18.6,270),'D24':(-35.85,19.6,180),'C88':(-41.2,21.9,0),'C90':(-43.0,8.2,0),'C89':(-37,22.5,180),'C91':(-37,24.5,180),'C92':(-34.4,28.0,180),'C93':(-34.4,30.1,180),'R50':(-40.0,24.4,270),'R51':(-37.6,26.4,0),'R52':(-37.6,28.0,0)}
for ref,(x,y,a) in POS.items():
    c=comp[ref]; l,n=c.findtext('footprint').split(':'); src=next((f for f in FP.values() if f.GetFPIDAsString()==l+':'+n),None)
    if src: f=pcbnew.Cast_to_FOOTPRINT(src.Duplicate(False)) if hasattr(pcbnew,'Cast_to_FOOTPRINT') else src.Duplicate(False)
    else: f=pcbnew.FootprintLoad('/usr/share/kicad/footprints/'+l+'.pretty',n); f.SetFPID(pcbnew.LIB_ID(l,n)); print('uit bibliotheek',ref,n)
    f.SetReference(ref); f.SetValue(c.findtext('value')); f.SetDNP(False); b.Add(f); FP[ref]=f
    for p in c.findall('property'):
        if p.get('name') in('LCSC','MPN'): f.SetField(p.get('name'),p.get('value'))
    if not any(p.get('name')=='MPN' for p in c.findall('property')) and f.HasField('MPN'): f.SetField('MPN','')
    for q in f.GetFields():
        if q.GetName() not in('Reference',): q.SetVisible(False)
    t=f.Reference(); t.SetVisible(True); t.SetTextSize(pcbnew.VECTOR2I(mm(.8),mm(.8))); t.SetTextThickness(mm(.12))
    f.SetOrientationDegrees(a); f.SetPosition(VP(x,y))
for ref,f in FP.items():
    c=comp.get(ref)
    if c is None: continue
    ts=(c.find('sheetpath').get('tstamps') if c.find('sheetpath') is not None else '/')
    f.SetPath(pcbnew.KIID_PATH(ts+c.findtext('tstamps').split()[0])); f.SetValue(c.findtext('value'))
    for p in f.Pads():
        n=netof.get((ref,p.GetNumber()))
        if n and p.GetNetname()!=n: print(ref,p.GetNumber(),p.GetNetname(),'->',n); p.SetNet(b.FindNet(n))
for d in b.GetDrawings():
    if d.GetClass()=='PCB_TEXT':
        t=d.GetText(); q=d.GetPosition(); 
        if t in('BAT+','OUT-','OUT+','UPS UIT') or '4.5' in t: print('tekst',t,q.x/1e6-150,q.y/1e6-120)
        n={'OUT-':'BAT-','OUT+':'BAT+','UPS UIT':'ACCU'}.get(t,t.replace('4.5','4.6'))
        if n!=t: d.SetText(n)
# sporen die nu op het verkeerde net zitten
old={'UPS_OUT','Net-(J9-Pin_3)'}; k=0
for t in list(b.GetTracks()):
    if t.GetNetname() in old: b.Remove(t); k+=1
print('sporen weg',k); b.BuildConnectivity(); pcbnew.SaveBoard(OUT,b)

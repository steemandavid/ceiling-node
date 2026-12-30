import pcbnew,collections,sys
exec(open('klassen.py').read())
b=pcbnew.LoadBoard(sys.argv[1]); a=collections.defaultdict(lambda:[0,0]); sw=collections.Counter(); via=collections.Counter(); dun=collections.Counter()
for t in b.GetTracks():
    n=t.GetNetname()
    if t.Type()==pcbnew.PCB_VIA_T: via[n]+=1; continue
    k=NC_.get(n,'Default')
    if n=='GND': continue
    a[k][0]+=t.GetLength(); a[k][1]+=t.GetLength()*(t.GetWidth()/1e6>=WC[k][0]-.001)
    if '-SW)' in n or n=='Net-(D24-A)' or 'USB_D' in n: sw[n]+=t.GetLength()/1e6
    if t.GetWidth()<.6e6 and n in('+5V','+3V3','VBAT','ACCU_F','UPS_OUT','UPS_ACCU','UPS_12V'): dun[n]+=t.GetLength()/1e6
print({k:round(v[1]/v[0]*100) for k,v in a.items()},{k:round(v,1) for k,v in sw.items()},{k:round(v,1) for k,v in dun.items()},{n:via[n] for n in('ACCU_PLUS','ACCU_F','VBAT','UPS_OUT','UPS_ACCU','UPS_12V','USB_DP','USB_DM')})

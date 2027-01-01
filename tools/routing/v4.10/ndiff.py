import sys,xml.etree.ElementTree as E
def L(f):
    r=E.parse(f).getroot(); return {c.get('ref'):c.findtext('value') for c in r.iter('comp')},{(x.get('ref'),x.get('pin')):n.get('name') for n in r.iter('net') for x in n.iter('node')}
(a,x),(b,y)=L(sys.argv[1]),L(sys.argv[2])
print('weg',sorted(set(a)-set(b))); print('nieuw',sorted(set(b)-set(a))); print('waarde',[(k,a[k],b[k]) for k in a if k in b and a[k]!=b[k]])
for p in sorted(set(x)&set(y)):
    if x[p]!=y[p] and not(x[p]=='+5V_SW' and y[p]=='+5V'): print(p,x[p],'->',y[p])

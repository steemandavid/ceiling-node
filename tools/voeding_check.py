# voeding_check.py volledig.xml voeding.xml : zijn alle pinnen van het voedingsschema verbonden zoals in het echte schema?
import sys,xml.etree.ElementTree as E
def load(f):
    r=E.parse(f).getroot(); return {(x.get('ref'),x.get('pin')):n.get('name') for n in r.iter('net') for x in n.iter('node')},{c.get('ref'):c.findtext('value') for c in r.iter('comp')}
A,va=load(sys.argv[1]); B,vb=load(sys.argv[2]); bad=0
P=[p for p in B if p in A]
for p in B:
    if p not in A: print('pin bestaat niet in het echte schema',p); bad+=1
for r in vb:
    if r!='U7' and va.get(r)!=vb[r]: print('waarde',r,va.get(r),vb[r]); bad+=1
    if r!='U7':
        m={p for p in A if p[0]==r}-set(B)
        if m: print('ontbreekt',m); bad+=1
g1,g2={},{}
for p in P: g1.setdefault(A[p],set()).add(p); g2.setdefault(B[p],set()).add(p)
s1={frozenset(s) for s in g1.values()}; s2={frozenset(s) for s in g2.values()}
for s in s1-s2: print('echt :',A[next(iter(s))],sorted(s)); bad+=1
for s in s2-s1: print('nieuw:',sorted(s)); bad+=1
print(len(vb),'onderdelen,',len(P),'pinnen,',len(s2),'netten, afwijkingen:',bad)

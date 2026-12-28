# 3D-model TQFN-16 3x3 mm (MAX98357AETE+T), voor U13. Zie ook mod3d.py (hulpfuncties rr en shp).
import math,sys,pcbnew,shutil
D=sys.argv[1]
src=open(sys.argv[2]).read(); exec(src[src.index('def rr('):src.index("met='")])
o='#VRML V2.0 utf8\n'+shp([sq(3,3,.05),sq(3,3,.75)],'.16 .16 .17')+shp([rr(.4,.19,.75),rr(.4,.19,.765)],'.75 .75 .75',off=(-1.05,1.05))
for k in range(4):
    p=-.75+.5*k
    for a in(0,1,2,3):
        x,y=[(1.31,p),(p,1.31),(-1.31,p),(p,-1.31)][a]; w,h=(.42,.24) if a%2==0 else (.24,.42)
        o+=shp([sq(w,h,0),sq(w,h,.2)],'.78 .78 .76',spec='.4 .4 .4',shin=.4,off=(x,y))
open(D+'/3d/tqfn16.wrl','w').write(o)
p=D+'/ceiling-node-v4.kicad_pcb'; pro=p[:-3]+'pro'; shutil.copy(pro,'klas.tmp')
b=pcbnew.LoadBoard(p); f=b.FindFootprintByReference('U13'); f.Models().clear(); m=pcbnew.FP_3DMODEL(); m.m_Filename='${KIPRJMOD}/3d/tqfn16.wrl'; f.Models().push_back(m); pcbnew.SaveBoard(p,b); shutil.copy('klas.tmp',pro)

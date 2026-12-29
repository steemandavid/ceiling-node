# HC-SR501 volgens de meting: print 32,4 x 24,1 mm, hoogste onderdeel 13,4 mm boven onze achterkant (z=-1,6)
import sys
blk='.15 .15 .15'; ora='.9 .5 .1'; sil='.75 .75 .75'; wit='.8 .8 .72'; o='#VRML V2.0 utf8\n'
def s(p,g,c):
    global o; o+='Transform { translation %s children [ Shape { appearance Appearance { material Material { diffuseColor %s ambientIntensity 0.2 specularColor 0 0 0 } } geometry %s } ] }\n'%(' '.join(str(round(v/2.54,4)) for v in p),c,g)
def bx(x,y,z,w,h,d,c): s((x,y,z),'Box { size %s }'%' '.join(str(round(v/2.54,4)) for v in(w,h,d)),c)
bx(0,0,-3.9,32.4,24.1,1.6,'.1 .4 .2'); bx(0,0,-2.35,23,23,1.5,wit); s((0,0,0),'Sphere { radius %.4f }'%(11.4/2.54),wit)
for x,y in((-14,-9.6),(14,-9.6),(-13.5,9.5),(14,9.5)): bx(x if abs(x)<13.7 else (13.6 if x>0 else -13.6),y,-9.85,4.6,4.6,10.3,blk)
for x in(-5.3,4): bx(x,8,-7.4,6.6,4.5,5.4,ora)
bx(0,-10.3,-5.95,7.6,2.5,2.5,blk)
for x in(-2.54,0,2.54): bx(x,-10.3,-10,.64,.64,5.6,sil)
open(sys.argv[1],'w').write(o)

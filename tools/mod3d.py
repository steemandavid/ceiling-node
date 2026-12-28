# 3D-modellen volgens de datasheettekeningen: SCD40 (fig. 3) en MP34DT05-A (fig. 11)
def rr(w,r,z,n=8):
    h=w/2-r; o=[]
    for cx,cy,a0 in((h,h,0),(-h,h,90),(-h,-h,180),(h,-h,270)):
        for k in range(n+1): a=math.radians(a0+90*k/n); o.append((cx+r*math.cos(a),cy+r*math.sin(a),z))
    return o
def shp(rings,col,cap=True,spec='0 0 0',shin=.2,off=(0,0)):
    pts=[p for q in rings for p in q]; n=len(rings[0]); f=[]
    for k in range(len(rings)-1):
        for i in range(n): a,c=k*n+i,k*n+(i+1)%n; f.append(f'{a} {c} {c+n} {a+n} -1')
    if cap: f.append(' '.join(str((len(rings)-1)*n+i) for i in range(n))+' -1')
    return f'Shape {{ appearance Appearance {{ material Material {{ diffuseColor {col} ambientIntensity 0.3 specularColor {spec} shininess {shin} }} }} geometry IndexedFaceSet {{ solid FALSE creaseAngle 0.6 coord Coordinate {{ point [ {", ".join(f"{(x+off[0])/2.54:.4f} {(y+off[1])/2.54:.4f} {z/2.54:.4f}" for x,y,z in pts)} ] }} coordIndex [ {" ".join(f)} ] }} }}\n'
sq=lambda w,h,z:[(w/2,h/2,z),(-w/2,h/2,z),(-w/2,-h/2,z),(w/2,-h/2,z)]
met='.68 .69 .71'
o='#VRML V2.0 utf8\n'+shp([sq(10.1,10.1,.02),sq(10.1,10.1,.8)],'.05 .33 .18')
o+=shp([rr(9.0,1.6,.8),rr(9.0,1.6,.95),rr(8.5,1.5,1.0),rr(8.35,1.5,2.2),rr(7.95,1.45,5.7),rr(7.8,1.4,6.0),rr(7.4,1.2,6.2),rr(6.9,1.0,6.28)],met,spec='.35 .35 .35',shin=.4)
c=5.2/2; mem=lambda z:[(c,c,z),(-c+1.6,c,z),(-c,c-1.6,z),(-c,-c,z),(c,-c,z)]   # schuine hoek = pen 1
o+=shp([mem(6.2),mem(6.5)],'.93 .93 .92')
o+=shp([rr(.5,.24,.8),rr(.5,.24,.83)],'.85 .7 .3',off=(-4.55,4.55))
open(O+'/3d/scd40.wrl','w').write(o); addmodel(FP['U11'],'scd40')
o='#VRML V2.0 utf8\n'+shp([sq(3,4,.02),sq(3,4,.25)],'.05 .3 .16')+shp([sq(3,4,.25),sq(3,4,1.0)],'.2 .2 .21')+shp([rr(.5,.24,1.0),rr(.5,.24,1.02)],'.01 .01 .01',off=(0,-.78))
open(O+'/3d/mic.wrl','w').write(o); addmodel(FP['U12'],'mic')

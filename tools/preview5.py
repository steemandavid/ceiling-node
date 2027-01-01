# preview5.py map : alle previews met voorkant links en achterkant rechts, op ware grootte (A4 liggend, 400 dpi)
import subprocess,sys,os,glob,math,numpy as np
from PIL import Image,ImageDraw,ImageFont
D=sys.argv[1]; T=sys.argv[2]; N='ceiling-node-v4'; PCB=f'{D}/{N}.kicad_pcb'; OUT=f'{D}/preview'; os.makedirs(OUT,exist_ok=True); os.makedirs(T,exist_ok=True)
DPI=400; K=DPI/25.4; px=lambda v:int(round(v*K)); W,H=px(297),px(210)
CF,CB,CY=(76.0,221.0,103.0)          # middelpunten van voor- en achterkant op het blad (mm)
F=lambda s,b=False:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%('-Bold' if b else ''),px(s))
def run(*a): subprocess.run(a,capture_output=True,check=True)
def sheet(title,sub,scale=True):
    im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
    d.text((px(12),px(8)),title,font=F(5,True),fill='black'); d.text((px(12),px(15.5)),sub,font=F(3),fill=(70,70,70))
    d.text((px(CF),px(CY+56.5)),'VOORKANT (kamerzijde)',font=F(3.6,True),fill='black',anchor='mm'); d.text((px(CB),px(CY+56.5)),'ACHTERKANT (gezien vanuit het plafond)',font=F(3.6,True),fill='black',anchor='mm')
    if scale:
        def bar(x0,y0,n,vert):
            for k in range(n+1):
                L=5 if k%10==0 else 3.6 if k%5==0 else 2.2
                a=((x0+k,y0),(x0+k,y0-L)) if not vert else ((x0,y0-k),(x0+L,y0-k))
                d.line([tuple(map(px,q)) for q in a],fill='black',width=max(2,px(.15)))
                if k%10==0: d.text((px(x0+k),px(y0+2.2)) if not vert else (px(x0-2.6),px(y0-k)),str(k),font=F(2.6),fill='black',anchor='mm')
            d.line([(px(x0),px(y0)),(px(x0+n),px(y0)) if not vert else (px(x0),px(y0-n))],fill='black',width=max(2,px(.2)))
        bar(48.5,180,200,False); bar(148.5,153,100,True)
        d.text((px(148.5),px(189)),'Schaal 1:1. Print op A4 liggend, "ware grootte" of 100 % (niet "passend maken").',font=F(3.2,True),fill='black',anchor='mm')
        d.text((px(148.5),px(194)),'Controle met een meetlat: de liggende schaallat moet 200 mm zijn, de staande 100 mm, en elke print Ø 100 mm.',font=F(3),fill='black',anchor='mm')
    else: d.text((px(148.5),px(189)),'Niet op schaal (perspectief)',font=F(3.2,True),fill='black',anchor='mm')
    return im,d
PAG=[]
def save(im,nm,pdf=True):
    im.save(f'{OUT}/{nm}.png',dpi=(DPI,DPI),optimize=True)
    if pdf: PAG.append(im)
# 1. print
def ren(side,out,extra=(),w=2200,h=2200): run('kicad-cli','pcb','render','--side',side,'--background','transparent','--use-board-stackup-colors','--quality','high','-w',str(w),'--height',str(h),*extra,'-o',out,PCB)
ims={}
for s in('top','bottom'):
    ren(s,f'{T}/{s}.png'); a=Image.open(f'{T}/{s}.png').convert('RGBA'); al=np.array(a)[:,:,3]>200
    rows=al.sum(1); xs=np.where(al.any(0))[0]; w=xs[-1]-xs[0]+1; ys=np.where(al.any(1))[0]; cx=(xs[0]+xs[-1]+1)/2; s_=w/100
    mid=[y for y in range(al.shape[0]) if al[y,xs[0]:xs[0]+3].any()]; cy=(mid[0]+mid[-1]+1)/2; print(s,'px/mm',s_,'midden',cx,cy,'boven',cy-50*s_-ys[0])
    ims[s]=(a,s_,cx,cy)
im,d=sheet('Ceiling node v4.10: print','Voor- en achterkant op ware grootte')
for s,X in(('top',CF),('bottom',CB)):
    a,s_,cx,cy=ims[s]; k=K/s_; a=a.copy(); m=Image.new('L',a.size,0); q=ImageDraw.Draw(m); R=50.15*s_; q.ellipse([cx-R,cy-R,cx+R,cy+R],fill=255); q.rectangle([cx-4.7*s_,cy+45*s_,cx+4.7*s_,cy+(50.6 if s=='top' else 50)*s_],fill=255); a.putalpha(Image.fromarray(np.minimum(np.array(m),np.array(a)[:,:,3]))); b=a.resize((round(a.width*k),round(a.height*k)),Image.LANCZOS); im.paste(b,(round(X*K-cx*k),round(CY*K-cy*k)),b)
save(im,'1-print')
# 2. schuin
for s,r in(('top','-55,0,40'),('bottom','-50,0,25')): ren(s,f'{T}/s{s}.png',('--rotate',r,'--perspective'),2400,1800)
im,d=sheet('Ceiling node v4.10: schuin aanzicht','',False)
for s,X in(('top',CF),('bottom',CB)):
    a=Image.open(f'{T}/s{s}.png').convert('RGBA'); a=a.crop(a.getchannel('A').point(lambda v:255*(v>30)).getbbox()); k=min(px(138)/a.width,px(105)/a.height); a=a.resize((int(a.width*k),int(a.height*k)),Image.LANCZOS); im.paste(a,(px(X)-a.width//2,px(CY)-a.height//2),a)
save(im,'2-print-schuin',False)
# vectorlagen
def lay(nm,layers,mir):
    run('kicad-cli','pcb','export','pdf','--mode-single','--black-and-white',*(['--mirror'] if mir else []),'-l',layers,'-o',f'{T}/{nm}.pdf',PCB); run('pdftoppm','-r',str(DPI),'-singlefile','-png',f'{T}/{nm}.pdf',f'{T}/{nm}')
    a=Image.open(f'{T}/{nm}.png').convert('L'); g=np.array(a)<128
    # middelpunt: de print staat op (150,120) mm; bij spiegelen verschuift KiCad de pagina, daarom via de omtrek
    xs=np.where(g.any(0))[0]; ys=np.where(g.any(1))[0]; return a,g
def center(mir,ref={}):
    if mir not in ref:
        a,g=lay('edge%d'%mir,'Edge.Cuts',mir); xs=np.where(g.any(0))[0]; ys=np.where(g.any(1))[0]; ref[mir]=((xs[0]+xs[-1])/2,(ys[0]+ys[-1])/2); print('omtrek mm',mir,(xs[-1]-xs[0])/K,(ys[-1]-ys[0])/K)
    return ref[mir]
def put(im,nm,layers,mir,X,col=(0,0,0),Y=CY,k=1):
    a,g=lay(nm,layers,mir); cx,cy=center(mir); r=px(54); c=a.crop((round(cx)-r,round(cy)-r,round(cx)+r,round(cy)+r)); 
    if k!=1: c=c.resize((int(2*r*k),)*2,Image.LANCZOS)
    m=c.point(lambda v:255-v); im.paste(col,(round(X*K)-c.width//2,round(Y*K)-c.height//2),m)
im,d=sheet('Ceiling node v4.10: maattekening','Gestippeld: gat in het beton Ø 70. Blauw: PIR-module HC-SR501 (32,4 x 24,1). Oranje: sirene Ø 52. Alle maten in mm.')
def circ(X,r,col,dash=False,w=.25):
    n=120
    for k in range(n):
        if dash and k%2: continue
        d.arc([px(X-r),px(CY-r),px(X+r),px(CY+r)],360*k/n,360*(k+1)/n+.2,fill=col,width=px(w))
for X in(CF,CB):
    circ(X,35,(90,90,90),True); circ(X,26,(235,140,40)); d.rectangle([px(X-16.2),px(CY-12.05),px(X+16.2),px(CY+12.05)],outline=(40,90,220),width=px(.3))
put(im,'mf','F.Mask,F.Silkscreen,Edge.Cuts',False,CF); put(im,'mb','B.Mask,B.Silkscreen,Edge.Cuts',True,CB)
def dim(p,q,t,o=0,vert=False,col=(190,0,0)):
    (x1,y1),(x2,y2)=p,q; d.line([px(x1),px(y1),px(x2),px(y2)],fill=col,width=px(.18))
    for (x,y),s in((p,1),(q,-1)):
        a=1.6; d.polygon([(px(x),px(y))]+([(px(x+s*a),px(y-.5)),(px(x+s*a),px(y+.5))] if not vert else [(px(x-.5),px(y+s*a)),(px(x+.5),px(y+s*a))]),fill=col)
    mx,my=(x1+x2)/2,(y1+y2)/2; f=F(2.4); bb=d.textbbox((px(mx),px(my)),t,font=f,anchor='mm'); d.rectangle([bb[0]-6,bb[1]-4,bb[2]+6,bb[3]+4],fill='white'); d.text((px(mx),px(my)),t,font=f,fill=col,anchor='mm')
dim((CF-50,CY-52.5),(CF+50,CY-52.5),'Ø 100'); dim((CB-50,CY-52.5),(CB+50,CY-52.5),'Ø 100')
dim((CF-11.75,CY-3),(CF+11.75,CY-3),'Ø 23,5'); dim((CF-32.3,CY-7),(CF-16.9,CY-7),'15,4'); dim((CF-24.6,CY-12.3),(CF-24.6,CY+12.3),'24,6',vert=True); dim((CF-32.3,CY+9),(CF+32.3,CY+9),'64,6')
dim((CB-16.2,CY+4),(CB+16.2,CY+4),'PIR 32,4',col=(40,90,220)); dim((CB+13.5,CY-12.05),(CB+13.5,CY+12.05),'24,1',vert=True,col=(40,90,220)); dim((CB-26,CY-6),(CB+26,CY-6),'sirene Ø 52',col=(200,110,20)); dim((CB-35,CY),(CB+35,CY),'gat Ø 70',col=(90,90,90))
save(im,'3-maattekening')
# 4. onderdelen met nummers
im,d=sheet('Ceiling node v4.10: onderdelen met nummers','Achterkant: enkel de klemmen, de pinheader en C1/C4 zijn onderdelen (zelf te solderen); de rondjes onderaan zijn testpunten')
import pcbnew
GR=(195,195,195); put(im,'pf1','F.Mask',False,CF,GR); put(im,'pf2','Edge.Cuts',False,CF); put(im,'pb1','B.Mask',True,CB,GR); put(im,'pb2','B.Silkscreen,Edge.Cuts',True,CB)
bd=pcbnew.LoadBoard(PCB)
for f in bd.GetFootprints():
    r=f.GetReference(); 
    if r[:2] in('TP','FC') or r[0] not in 'CDFJLQRSUB' or r in('C1','C4'): continue
    bb=f.GetBoundingBox(False); c=bb.GetCenter(); x,y=c.x/1e6-150,c.y/1e6-120; w_,h_=bb.GetWidth()/1e6,bb.GetHeight()/1e6
    bk=f.IsFlipped(); small=r[0] in 'RC' and max(w_,h_)<4
    t=Image.new('L',(px(8),px(3)),0); ImageDraw.Draw(t).text((px(4),px(1.5)),r,font=F(1.0 if small else 1.5,True),fill=255,anchor='mm')
    if h_>w_*1.15: t=t.rotate(90,expand=True)
    X=(CB-x) if bk else CF+x; Y=CY+y+(2.4 if bk and y<0 else -2.4 if bk else 0)
    im.paste((0,50,170),(px(X)-t.width//2,px(Y)-t.height//2),t)
save(im,'4-onderdelen')
# 5/6. koper
if '--koper' in sys.argv:
    im,d=sheet('Ceiling node v4.10: koper, buitenlagen','Links laag 1 (voorkant), rechts laag 4 (achterkant)')
    put(im,'c1','F.Cu,Edge.Cuts',False,CF,(170,30,30)); put(im,'c4','B.Cu,Edge.Cuts',True,CB,(30,60,170)); save(im,'5-koper-buitenlagen')
    im,d=sheet('Ceiling node v4.10: koper, binnenlagen','Links laag 2 (massavlak), rechts laag 3 (voeding), beide gezien vanaf de voorkant')
    d.rectangle([px(CB-50),px(CY+54),px(CB+50),px(CY+59)],fill='white'); d.rectangle([px(CF-50),px(CY+54),px(CF+50),px(CY+59)],fill='white')
    d.text((px(CF),px(CY+56.5)),'LAAG 2: MASSA',font=F(3.6,True),fill='black',anchor='mm'); d.text((px(CB),px(CY+56.5)),'LAAG 3: VOEDING (vanaf de voorkant gezien)',font=F(3.6,True),fill='black',anchor='mm')
    put(im,'c2','In1.Cu,Edge.Cuts',False,CF,(30,110,50)); put(im,'c3','In2.Cu,Edge.Cuts',False,CB,(150,90,20)); save(im,'6-koper-binnenlagen')
PAG[0].save(f'{OUT}/print-op-schaal-A4.pdf',save_all=True,append_images=PAG[1:],resolution=DPI,quality=92)

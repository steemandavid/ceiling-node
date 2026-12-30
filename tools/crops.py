# crops.py map oudevolledig : schemabeelden opnieuw uitsnijden op dezelfde plaats
import sys,glob,os,cv2,json
from PIL import Image
D,OLD=sys.argv[1:3]; o=cv2.imread(OLD,0); new=Image.open(D+'/preview/7-schema-volledig.png').convert('RGB')
for f in sorted(glob.glob(D+'/preview/*-schema-*.png')):
    n=os.path.basename(f)
    if n[0]=='7': continue
    t=cv2.imread(f,0); _,m,_,p=cv2.minMaxLoc(cv2.matchTemplate(o,t,cv2.TM_CCOEFF_NORMED)); h,w=t.shape
    if n[:2]=='13': h=142*20-p[1]
    print(n,round(m,3),p,(w,h)); new.crop((p[0],p[1],p[0]+w,p[1]+h)).save(f,optimize=True)

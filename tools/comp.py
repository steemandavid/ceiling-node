from PIL import Image,ImageDraw,ImageFont,ImageChops
T='/tmp/claude-1000/s/099863721060/scratchpad/r/'; D='/home/john/claudecode/projects/ceiling-node/ceiling-node-v4/preview/'
F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',s)
k=480/25.4
for n,out,t,sub in(('f','5-maattekening-voorkant.png','Voorkant (kamerzijde), Ø 100 mm','Cirkels: Ø 70 = gat in beton, Ø 66 = grens onderdelen achterkant, Ø 52 = sirene'),('b','6-maattekening-achterkant.png','Achterkant (gezien vanuit het plafond)','Cirkels: Ø 70 = gat in beton, Ø 66 = grens onderdelen achterkant, Ø 52 = sirene')):
    im=Image.open(T+n+'.png').convert('RGB'); 
    cx=150*k if n=='f' else (297-150)*k; cy=120*k; r=52.5*k
    c=im.crop((int(cx-r),int(cy-r),int(cx+r),int(cy+r))); W,H=c.size
    o=Image.new('RGB',(W,H+170),'white'); o.paste(c,(0,170)); d=ImageDraw.Draw(o); d.text((30,20),t,fill='black',font=F(56)); d.text((30,100),sub,fill='black',font=F(34)); o.save(D+out)
s=Image.open(T+'s.png').convert('RGB'); w,h=s.size; s.save(D+'7-schema-volledig.png')
for nm,b in (('8-schema-voeding.png',(.02,.03,.27,.99)),('9-schema-ingang-omschakeling-esp32.png',(.265,.03,.545,.99)),('10-schema-sensoren-geluid.png',(.55,.03,.98,.47)),('11-schema-leds-uitgangen.png',(.55,.47,.98,.9))):
    s.crop((int(b[0]*w),int(b[1]*h),int(b[2]*w),int(b[3]*h))).save(D+nm)

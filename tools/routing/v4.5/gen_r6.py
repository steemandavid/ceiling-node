s=open('post6.py').read(); h=s[:s.index("SW=['Net")]
open('r6.py','w').write(h+open('r6_body.py').read())

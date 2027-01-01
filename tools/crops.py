# crops.py map : schemabeelden uitsnijden uit 7-schema-volledig.png (rasterstappen van 2,54 mm)
import sys
from PIL import Image
D=sys.argv[1]; im=Image.open(D+'/preview/7-schema-volledig.png').convert('RGB'); k=im.width/(690/2.54)
for n,(a,b,c,d) in {'8-schema-voeding':(3,4,62,88),'9-schema-ingang-omschakeling-esp32':(61,4,128,162),'10-schema-sensoren-geluid':(128,4,230,78),'11-schema-leds-uitgangen':(128,77,230,162),'12-schema-usb-status-esd':(3,105,62,162),'13-schema-buffers':(229,4,268,42)}.items():
    im.crop(tuple(int(v*k) for v in (a,b,c,d))).save(f'{D}/preview/{n}.png',optimize=True)

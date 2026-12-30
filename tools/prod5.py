# prod5.py : gerbers, boormaten, BOM (csv + xlsx) en plaatsing. JLCPCB bestukt enkel de voorkant.
import pcbnew,csv,subprocess,sys,os,glob,zipfile,collections,json,re,shutil,urllib.request,time
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.utils import get_column_letter as CL
D,T=sys.argv[1:3]; N='ceiling-node-v4'; P=D+'/productie'; os.makedirs(P,exist_ok=True); PCB=f'{D}/{N}.kicad_pcb'
g=T+'/ger'; shutil.rmtree(g,ignore_errors=True); os.makedirs(g)
R=lambda *a: subprocess.run(a,check=True,capture_output=True)
R('kicad-cli','pcb','export','gerbers','--no-protel-ext' if False else '--subtract-soldermask','-l','F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts','-o',g+'/',PCB)
R('kicad-cli','pcb','export','drill','--format','excellon','--excellon-separate-th','--excellon-units','mm','-o',g+'/',PCB)
with zipfile.ZipFile(P+'/gerbers.zip','w',zipfile.ZIP_DEFLATED) as z: [z.write(f,os.path.basename(f)) for f in sorted(glob.glob(g+'/*'))]
b=pcbnew.LoadBoard(PCB); jlc=collections.OrderedDict(); zelf=collections.OrderedDict(); pos=[]; mis=[]
key=lambda r:(re.match(r'\D+',r)[0],int(re.search(r'\d+',r)[0]))
for f in sorted(b.GetFootprints(),key=lambda f:key(f.GetReference())):
    r=f.GetReference()
    if r[:2]=='TP' or r in('M1',) or (f.IsDNP() and r!='U11'): continue
    fl={q.GetName():q.GetText() for q in f.GetFields()}; lc=fl.get('LCSC',''); hand=f.IsFlipped()
    if not lc: mis.append(r)
    val=f.GetValue() if r[0]!='J' or not hand else ('Pinheader 1x3, 2,54 mm' if r=='J8' else 'Schroefklem 3,5 mm'); nm_=r if r[0]!='J' or not hand else f'{r} ({f.GetValue()})'
    k=(lc,val,str(f.GetFPID().GetLibItemName()),fl.get('MPN','')); (zelf if hand else jlc).setdefault(k,[]).append(nm_)
    if not hand and r!='U11': p=f.GetPosition(); pos.append((r,f.GetValue(),k[2],f'{p.x/1e6:.4f}mm',f'{-p.y/1e6:.4f}mm','Top',f'{f.GetOrientationDegrees()%360:.0f}'))
print('zonder LCSC',mis,'jlc',sum(map(len,jlc.values())),'regels',len(jlc),'zelf',{k[1]:v for k,v in zelf.items()})
with open(P+'/plaatsing-jlcpcb.csv','w',newline='') as f: w=csv.writer(f); w.writerow(['Designator','Val','Package','Mid X','Mid Y','Layer','Rotation']); w.writerows(pos)
CO2=[(k,v) for k,v in jlc.items() if v==['U11']]; assert CO2
with open(f'{P}/bom-jlcpcb.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['Comment','Designator','Footprint','JLCPCB Part #'])
    for k,v in jlc.items():
        if v!=['U11']: w.writerow([k[1],','.join(v),k[2],k[0]])
# voorraad en prijs
c=T+'/prijs.json'; info=json.load(open(c)) if os.path.exists(c) else {}
def q(k):
    d=json.dumps({"keyword":k,"currentPage":1,"pageSize":5}).encode(); r=urllib.request.Request("https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList/v2",d,{"Content-Type":"application/json","User-Agent":"Mozilla/5.0"})
    for e in ((json.load(urllib.request.urlopen(r,timeout=30))['data']['componentPageInfo'] or {}).get('list') or []):
        if e['componentCode']==k: return dict(mpn=e['componentModelEn'],merk=e['componentBrandEn'],voorraad=e['stockCount'],lib='basic' if e['componentLibraryType']=='base' else 'extended',prijs=[(x['startNumber'],x['productPrice']) for x in e['componentPrices']])
FC=[(('C383425','Klapferriet op de voedingskabel','(los)','ZCAT3035-1330-BK'),['FC1'])]
for k in [k for k in list(jlc)+list(zelf)]+[FC[0][0]]:
    if k[0] and k[0] not in info:
        try: info[k[0]]=q(k[0]); time.sleep(.3)
        except Exception as e: print(k[0],e)
json.dump(info,open(c,'w'))
def pr(lc,n):
    e=info.get(lc); 
    return None if not e or not e['prijs'] else ([p for s,p in sorted(e['prijs']) if s<=n] or [sorted(e['prijs'])[0][1]])[-1]
FN={}
def _f(refs,t):
    for r in refs.split(): FN[r]=t
_f('BZ1','Zoemer voor piepjes en deurbeldeuntjes'); _f('U1','Bewaakt de netspanning en schakelt om naar de accu'); _f('U2','Maakt 5 V voor de UPS-lader'); _f('U3','Maakt 5 V voor de print'); _f('U4','Maakt 3,3 V voor ESP32 en sensoren')
_f('U5','Schakelt 5 V van leds en versterker uit in spaarstand'); _f('U6','ESD-bescherming van USB'); _f('U7','Microcontroller met wifi en Bluetooth'); _f('U8','Temperatuur- en vochtsensor'); _f('U9','Luchtdruksensor'); _f('U10','Lichtsensor'); _f('U11','CO2-sensor (6 nodes)')
_f('U12','Microfoon voor de spraakassistent'); _f('U13','Versterker voor de luidspreker'); _f('U14','Zet het datasignaal van de RGB-leds om van 3,3 naar 5 V'); _f('U15','IR-ontvanger, om afstandsbedieningen in te leren'); _f('U16','Aparte stabiele 3,3 V voor CO2-sensor en microfoon')
_f('U17','Maakt 11,65 V uit de 18650-accu (bij stroomuitval)'); _f('L6','Spoel van de accu-omvormer'); _f('D24','Gelijkrichtdiode van de accu-omvormer'); _f('C88 C90','Ingangscondensator van een omvormer'); _f('C89 C91 C92','Uitgangscondensator van een omvormer'); _f('C93','Ontstoring'); _f('R50 R51 R52','Stelt de spanning van de accu-omvormer in')
_f('D1','Overspanningsbeveiliging van de ingang'); _f('D2 D3','Voorkomt terugstroom naar net of USB'); _f('D4 D5','Vrijloopdiode van sirene en zoemer'); _f('D6 D7 D8','Noodlicht (witte led)'); _f('D9 D10 D11 D12 D13 D14','IR-zender voor tv en stereo'); _f('D15','Groene statusled'); _f('D16 D17 D18 D19','ESD-bescherming van rookmelder, PIR en luidspreker'); _f('D20 D21 D22 D23','RGB-led: nachtlicht, alarm en status')
_f('F1 F2 F3','Herstelbare zekering van de ingang'); _f('FB1 FB2','Ontstoring van de luidsprekeruitgang'); _f('FB3','Ontstoring van de accu-omvormer'); _f('J4','USB-aansluiting om te programmeren')
_f('L1 L2','Spoel van de 5 V-omvormers'); _f('L3','Spoel van de 3,3 V-omvormer'); _f('L4','Spoel van het ingangsfilter'); _f('L5','Smoorspoel tegen storing via de voedingskabel')
_f('Q1 Q2','Omschakeling tussen net en accu'); _f('Q9 Q10 Q11 Q12','Polariteitsbrug van de ingang'); _f('Q3','Schakelt de sirene'); _f('Q4','Schakelt de zoemer'); _f('Q5','Schakelt en dimt het noodlicht'); _f('Q6','Begrenst de stroom van het noodlicht'); _f('Q7','Schakelt de IR-zender'); _f('Q8','Schakelt de statusled')
_f('C26 C28 C29 C30 C32 C36 C38 C41 C42 C43 C44 C45','Ontkoppelcondensator'); _f('C31 C34 C87','Ontkoppelcondensator'); _f('C50 C53 C55 C56 C57 C58 C59 C60 C61 C63 C64 C65 C66 C68 C70 C76 C51 C54 C62 C67 C69 C71 C75 C77 C39 C40 C73 C74 C72','Ontstoring')
_f('C2 C5 C3','Filter van een spanningsmeting'); _f('C8 C13 C18','Bootstrapcondensator van een omvormer'); _f('C46 C48','Filter van rookmelder- en PIR-ingang'); _f('C22','Zachte start van de schakelbare 5 V'); _f('C27','Resetvertraging van de ESP32'); _f('C49','Voedingsfilter van de IR-ontvanger')
_f('C6 C7 C11 C12 C16 C17','Ingangscondensator van een omvormer'); _f('C9 C10 C14 C15 C19 C20','Uitgangscondensator van een omvormer'); _f('C21 C23 C25 C33 C35 C37 C78 C79 C80 C81 C82 C83 C84 C85 C86','Buffercondensator'); _f('C52','Ingangsfilter'); _f('C24','Buffer van de schakelbare 5 V'); _f('C47','Voedingsfilter van de PIR'); _f('C1','Buffer van de ingang'); _f('C4','Buffer van de 12 V')
_f('R1 R2 R3 R4 R8 R9','Spanningsdeler voor spanningsmeting'); _f('R5 R6 R7','Aansturing van de accu-omschakeling'); _f('R10 R17 R19 R23 R25 R32 R35 R48','Houdt een signaal laag als het niet gestuurd wordt'); _f('R11 R12','USB-C-herkenning'); _f('R13 R14','Pull-up van reset en boot'); _f('R15 R16','Pull-up van de I2C-bus'); _f('R18','Beschermt de aan/uit-pin van de versterker'); _f('R21','Serieweerstand van de RGB-datalijn')
_f('R22 R24 R31 R34 R47','Gateweerstand van een MOSFET'); _f('R26','Verlaagt de spanning van de zoemer'); _f('R27','Voedt het contact van de rookmelder'); _f('R28 R30','Filter van rookmelder- en PIR-ingang'); _f('R29','Voedingsfilter van de PIR'); _f('R33','Meet de stroom van het noodlicht'); _f('R36 R37','Begrenst de stroom van de IR-zender'); _f('R38','Voedingsfilter van de IR-ontvanger'); _f('R39 R40 R41 R42 R43 R44 R45 R46','Aansturing van de polariteitsbrug'); _f('R49','Begrenst de stroom van de statusled')
_f('SW1','Resetknop'); _f('SW2','Bootknop'); _f('FC1','Ontstoring van de voedingskabel (zendamateur)'); _f('J1 J2','Schroefklem voor de 13,8 V-voeding'); _f('J3','Schroefklem: laadspanning naar het 18650-shield'); _f('J9','Schroefklem: accu van het 18650-shield'); _f('J5','Schroefklem voor de luidspreker'); _f('J6','Schroefklem voor de sirene'); _f('J7','Schroefklem voor de rookmelder'); _f('J8','Pinheader voor de PIR-module'); _f('Q13 Q14','Maakt een lege accu los'); _f('R53 R54','Stelt de 3,3 V in'); _f('R55 R56 R57','Aansturing van de accu-afschakeling'); _f('F4','Zekering van de accu'); _f('Q15 R58','Beschermt tegen een omgekeerd aangesloten accu'); _f('U18','Houdt een lege accu uitgeschakeld als de 3,3 V wegvalt'); _f('C94','Ontkoppelcondensator')
def func(v):
    g=collections.OrderedDict()
    for r in v: r=r.split()[0]; g.setdefault(FN[r],[]).append(r)
    if len(g)==1: return next(iter(g))
    return '; '.join(f"{t} ({', '.join(rs)})" for t,rs in sorted(g.items(),key=lambda x:-len(x[1])))
wb=Workbook(); wb.remove(wb.active); HF=Font(bold=True,color='FFFFFF'); HP=PatternFill('solid',fgColor='1F4E78')
def sheet(t,rows,n,note,extra=None):
    w=wb.create_sheet(t); w.append([note]); w['A1'].font=Font(italic=True); w.append(['Aantal printen',n]); w['A2'].font=Font(bold=True); w['B2'].fill=PatternFill('solid',fgColor='FFF2CC'); w.append([])
    H=['Referenties','Functie','Waarde','Footprint','LCSC-nummer','Fabrikantnummer','Fabrikant','Per print','Totaal nodig','Voorraad JLCPCB','Soort','Stukprijs USD','Kostprijs USD']; w.append(H)
    for c_ in w[4]: c_.font=HF; c_.fill=HP; c_.alignment=Alignment(vertical='center')
    r=5
    rows=sorted(rows,key=lambda q:-len(q[1])*(pr(q[0][0],len(q[1])*n) or 0))
    for k,v in rows:
        e=info.get(k[0]) or {}; w.append([', '.join(v),func(v),k[1],k[2],k[0],e.get('mpn') or k[3],e.get('merk'),len(v),f'=H{r}*$B$2',e.get('voorraad'),e.get('lib'),pr(k[0],len(v)*n),f'=I{r}*L{r}']); r+=1
    w.append([]); w.append(['Totaal']+[None]*6+[f'=SUM(H5:H{r-1})',f'=SUM(I5:I{r-1})',None,None,None,f'=SUM(M5:M{r-1})']); [setattr(c_,'font',Font(bold=True)) for c_ in w[r+1]]
    for i,x in enumerate((40,58,24,40,14,30,24,10,13,16,10,14,14),1): w.column_dimensions[CL(i)].width=x
    for row in w.iter_rows(min_row=5,max_row=r+1):
        row[0].alignment=row[1].alignment=Alignment(wrap_text=True,vertical='top'); row[11].number_format='0.0000'; row[12].number_format='0.00'
        for c_ in row[2:]: c_.alignment=Alignment(vertical='top')
    w.freeze_panes='B5'; w.auto_filter.ref=f'A4:M{r-1}'; w.page_setup.orientation='landscape'; w.page_setup.fitToWidth=1; w.page_setup.fitToHeight=0; w.sheet_properties.pageSetUpPr.fitToPage=True
dt='Voorraad en prijs uit de JLCPCB-catalogus op 30/12/2026; prijs volgens de aantallen in dit blad, zonder bestukkingskosten. Gesorteerd op kostprijs, hoogste eerst.'
sheet('JLCPCB',[(k,v) for k,v in jlc.items() if v!=['U11']],20,'Door JLCPCB te bestukken, voorkant, alle 20 printen in een bestelling. '+dt)
sheet('CO2-sensor',CO2,6,'Zelf te solderen op de voorkant, enkel op de 6 printen met CO2-meting. Apart te bestellen, bv. bij LCSC. '+dt)
sheet('Zelf te solderen',list(zelf.items())+FC,20,'Zelf te solderen op de achterkant, en het losse klapferriet. Apart te bestellen, bv. bij LCSC. '+dt)
sheet('Prototype JLCPCB',[(k,v) for k,v in jlc.items() if v!=['U11']],2,'Prototype: JLCPCB bestukt er minstens 2. '+dt)
sheet('Prototype zelf te solderen',list(zelf.items())+FC,2,'Prototype: klemmen, pinheader, C1, C4 en klapferriet voor 2 printen. '+dt)
# budget: prototype en serie
ext=lambda c: sum((info.get(k[0]) or {}).get('lib')=='extended' for k,v in jlc.items() if c or v!=['U11'])
E1,E2=ext(True),ext(False); pads=sum(1 for f in b.GetFootprints() if not f.IsFlipped() and not f.IsDNP() and f.GetReference()!='U11' for p in f.Pads() if p.GetNumber())
soort=sum(v!=['U11'] for v in jlc.values()); last=lambda t:f"='{t}'!M{wb[t].max_row}"
w=wb.create_sheet('Budget',0); w.append(['Ruw budget, 30/12/2026. Geel = schatting zonder offerte, zelf aan te passen. Zonder UTP-kabel (ligt er al) en gereedschap.']); w['A1'].font=Font(italic=True)
w.append(['Euro per dollar',.94,'ECB, 29/12/2026: 1 euro = 1,0662 dollar']); w.append(['Btw',.21]); Y=PatternFill('solid',fgColor='FFF2CC'); tot={}
def blok(titel,rows,n,extra=None):
    w.append([]); w.append([titel]); w.cell(w.max_row,1).font=Font(bold=True,size=13); w.append(['Post','Aantal','Stukprijs USD (excl. btw)','Stukprijs EUR (incl. btw)','Totaal EUR','Toelichting'])
    for c_ in w[w.max_row]: c_.font=HF; c_.fill=HP; c_.alignment=Alignment(wrap_text=True)
    a=w.max_row+1
    for p_,n_,u,e_,t_,g_ in rows:
        r=w.max_row+1; w.append([p_,n_,u,e_ if u is None else f'=C{r}*$B$2*(1+$B$3)',f'=B{r}*D{r}',t_]); w.cell(r,3).number_format='0.0000' if u==.0016 else '0.00'; w.cell(r,4).number_format='0.00'; w.cell(r,5).number_format='0.00'
        if g_: w.cell(r,3 if u is not None else 4).fill=Y
    z=w.max_row; w.append(['Totaal',None,None,None,f'=SUM(E{a}:E{z})']); w.append(['Onvoorzien 15 %',None,None,None,f'=E{z+1}*0.15']); w.append(['Totaal met onvoorzien',None,None,None,f'=E{z+1}+E{z+2}'])
    if n>1: w.append(['Per node',None,None,None,f'=E{z+3}/{n}'])
    for q_ in range(z+1,w.max_row+1): w.cell(q_,1).font=w.cell(q_,5).font=Font(bold=True); w.cell(q_,5).number_format='0.00'
    tot[titel]=z+3
OP=[('Opstart en stencil bestukking (Standard, 1 kant)',1,33.77,None,'JLCPCB: 25,56 + 8,21 USD per bestelling',0),('Laadkosten per soort onderdeel (Standard)',soort,1.53,None,'JLCPCB: per soort, per bestelling, ongeacht het aantal printen',0),
('Handlingkosten',1,14.93,None,'JLCPCB rekent dit bij als Standard minder dan 14,93 USD duurder is dan Economic, als beide kunnen. Mogelijk niet van toepassing',1)]
blok('A. Prototype: 5 kale printen, 2 bestukt, 1 volledig afgewerkt',[('Onderdelen, 2 printen',1,last('Prototype JLCPCB'),None,'Som van het blad Prototype JLCPCB',0),('Minimumafname en verlies bij het bestukken',1,25,None,'Schatting',1)]+OP+[('Soldeerpunten',pads*2,.0016,None,'JLCPCB-tarief',0),
('5 kale prints, 4 lagen, wit',1,45,None,'Schatting, ook technische opstartkosten; offerte opvragen',1),('Verzending JLCPCB',1,25,None,'Schatting',1),('Invoerrechten en inklaring',1,None,15,'Schatting',1),
('Klemmen, pinheader, C1/C4 en klapferriet',1,last('Prototype zelf te solderen'),None,'Som van het blad, voor 2 printen',0),('Verzending losse onderdelen (LCSC)',1,12,None,'Schatting',1),
('18650-shield en accu',1,None,0,'In huis',0),('HC-SR501',1,None,0,'In huis',0),('Sirene 12 V',1,None,4,'Schatting',1),('Luidspreker 8 ohm',1,None,4,'Schatting',1),('3D-geprinte houder',1,None,1.5,'Schatting, enkel filament',1),('Voeding 13,8 V',1,None,0,'Niet gerekend: labvoeding op de werktafel',0)],1)
blok('B. Serie: 20 nodes, later te bestellen',[('Onderdelen, 20 prints',1,last('JLCPCB'),None,'Som van het blad JLCPCB',0),('Minimumafname en verlies bij het bestukken',1,25,None,'Schatting',1)]+OP+[('Soldeerpunten',pads*20,.0016,None,'JLCPCB-tarief',0),
('20 kale prints, 4 lagen, wit',1,90,None,'Schatting: offerte opvragen',1),('Verzending JLCPCB',1,45,None,'Schatting',1),('Invoerrechten en inklaring',1,None,40,'Schatting',1),
('CO2-sensor SCD40, 6 stuks',1,last('CO2-sensor'),None,'Som van het blad, zelf te solderen',0),('Klemmen, pinheader, C1/C4 en klapferriet',1,last('Zelf te solderen'),None,'Som van het blad',0),('Verzending losse onderdelen (LCSC)',1,20,None,'Schatting',1),
('18650-shield (5 V-versie)',20,None,0,'In huis',0),('18650-accu Keeppower 2600 mAh, beschermd',20,None,5.75,'NKON, prijs per 10, incl. btw (pagina van juli 2026)',0),('HC-SR501',20,None,0,'In huis',0),('Sirene 12 V',20,None,4,'Schatting',1),('Luidspreker 8 ohm',20,None,4,'Schatting',1),('3D-geprinte houder',20,None,1.5,'Schatting, enkel filament',1),
('Voeding 13,8 V',1,None,70,'Schatting; bv. Mean Well RSP-320-13.5 (regelbaar 12 tot 15 V, 320 W), vanaf ca. 50 euro',1)],20)
w.append([]); w.append(['A + B samen',None,None,None,'='+'+'.join(f'E{r}' for r in tot.values())]); w.cell(w.max_row,1).font=w.cell(w.max_row,5).font=Font(bold=True,size=13); w.cell(w.max_row,5).number_format='0.00'
w['B3'].number_format='0%'
for i,x in enumerate((58,10,15,15,13,100),1): w.column_dimensions[CL(i)].width=x
print('extended',E1,E2,'pads',pads)
wb.save(P+'/bom-ceiling-node-v4.xlsx'); shutil.copy(P+'/plaatsing-jlcpcb.csv',T+'/pos.csv')
print('niet gevonden',[k for k,v in info.items() if not v]); print('weinig voorraad',{k:v['voorraad'] for k,v in info.items() if v and v['voorraad']<1500})

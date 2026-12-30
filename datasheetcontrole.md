# Controle datasheets en footprints, ceiling-node v4.9 (30/12/2026)

Alles is op papier gecontroleerd (datasheet, footprint, ERC, DRC). Er is nog niets gebouwd of gemeten.

## Fouten gevonden en aangepast

| Onderdeel | Probleem | Aanpassing |
|---|---|---|
| Microfoon (U12) | ICS-43434 heeft de opening onderaan en kan dus niet zonder gat op de voorkant | Vervangen door MP34DT05-A (opening bovenaan, PDM); 100k naar GND op de datalijn (R17) |
| CO2-sensor SCD40 (U11) | Voeding mag max. 30 mV schommelen, piek ca. 205 mA | Eigen 3,3 V-regelaar AP2112K-3.3 (U16), ook voor de microfoon |
| Versterker MAX98357A (U13) | Aan/uit-pin mag niet boven zijn eigen voeding komen, en die kan later opkomen | 10k in serie (R18) |
| IR-zender TSAL6400 | Bundel van maar ±25°, recht naar de vloer | 6 brede leds (±60°) verspreid over de rand; sinds v4.5 XL-2835IR-T202, ca. 95 mA per reeks |
| Lichtsensor LTR-303 (U10) | Datasheet vraagt 1 µF | C31 = 1 µF |
| Accu en PIR | JST-stekkers | Schroefklemmen J3 en J9 (elk 2P) voor het shield, pinheader J8 voor de PIR (v4.7) |
| Klemmen KF350 | KiCad-footprint was van een ander merk | Eigen footprints volgens de Kefa-tekening |

## Per onderdeel

| Onderdeel | Grens volgens datasheet | In ons ontwerp | Oordeel |
|---|---|---|---|
| AP63205 (U2, U3) | 3,8 tot 32 V in, 2 A | 13,8 V; pinout, spoel en condensatoren volgens datasheet | ok |
| AP63200 (U4) | zelfde pinout; 0,8 V referentie; voor 3,3 V raadt de tabel 6,8 uH aan, 2,2 tot 10 uH bruikbaar | 68k / 22k = 3,27 V; 10 uH | ok, stabiliteit bij wifi-pieken meten op het prototype |
| SMBJ15CA (D1, beide richtingen) | sperspanning 15 V, klemt op 24,4 V | 13,8 V, regelaars verdragen 32 V | ok, voeding nooit boven 15 V |
| PTC SMD1812P110TF/24 (F1-F3) | 1,1 A vasthouden bij 20 °C, 24 V | ca. 1,3 A verdeeld over J1 en J2 | ok als beide klemmen aangesloten zijn; te krap bij 2 A laadstroom |
| Polariteitsbrug AO3407A + AO3404A (Q9-Q12) | 30 V, gate ±20 V | gate ca. 9,5 V bij 13,8 V, 16,8 V bij 24,4 V | ok |
| ACM7060-701 (L5) | 4 A; ca. 7 ohm op 1 MHz, 70 op 10 MHz, 700 op 100 MHz | ca. 1,3 A | ok; onder 10 MHz weinig effect |
| Spoel 10 uH (L4) | 2,45 A | ca. 1,3 A | ok |
| PESD5V0S1BA (D16-D19) | 5 V | 3,3 tot 5 V signalen | ok |
| Groene led NCD0805G1 (D15) | 20 mA, Vf 2,8 V typ. | ca. 6,5 mA uit 5 V | ok |
| SS34 / SS14 | 40 V | 13,8 V | ok |
| AO3407A / AO3400A | 30 V; AO3407A gate ±20 V | 13,8 V | ok |
| AP2112K-3.3 | 6 V in, 600 mA | 5 V, piek ca. 205 mA | ok |
| ESP32-S3-WROOM-1-N16R8 | 3,0 tot 3,6 V | 3,3 V; GPIO35-37 en opstartpinnen vrijgelaten | ok |
| SHT40, SPA06-003, LTR-303 | tot 3,6 V | 3,3 V; adressen 0x44, 0x77, 0x29 (SCD40 0x62) | ok |
| MAX98357A | 2,5 tot 5,5 V; uit via SD_MODE: 0,6 uA typ., 2 uA max. | 5 V, blijft altijd aan; SD_MODE op GPIO47, laag bij het opstarten (R19) | ok |
| WS2812B-V6 | max. 5,3 V; in rust hoogstens 1 uA | 5 V, blijft altijd aan; data via 74AHCT1G125 | ok |
| XL-2835UWC (wit) | 150 mA | 95 mA | ok |
| XL-2835IR-T202 (D9-D14) | 100 mA continu, 200 mA piek | ca. 95 mA, max. ca. 101 mA, enkel gepulst | ok; nooit continu aansturen. Kathode is het KLEINE soldeervlak, omgekeerd aan de witte 2835-leds: eigen footprint |
| MLT-8530 | 2,5 tot 4,5 V | ca. 4,4 V blokgolf via 2,2 ohm | ok; zonder weerstand 5 V, buiten de grens |
| IRM-H638T | 2,7 tot 5,5 V | 3,3 V via RC-filter | ok |
| USB-C TYPE-C-31-M-12, USBLC6 | 5 V | 5 V | ok |
| Elko's | 35 V | 13,8 V | ok |

Footprints: van elk type zijn padnummers, afmetingen en polariteit naast de datasheet gelegd.

## Mechanisch

- Print Ø 100 mm, 1,6 mm dik. Achterkant: enkel schroefklemmen, C1 en C4, binnen het gat van Ø 70 mm; daarnaast testpads.
- Hoogste onderdelen achteraan 8,8 mm (klemmen), vooraan 6,5 mm (SCD40).
- USB-C linksboven op de voorkant, BOOT en RESET onderaan; stekker gaat zijdelings in.
- Lensgat Ø 23,5 mm voor de HC-SR501, lens gemeten Ø 22,8 mm; module 32,4 x 24,1 mm erachter, 13,4 mm hoog. Enkel de plastic lenshouder raakt de print, dus er mogen sporen onder liggen.
- Twee openingen voor de sirene, elk 15,4 x 24,6 mm (357 mm2 per kant).
- Geen schroefgaten meer. De houder kan met haakjes in de uiteinden van de openingen klikken.
- SHT40 (U8) en SPA06 (U9) staan op een eiland met freesgleuven van 1,5 mm rondom, zonder massavlak.
- U13 heeft een eigen 3D-model; het model uit KiCad bestond niet.
- 6 IR-leds op 0, 60, 120, 180, 240 en 300 graden. 25 testpads achteraan.

## Spoorbreedte

- Doel: 1,5 mm voor ingang en 12 V, 1,0 mm voor 5 V en 3,3 V, 0,5 mm voor leds, luidspreker en andere middelgrote stromen.
- Aandeel op volle breedte: ingang 86 %, 12 V en accu 73 %, 5 V en 3,3 V 82 %, middelgrote stromen 97 %. De rest is smaller bij de aansluitingen en op krappe doorgangen, meestal 0,6 mm of meer.
- Smaller dan 0,6 mm: 5 V 7 mm, accucircuit 7 mm (samen over de hele print). 3,3 V: 25 mm, bewust dun naar het sensoreiland (warmte).

## Eindcontrole

- ERC: 0 fouten, 1 onschuldige waarschuwing (thermisch vlak van U13).
- DRC: 0 open verbindingen, 0 kortsluitingen, 0 afstandsfouten, 0 losse sporen of via's. De netten komen overeen met het schema; de 199 pariteitsmeldingen gaan enkel over tekstvelden (Description, Datasheet).
- Laag 2 is een massavlak zonder sporen.
- Schakelsporen van de drie verlagende omvormers: 3,0 tot 4,5 mm; van de accu-omvormer: ongeveer 7 mm, enkel op de bovenlaag.
- Resterende meldingen: 9 massa-aansluitingen met minder koperbruggen (allemaal verbonden), 3 overlappende vrije zones van klemmen die bewust tegen elkaar staan (J3/J9, J7/J8, J1/J8), opdruk van U9 en D22 op een soldeervlak en USB-opdruk aan de rand.
- Nog niet nagekeken: draairichting van de onderdelen in de plaatsingsviewer van JLCPCB.

## Accu-omvormer (v4.6)

| Punt | Datasheet MT3608 | Ontwerp |
|---|---|---|
| Ingang | 2 tot 24 V | 3,0 tot 4,2 V |
| Stroomlimiet schakelaar | typ. 4 A | accustroom ca. 1,4 A bij volle belasting, ca. 1,8 A bij een bijna lege accu (berekend, 85 % rendement) |
| Uitgang | 0,6 V x (1 + R1/R2) | 100k / (5k1 + 330) = 11,65 V, ca. 11,3 tot 12,0 V met toleranties |
| Spoel | 4,7 tot 22 uH | 4,7 uH, 3,3 A |
| Condensatoren | 22 uF in en uit | 2x 22 uF in, 3x 22 uF uit (ze verliezen waarde bij 12 V) |
| Rust | max. 0,2 mA, schakelend max. 2,2 mA | ver onder de grens van 60 mA voor het laden met een TP4056 |

- Geschatte belasting op accu: sirene 200 mA + noodlicht 95 mA + ESP32 en sensoren ca. 90 mA = 385 mA bij 12 V (4,6 W).
- 11,65 V ligt onder de netspanning, zodat de accu normaal niet bijspringt bij spanningsval over de kabel.
- De MT3608 stopt pas onder 2 V. Sinds v4.7 schakelt de node de accu zelf af rond 3,0 V; de beveiliging in de accu en op het shield blijft als reserve.

### Afschakeling van een lege accu (v4.8)

- De ESP32 trekt BAT_EN (GPIO10, open drain) laag. U17 stopt en Q13 opent.
- **Fout in v4.7:** bij het wegzakken van de 3,3 V reset de ESP32 rond 2,44 V en laat hij de pin los. BAT_EN werd dan 2,44 V x 22k / 32k = 1,68 V, genoeg om Q14 (0,65 tot 1,45 V) en U17 (1,5 V) weer in te schakelen.
- **Oplossing:** U18 (TLV803S) trekt BAT_EN zelf laag zodra de 3,3 V onder 2,93 V zakt (2,87 tot 2,99 V), dus voor de ESP32 loslaat. Zijn uitgang is geldig tot 1,1 V.
- Onder 1,1 V is BAT_EN hoogstens 0,76 V. Zou de omvormer in een uiterste geval toch aanlopen, dan schakelt U18 hem boven 1,1 V meteen weer uit, minstens 120 ms lang.
- De accu komt pas terug als de 3,3 V minstens 120 tot 280 ms aanwezig is, dus met netspanning of USB. **Een node met enkel een accu start daarom niet.**
- Keerzijde: zakt de 3,3 V op accu langer dan ca. 10 us onder 2,93 V, dan gaat de node uit tot de netspanning terug is. De marge is 0,34 V bij 3,27 V (ca. 0,2 V met alle toleranties). Nameten bij wifi-pieken op het prototype.
- Bij een herstart van de ESP32 zelf houdt R55 de accu ingeschakeld: BAT_EN is dan 3,27 V x 22k / 32k = 2,25 V. Nodig: 1,5 V voor U17, hoogstens 1,45 V voor Q14.
- R57 houdt BAT_EN laag als er via de accumeting een kleine lekstroom in de uitgeschakelde 3,3 V loopt.
- Sinds v4.9 schakelt de node de accu ook af als er nog een zwakke netspanning is (9 tot ca. 11,5 V): dan levert de accu mee zonder dat de node op accu lijkt te werken. Boven 3,6 V komt de accu terug.
- Na het afschakelen blijven over: R50 tot R52 (ca. 28 uA), de accumeting R8/R9 (ca. 15 uA), U17 in rust en het eigen verbruik van het shield (gemeten 0,348 mA met de schakelaar aan).

### Zekering en ompoolbeveiliging van de accu (v4.9)

| Onderdeel | Datasheet | Ontwerp |
|---|---|---|
| F4, 0468003.NRHF | 3 A, 32 V, 50 A afschakelvermogen; 19,5 mohm; 6 A: 1 tot 120 s; 9 A: 0,05 tot 1,5 s; continu hoogstens 75 % = 2,25 A | berekend 1,4 A, hoogstens ca. 1,8 A |
| Q15, AO3401A in de plus | gate +/-12 V; hoogstens 85 mohm bij 2,5 V, 60 bij 4,5 V; drempel hoogstens 1,3 V | gate via R58 aan massa, dus 3,0 tot 4,2 V |

- **Waarom in de plus:** de massa van de laadingang (J3) en de min van de accu zijn op het shield doorverbonden (gemeten). In v4.8 zat Q15 in de min en liep de stroom er in normaal bedrijf via J3 omheen. Een los minpunt op J9 heeft dus geen zin.
- J9 pin 1 is niet aangesloten. Het shield hangt aan drie draden: 5V+, GND en BAT+. De GND-draad voert ook de accustroom (tot ca. 1,8 A): soldeer hem aan de min van de accu op het shield, niet aan het dunne pootje van de micro-USB. Pad 2 van J3 heeft daarom bredere koperbruggen (1 mm).
- GND en BAT+ verwisseld: de gate van Q15 is niet lager dan zijn source en zijn interne diode spert. Er loopt geen accustroom.
- **5V+ en BAT+ verwisseld:** op de micro-USB-ingang staat geen spanning (gemeten met accu, zonder lader). De node meet dus geen accu en laat U2 uit. Er komt geen 5 V op de accu, tenzij iemand "Lege accu toch laden" indrukt.
- **Blijft over:** GND en 5V+ verwisseld kan de laadchip van het shield beschadigen. Meet altijd na vóór het aansluiten.
- Verlies tussen J9 en U17 bij 1,8 A: F4 20 + Q15 hoogstens 85 + sporen ca. 90 mohm = hoogstens ca. 0,35 V (v4.8: ca. 0,17 V, met Q15 in de min). De gemeten accuspanning ligt onder volle belasting dus iets te laag, en de node schakelt iets vroeger af.

### Lader aan en uit (v4.9)

- U2 werkt enkel als GPIO16 hoog is. AP63205: aan boven 1,15 tot 1,23 V, uit onder 1,05 tot 1,15 V. R10 (100k) houdt de pin laag bij het opstarten; de interne pull-up van 1,5 uA geeft daar 0,15 V.
- De ESP32 laadt enkel met netspanning, bij 2,5 tot 4,35 V en 1 tot 45 graden (sensor in de kamer, dus een benadering van de temperatuur bij de accu).
- Een accu waarvan de beveiliging is uitgevallen, meet 0 V en laadt niet vanzelf. Daarvoor is er de verborgen knop "Lege accu toch laden" (30 minuten).
- Werkt de ESP32 niet, dan laadt de accu niet.

### Omschakeling met een diode (v4.9)

- Net: 13,8 V min brug en D2 = ca. 13,4 V. Accu: 11,65 V min D25 = ca. 11,3 V. De hoogste wint, zonder schakeltijd.
- Kan omdat de accukant altijd lager ligt dan een normale netspanning. Verlies ca. 0,35 V, ongeveer 3 %.
- Bij de langste kabel (1,9 ohm) springt de accu bij boven ca. 1,1 A in plaats van 1,3 A. Dat is kort en zonder gevolg.
- D25 en D24 staan in serie: ook als een van beide kortsluit, komt de 13,4 V niet op de accu.

Gemeten aan het shield (29/12/2026): 5 V-uitgang 4,96 tot 5,06 V onbelast; 720 mA in ca. 6,4 ohm bij 1,14 A uit de accu, 75 min zonder merkbare opwarming; 0,348 mA in rust met de schakelaar aan; laadstroom 0,5 A; alle massa's doorverbonden; 99,4 x 29 x 23,8 mm met accu.

## Sirene

Zelfde type als in de ESP32 launch controller: daar rechtstreeks op 9,0 tot 12,6 V, minder dan 200 mA continu, MOSFET in de min-leiding. Continu aansturen: bij pulsen van 500 ms klinkt ze stiller. Niet getest boven 12,6 V, en niet 15 minuten aan een stuk.

## USB

- USB-C linksboven, vlak bij de ESP32. D+ 38,4 mm en D- 38,2 mm, elk 2 via's, naast elkaar boven het massavlak (v4.4: 89 en 85 mm, 11 en 9 via's). Lengtes inclusief de dubbele contacten en de ESD-beveiliging. USB full speed (12 Mbit/s). Niet als 90 ohm-paar berekend; testen op het prototype.
- Terugvaloptie: testpads TXD en RXD met de knoppen BOOT en RESET.

## Storing (zendamateur) en ESD

- Ingang: gemeenschappelijke smoorspoel L5, 10 uH + condensatoren (in beide richtingen: ook de schakelstoring van de regelaars, ca. 1,1 MHz, blijft zo van de kabel weg).
- 100 nF en 1 nF bij de kabelklemmen en voedingen; ESD-diodes op rookmelder, PIR en luidspreker; USBLC6 op USB; I2C-pull-ups 2,2k.
- Niet opgelost op de print: 160 tot 40 m als common-mode-stroom op de UTP-kabel (ferrietkern FC1 op de kabel, 2 tot 3 windingen; helpt op 160 en 80 m maar beperkt), en instraling in de HC-SR501 zelf.

## Nog open

- Storingstest: node laten werken terwijl er op elke band gezonden wordt, en luisteren of de node zelf stoort.

- 18650-shield: BAT+ belasten met ongeveer 1,6 A of meer, om te zien of de beveiliging te vroeg ingrijpt.
- Omvormer U17 op het prototype: spanning, warmte en rimpel bij volle belasting, en of de 12 V niet wegvalt bij het omschakelen.
- De antenne zit 1,6 mm van het beton: wifibereik testen met het prototype.
- Sirene: maten van het echte exemplaar nameten voor de bestelling. (HC-SR501: gemeten.)
- Afschakeling bij een lege accu testen (blijft de node uit?), en de accumeting vergelijken met een multimeter.
- 3D-geprinte houder voor print, PIR-module, sirene en 18650-shield.

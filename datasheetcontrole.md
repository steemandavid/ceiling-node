# Controle datasheets en footprints, ceiling-node v4.11 (01/01/2027)

Alles is op papier gecontroleerd (datasheet, footprint, ERC, DRC). Er is nog niets gebouwd of gemeten.

## Fouten gevonden en aangepast

| Onderdeel | Probleem | Aanpassing |
|---|---|---|
| Microfoon (U12) | ICS-43434 heeft de opening onderaan en kan dus niet zonder gat op de voorkant | Vervangen door MP34DT05-A (opening bovenaan, PDM); 100k naar GND op de datalijn (R17) |
| CO2-sensor SCD40 (U11) | Voeding mag max. 30 mV schommelen, piek ca. 205 mA | Eigen 3,3 V-regelaar AP2112K-3.3 (U16), ook voor de microfoon |
| Versterker MAX98357A (U13) | Aan/uit-pin mag niet boven zijn eigen voeding komen, en die kan later opkomen | 10k in serie (R18) |
| IR-zender TSAL6400 | Bundel van maar ±25°, recht naar de vloer | 6 brede leds (±60°) verspreid over de rand; sinds v4.5 XL-2835IR-T202, ca. 95 mA per reeks |
| Lichtsensor LTR-303 (U10) | Datasheet vraagt 1 µF | C31 = 1 µF |
| PIR | JST-stekker | Pinheader J8, recht tegenover de module (v4.7) |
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
- 6 IR-leds op 0, 60, 120, 180, 240 en 300 graden. 21 testpads achteraan.

## Spoorbreedte

- Doel: 1,5 mm voor ingang en 12 V, 1,0 mm voor 5 V en 3,3 V, 0,5 mm voor leds, luidspreker en andere middelgrote stromen.
- Aandeel op volle breedte: ingang 86 %, 12 V 73 %, 5 V en 3,3 V 82 %, middelgrote stromen 97 %. De rest is smaller bij de aansluitingen en op krappe doorgangen, meestal 0,6 mm of meer.
- Smaller dan 0,6 mm: 5 V 9 mm (samen over de hele print). 3,3 V: 26 mm, bewust dun naar het sensoreiland (warmte).

## Eindcontrole

- ERC: 0 fouten, 1 onschuldige waarschuwing (thermisch vlak van U13).
- DRC: 0 open verbindingen, 0 kortsluitingen, 0 afstandsfouten, 0 losse sporen of via's. De netten komen overeen met het schema; de 199 pariteitsmeldingen gaan enkel over tekstvelden (Description, Datasheet).
- Laag 2 is een massavlak zonder sporen.
- Schakelsporen van de twee verlagende omvormers: 3,0 en 3,5 mm.
- Resterende meldingen: 2 massa-aansluitingen met minder koperbruggen (allemaal verbonden), 3 overlappende vrije zones (J7/J8 en J1/J8 staan bewust tegen elkaar; J10 staat met zijn vrije zone tegen de ESP32-module, maar de pinheader zelf komt op de achterkant), opdruk van U9 op een soldeervlak en USB-opdruk aan de rand.
- Nog niet nagekeken: draairichting van de onderdelen in de plaatsingsviewer van JLCPCB.

## Warmte (berekend, niet gemeten)

| Onderdeel | Situatie | Verlies | Opwarming |
|---|---|---|---|
| U3 (5 V) | 1 A, zware belasting (rendement ca. 94 %) | ca. 0,3 W, spoel inbegrepen | hoogstens ca. 30 graden |
| U4 (3,3 V) | 0,3 A (rendement ca. 91 %) | ca. 0,1 W | ca. 10 graden |
| D2 | 0,4 A, volledig alarm | ca. 0,2 W | klein |
| Q5 (noodlicht) | 95 mA; de LED-spanning is op 9,3 V geschat | ca. 0,3 W | ca. 40 graden |

- Rendement uit figuur 4 van de datasheet van de AP632xx (12 V in), 89 graden per watt voor de behuizing.
- De opwarming komt boven op de temperatuur van de lucht rond de print. Meet U3, U4 en Q5 na op het prototype, en vergelijk de temperatuursensor met een thermometer.

## Voeding zonder accu (v4.10)

- **Weg:** lader (U2), omvormer (U17), afschakeling (Q13, Q14, U18), ompoolbeveiliging en zekering van de accu (Q15, F4), omschakeldiode (D25), accumeting en de klemmen J3 en J9. In totaal 42 onderdelen en 4 testpads. Geen nieuwe onderdelen.
- **Netlijst vergeleken met v4.9:** enkel deze onderdelen verdwenen; enkel de ESP32-pinnen GPIO2, GPIO10 en GPIO16 kwamen vrij.
- **D2 blijft:** anders komt de 5 V van USB via de polariteitsbrug en de kabel bij de andere nodes terecht. Hij houdt ook C4 vol als de ingang kort wegzakt.
- **Spanning op de node:** 13,8 V min brug en D2 = ca. 13,4 V, bij de langste kabel (1,9 ohm) nog ca. 12,6 V bij 385 mA.
- **Belasting bij volledig alarm:** sirene 200 mA + noodlicht 95 mA + ESP32 en sensoren ca. 90 mA = 385 mA (4,6 W bij 12 V). Voor 20 nodes ca. 7,7 A.
- **Koper:** dode takken van de verwijderde onderdelen zijn weggehaald (ca. 260 mm). De berekende weerstand van de overblijvende voedingssporen is hoogstens 0,6 mohm veranderd.
- **Zekering per kabel in het rack:** nodig, want F1 tot F3 zitten aan het einde van de kabel. Een kortsluiting in de kabel zelf krijgt anders de volle stroom van de voeding.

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

- De antenne zit 1,6 mm van het beton: wifibereik testen met het prototype.
- Sirene: maten van het echte exemplaar nameten voor de bestelling. (HC-SR501: gemeten.)
- 3D-geprinte houder passen met de echte print, PIR-module en sirene.
- Voeding op de UPS: looptijd meten met alle nodes, en nakijken of de nodes blijven werken als de UPS overschakelt.

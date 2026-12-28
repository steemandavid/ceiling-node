# Controle datasheets en footprints, ceiling-node v4.5 (28/12/2026)

Alles is op papier gecontroleerd (datasheet, footprint, ERC, DRC). Er is nog niets gebouwd of gemeten.

## Fouten gevonden en aangepast

| Onderdeel | Probleem | Aanpassing |
|---|---|---|
| Microfoon (U12) | ICS-43434 heeft de opening onderaan en kan dus niet zonder gat op de voorkant | Vervangen door MP34DT05-A (opening bovenaan, PDM); 100k naar GND op de datalijn (R17) |
| CO2-sensor SCD40 (U11) | Voeding mag max. 30 mV schommelen, piek ca. 205 mA | Eigen 3,3 V-regelaar AP2112K-3.3 (U16), ook voor de microfoon |
| Versterker MAX98357A (U13) | Aan/uit-pin mag niet boven zijn eigen voeding komen, en die gaat uit in spaarstand | 10k in serie (R18) |
| IR-zender TSAL6400 | Bundel van maar ±25°, recht naar de vloer | 6 brede leds (±60°) verspreid over de rand; sinds v4.5 XL-2835IR-T202, ca. 95 mA per reeks |
| Lichtsensor LTR-303 (U10) | Datasheet vraagt 1 µF | C31 = 1 µF |
| UPS en PIR | JST-stekkers | Schroefklemmen J3 (2P), J9 (3P), J8 (3P) |
| Klemmen KF350 | KiCad-footprint was van een ander merk | Eigen footprints volgens de Kefa-tekening |

## Per onderdeel

| Onderdeel | Grens volgens datasheet | In ons ontwerp | Oordeel |
|---|---|---|---|
| AP63205 / AP63203 | 3,8 tot 32 V in, 2 A | 13,8 V; pinout, spoel en condensatoren volgens datasheet | ok |
| SMBJ15CA (D1, beide richtingen) | sperspanning 15 V, klemt op 24,4 V | 13,8 V, regelaars verdragen 32 V | ok, voeding nooit boven 15 V |
| PTC SMD1812P110TF/24 (F1-F3) | 1,1 A vasthouden bij 20 °C, 24 V | ca. 1,3 A verdeeld over J1 en J2 | ok als beide klemmen aangesloten zijn; te krap bij 2 A laadstroom |
| Polariteitsbrug AO3407A + AO3404A (Q9-Q12) | 30 V, gate ±20 V | gate ca. 9,5 V bij 13,8 V, 16,8 V bij 24,4 V | ok |
| ACM7060-701 (L5) | 4 A; ca. 7 ohm op 1 MHz, 70 op 10 MHz, 700 op 100 MHz | ca. 1,3 A | ok; onder 10 MHz weinig effect |
| Spoel 10 uH (L4) | 2,45 A | ca. 1,3 A | ok |
| PESD5V0S1BA (D16-D19) | 5 V | 3,3 tot 5 V signalen | ok |
| Groene led NCD0805G1 (D15) | 20 mA, Vf 2,8 V typ. | ca. 6,5 mA uit 5 V | ok |
| SS34 / SS14 | 40 V | 13,8 V | ok |
| AO3407A / AO3400A | 30 V; AO3407A gate ±20 V | 13,8 V | ok |
| TLV431ASN1 (onsemi) | 16 V, min. 80 µA | min. 140 µA | ok; de TI-versie (6 V) mag NIET |
| TPS22918 | 5,5 V, 2 A | 5 V | ok |
| AP2112K-3.3 | 6 V in, 600 mA | 5 V, piek ca. 205 mA | ok |
| ESP32-S3-WROOM-1-N16R8 | 3,0 tot 3,6 V | 3,3 V; GPIO35-37 en opstartpinnen vrijgelaten | ok |
| SHT40, SPA06-003, LTR-303 | tot 3,6 V | 3,3 V; adressen 0x44, 0x77, 0x29 (SCD40 0x62) | ok |
| MAX98357A | 2,5 tot 5,5 V | 5 V | ok |
| WS2812B-V6 | max. 5,3 V | 5 V, data via 74AHCT1G125 | ok |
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
- Lensgat Ø 23,5 mm voor de HC-SR501, module 32 x 24 mm erachter.
- Twee openingen voor de sirene, elk 15,4 x 24,6 mm (357 mm2 per kant).
- Geen schroefgaten meer. De houder kan met haakjes in de uiteinden van de openingen klikken.
- SHT40 (U8) en SPA06 (U9) staan op een eiland met freesgleuven van 1,5 mm rondom, zonder massavlak.
- U13 heeft een eigen 3D-model; het model uit KiCad bestond niet.
- 6 IR-leds op 0, 60, 120, 180, 240 en 300 graden. 26 testpads achteraan.

## Spoorbreedte

- Doel: 1,5 mm voor ingang en 12 V, 1,0 mm voor 5 V en 3,3 V, 0,5 mm voor leds, luidspreker en andere middelgrote stromen.
- Aandeel op volle breedte: ingang 85 %, 12 V 77 %, 5 V en 3,3 V 83 %, middelgrote stromen 97 %. De rest is smaller bij de aansluitingen en op krappe doorgangen, meestal 0,6 mm of meer.
- Smaller dan 0,6 mm: 5 V 0,3 mm, geschakelde 5 V 1,0 mm (samen over de hele print). 3,3 V: 23 mm, bewust dun naar het sensoreiland (warmte).

## Eindcontrole

- ERC: 0 fouten, 1 onschuldige waarschuwing (thermisch vlak van U13).
- DRC: 0 open verbindingen, 0 kortsluitingen, 0 afstandsfouten, 0 losse sporen of via's. De netten komen overeen met het schema; de 199 pariteitsmeldingen gaan enkel over tekstvelden (Description, Datasheet).
- Laag 2 is een massavlak zonder sporen.
- Schakelsporen van de drie omvormers: 2,8 tot 4,5 mm, enkel op de bovenlaag.
- Resterende meldingen: 4 massa-aansluitingen met minder koperbruggen (J9, C68, J10 op twee lagen; allemaal verbonden), opdruk van U9 op een soldeervlak en USB-opdruk aan de rand.
- Nog niet nagekeken: draairichting van de onderdelen in de plaatsingsviewer van JLCPCB.

## USB

- USB-C linksboven, vlak bij de ESP32. D+ 38,4 mm en D- 38,2 mm, elk 2 via's, naast elkaar boven het massavlak (v4.4: 89 en 85 mm, 11 en 9 via's). Lengtes inclusief de dubbele contacten en de ESD-beveiliging. USB full speed (12 Mbit/s). Niet als 90 ohm-paar berekend; testen op het prototype.
- Terugvaloptie: testpads TXD en RXD met de knoppen BOOT en RESET.

## Storing (zendamateur) en ESD

- Ingang: gemeenschappelijke smoorspoel L5, 10 uH + condensatoren (in beide richtingen: ook de schakelstoring van de regelaars, ca. 1,1 MHz, blijft zo van de kabel weg).
- 100 nF en 1 nF bij de kabelklemmen en voedingen; ESD-diodes op rookmelder, PIR en luidspreker; USBLC6 op USB; I2C-pull-ups 2,2k.
- Niet opgelost op de print: 160 tot 40 m als common-mode-stroom op de UTP-kabel (ferrietkern FC1 op de kabel, 2 tot 3 windingen; helpt op 160 en 80 m maar beperkt), en instraling in de HC-SR501 zelf.

## Nog open

- Storingstest: node laten werken terwijl er op elke band gezonden wordt, en luisteren of de node zelf stoort.

- UPS-module: afmetingen, laadstroom, en of 5V- en UPS- doorverbonden zijn.
- De antenne zit 1,6 mm van het beton: wifibereik testen met het prototype.
- HC-SR501 en sirene: maten van de echte exemplaren nameten voor de bestelling.
- 3D-geprinte houder voor print, PIR-module, sirene en UPS-module.

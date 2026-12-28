# Controle datasheets en footprints, ceiling-node v4.3 (27/12/2026)

Alles is op papier gecontroleerd (datasheet, footprint, ERC, DRC). Er is nog niets gebouwd of gemeten.

## Fouten gevonden en aangepast

| Onderdeel | Probleem | Aanpassing |
|---|---|---|
| Microfoon ICS-43434 (U12) | Geluidsopening zit onderaan de behuizing | Op de achterkant, met geluidsgat door de print; 100k naar GND op de datalijn (R17) |
| CO2-sensor SCD40 (U11) | Voeding mag max. 30 mV schommelen, piek ca. 205 mA | Eigen 3,3 V-regelaar AP2112K-3.3 (U16), ook voor de microfoon |
| Versterker MAX98357A (U13) | Aan/uit-pin mag niet boven zijn eigen voeding komen, en die gaat uit in spaarstand | 10k in serie (R18) |
| IR-zender TSAL6400 | Bundel van maar ±25°, recht naar de vloer | 6x VSMY5940X01, ±60°, verspreid over de rand; ca. 105 mA per reeks |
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
| VSMY5940X01 | 100 mA continu, 200 mA piek | ca. 105 mA, enkel gepulst | ok; nooit continu aansturen |
| MLT-8530 | 2,5 tot 4,5 V | ca. 4,4 V blokgolf via 2,2 ohm | ok; zonder weerstand 5 V, buiten de grens |
| IRM-H638T | 2,7 tot 5,5 V | 3,3 V via RC-filter | ok |
| USB-C TYPE-C-31-M-12, USBLC6 | 5 V | 5 V | ok |
| Elko's | 35 V | 13,8 V | ok |

Footprints: van elk type zijn padnummers, afmetingen en polariteit naast de datasheet gelegd.

## Mechanisch

- Print Ø 100 mm, 1,6 mm dik; achterkant enkel onderdelen binnen Ø 66 mm (gat Ø 70 mm).
- Hoogste onderdelen achteraan 8,8 mm (klemmen). Vooraan 6,5 mm (SCD40); de elko's van 7,7 mm staan enkel nog achteraan (C24 en C47 zijn nu tantaal, ca. 2,8 mm).
- USB-C onderaan de voorkant, BOOT links en RESET rechts; stekker gaat zijdelings in, evenwijdig met het plafond. Stekkerbehuizing max. ca. 6,4 mm dik.
- Lensgat Ø 23,5 mm voor de HC-SR501, module 32 x 24 mm erachter.
- 4 schroefgaten M3 (Ø 3,2 mm) voor de 3D-geprinte houder, op x = +/-26,7 en y = +/-12,5 mm van het midden (rechthoek 53,4 x 25 mm, straal 29,5 mm). Rond elk gat is Ø 7 mm vrij voor schroefkop en afstandsbus.
- 6 IR-leds op 0, 60, 120, 180, 240 en 300 graden, straal 45,4 mm.
- 26 testpads op de achterkant, met naam ernaast.

## Eindcontrole

- ERC: 0 fouten, 1 onschuldige waarschuwing (thermisch vlak van U13).
- Plaatsing: geen overlappende onderdelen, geen kortsluitingen, geen randfouten. Resterend: 12 gaatjes van 0,2 mm in de standaardfootprint van de ESP32 (bij het routeren nakijken) en overlappende opdruk (cosmetisch).
- Gerouteerd op 4 lagen: 0 open verbindingen, 0 kortsluitingen, 0 afstandsfouten tussen sporen. De netten komen overeen met het schema.
- Laag 2 is een ononderbroken massavlak (6230 mm2, zonder sporen). Ruim 360 extra massavia's.
- Schakelsporen van de drie omvormers: 2,8 tot 4,5 mm, enkel op de bovenlaag.
- Resterende meldingen in KiCad, niet storend: 10 losse sporeindjes, 1 massaklem (J3) met een los koperstukje op de achterlaag, 4x 0,2994 in plaats van 0,3000 mm van koper tot rand (afronding bij het opvullen), USB-opdruk aan de rand, opdruk van U9 over een soldeervlak.
- Nog niet nagekeken: draairichting van de onderdelen in de plaatsingsviewer van JLCPCB.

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

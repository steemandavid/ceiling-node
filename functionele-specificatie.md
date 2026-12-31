# Ceiling node: functionele specificatie

Status: 27/12/2026. Eén ontwerp voor alle kamers (ca 20 nodes). Uitgewerkt in het schema ceiling-node-v4; v3 is vervallen.

## Voorrang van toestanden
1. Rookalarm  2. Inbraakalarm  3. Stroomuitval  4. Spraakassistent en meldingen  5. Nachtlicht

## Gedrag

| Toestand | Sirene | RGB | Witte led | Zoemer / luidspreker | Zonder HA? |
|---|---|---|---|---|---|
| Rook, eigen melder | aan | rood knipperend | aan | - | ja |
| Rook, andere node | aan via HA | idem | idem | - | nee |
| Inbraak (HA Alarm) | aan, alle nodes | afwisselend rood/blauw | uit | - | nee |
| 12 V valt weg | - | uit na korte melding | bij beweging, als het donker is | luid genoeg om wakker te worden: zoemer + toon via luidspreker, elke minuut herhaald tot bevestiging in HA, max. 10 min | ja |
| 12 V terug | - | normaal | uit | kort piepje | ja |
| Accu bijna leeg | - | - | dimmen | piepje met tussenpozen | ja |
| Nacht + beweging | - | blauw gedimd | - | - | ja |
| Deurbel | - | - | - | RTTTL-deuntje via HA | nee |

- Sirene loeit minstens 15 minuten (instelbaar) en gaat door zolang de rookmelder alarm geeft.
- Sirene eerder stilzetten: enkel via HA (geen IR-bediening).
- Nachtlicht: per node uitschakelbaar (slaapkamers), instelling blijft bewaard na herstart.
- Noodlicht: lichtsterkte meten nadat de 12 V wegviel; bij hermeting de led kort doven, anders meet de sensor zijn eigen licht.
- Noodlicht brandt enkel bij beweging, en dooft 2 minuten na de laatste beweging (instelbaar).

## Spaarstand op accu (1x 18650)
- Aan: noodlicht, PIR, lichtsensor, rookmelder, sirene, zoemer.
- Uit: luidspreker (na de uitvalmelding), microfoon/wekwoord, RGB, IR, CO2, Bluetooth.
- Wifi blijft aan in energiezuinige modus: router en HA zitten op UPS.

## Overige functies
- Spraakassistent met wekwoord op de node: ESP32-S3 met PSRAM (N16R8).
- Luidspreker: nabije inbouwluidspreker, rechtstreeks op de versterker van de node (geen andere versterker aanwezig), gesproken meldingen, eventueel muziek.
- Beweging: enkel PIR.
- Temperatuur, vocht, luchtdruk, lichtsterkte.
- CO2: SCD40, enkel als hij nog op de print past (laagste prioriteit bij plaatsgebrek), ingebouwd op de node aan de kamerzijde.
- IR: Samsung TV (woonkamer, slaapkamers), surround (woonkamer), stereoketen (vermoedelijk Bose). Codes inleren met de IR-ontvanger.
- Bluetooth-proxy voor aanwezigheid: conflicteert met spraak volgens ESPHome. Enkel software, later te beslissen.
- Geen aparte statusled; RGB geeft de status.
- Zoemer: MLT-8530, passief, voor piepjes en RTTTL.
- Voeding 12 V DC, noodvoeding met 18650-shield (5 V-versie, enkel als lader en houder) en omvormer op de print (sinds v4.6), rookmelder met potentiaalvrij NO/NC-contact.

## Montage
- De node dekt een bestaand plafondgat af: diameter 70 mm, diepte ca 20 cm, in betonnen vloerplaat, bovenaan dicht (geen luchtstroom) (nu analoge bewegingsmelders).
- In het gat, van onder naar boven: print met PIR, sirene (rond, 52 mm, 48 mm hoog), 18650-shield rechtop (99,4 x 29 x 23,8 mm).
- Print heeft uitsparingen om het geluid van de sirene door te laten. Klimaatsensoren weg van die openingen.
- Achterkant van de print: geen onderdelen buiten de cirkel van 70 mm (praktisch 66 mm) (rand rust op het plafond).
- Bekabeling: CAT5e UTP. De aanwezige 230V-kabel (3G1,5) wordt niet gebruikt en moet veilig afgewerkt worden.
- UTP: alle 4 paren voor 12 V (4x +, 4x GND), langste kabel ca 40 m (ca 1,9 ohm heen en terug). Voeding: waarschijnlijk 13,8 V.
- Rookmelder en luidspreker: aparte, nog te boren kabels. Externe I2C over de UTP vervalt.
- Print blijft zichtbaar (geen kap).

## Te verwerken in het ontwerp
- ESP32-S3 N16R8, zoemer MLT-8530 op 5 V via 2,2 ohm, sterkere IR-zender, SCD40. (Uitschakelbare 5 V: vervallen in v4.9.)
- Omschakeling 12 V/accu nakijken bij spanningsval over de UTP (v3 heeft te weinig marge onder ca 11 V).

## Componentenkeuze (voorstel, zie componenten.md)

## Aanvulling v4.2 (27/12/2026)

- Groene statusled (GPIO38): brandt bij verbinding met Home Assistant, helderheid volgt het omgevingslicht, 's nachts heel zwak, uitschakelbaar. Voorbeeld: esphome/statusled.yaml.
- Polariteit van de 13,8 V-voeding maakt niet uit; herstelbare zekeringen.
- GPIO39-42 met 5 V, 3,3 V en GND op J10 voor latere uitbreiding.
- Print in het wit.

## Aanvulling v4.4 (28/12/2026)

- Microfoon is PDM: in ESPHome `pdm: true`, klok GPIO11, data GPIO12. GPIO10 schakelt sinds v4.7 de accu af.
- Temperatuurcorrectie van de SHT40 instellen in ESPHome na meting op het prototype.
- Geen schroefgaten: een nog te ontwerpen 3D-geprinte houder draagt sirene en UPS-module en klikt in de openingen van de print.
- JLCPCB bestukt enkel de voorkant; klemmen, C1 en C4 worden zelf gesoldeerd. Sinds v4.5 ook de SCD40 (6 nodes).
- Idee voor de houder: een geluidsgeleider (waveguide) die het geluid van de sirene naar de twee openingen in de print leidt.

## Aanvulling v4.6 (29/12/2026)

- Accu: Keeppower 18650, 2600 mAh, met ingebouwde beveiliging, in een "18650 Battery Shield V3" (5 V-versie, 20 stuks in huis).
- De print maakt zelf 11,65 V uit de accu (U17, MT3608). De 5 V- en 3 V-uitgang van het shield blijven ongebruikt: schakelaar op OFF.
- Aansluiting: J3 (5V+ en 5V-) naar de micro-USB-ingang van het shield; J9 (BAT+ en BAT-) naar de accu. J9 heeft BAT- in het midden en BAT+ aan beide kanten.
- Load-sharing-mod van het shield is niet nodig: met netspanning voedt de accu niets, op het eigen verbruik van de omvormer na.

## Aanvulling v4.7 (30/12/2026)

- Lege accu: melding in Home Assistant onder 3,3 V ("Accu bijna leeg"); onder 3,0 V (drie metingen, 10 s uit elkaar) schakelt de node zichzelf uit en laat hij de accu los tot de netspanning terug is. Bij brandalarm gebeurt dat niet.
- Eén aansluitblok voor het shield, gemerkt 18650-SHIELD: 5V+ en GND (J3, naar de laadingang), GND en BAT+ (J9, naar de accu). Vervangt de aansluiting van v4.6.
- PIR: pinheader J8 recht tegenover de header van de module, met dezelfde volgorde (5V, OUT, GND): drie rechte draden.
- Luidsprekerklem met + en -, zodat meerdere luidsprekers in fase aangesloten worden.
- Eerst één prototype bestellen, de rest later.

## Aanvulling v4.8 (30/12/2026)

- Afschakeling van een lege accu vergrendelt nu met een aparte spanningsbewaker (U18), los van de ESP32.
- Zekering in de accuplus (F4, 3 A traag, niet herstelbaar) en beveiliging tegen omgekeerd aansluiten van de accu (Q15).
- Meldt een node een accuspanning van bijna 0 V terwijl de accu erin zit, dan is F4 gesprongen of de accu omgekeerd aangesloten.

## Aanvulling v4.9 (30/12/2026)

- Shield aansluiten met drie draden: 5V+ en GND (J3), BAT+ (J9 pin 2). J9 pin 1 blijft leeg. De GND-draad gaat naar de min van de accu op het shield.
- Ompoolbeveiliging zit in de plus van de accu.
- De node laadt de accu enkel bij een normale accuspanning (2,5 tot 4,35 V), met netspanning en tussen 1 en 45 graden. Een volledig lege accu laadt pas na de knop "Lege accu toch laden".
- Omschakeling tussen net en accu met twee diodes.
- Versterker en RGB-leds hangen vast aan de 5 V; de ESP32 zet ze in spaarstand uit met hun stuursignaal.
- Tip: schakel de centrale 13,8 V af en toe even uit om accu en omvormer te testen.

## Houder (31/12/2026)

- 3D-geprinte houder in twee delen, zie `houder/README.md`: beker met veerarmen, geluidskanalen en haakjes, en een drager voor het 18650-shield.
- Niet boren in het plafond: de beker klemt in het gat. De print klikt vast in de twee geluidsgaten en ligt tegen het plafond.
- De montagelip van de sirene moet eraf. De witte rand is ca. 52,3 mm, de behuizing ca. 54,5 mm, met lip ca. 68,6 mm.
- Het shield is met USB-A-stekker ca. 105 mm lang; de print van het shield ca. 98 mm.
- Nodige diepte in het gat: minstens 187 mm.
- Eén soort schroef: 8x M3x12 per node, zonder inserts of moeren.
- De geluidskanalen eindigen gelijk met de voorkant van de print; enkel de haakjes steken 1,6 mm uit.

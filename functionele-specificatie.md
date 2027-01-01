# Ceiling node: functionele specificatie

Status: 01/01/2027 (v4.11). Eén ontwerp voor alle kamers (ca 20 nodes). Uitgewerkt in het schema ceiling-node-v4; v3 is vervallen.

## Voorrang van toestanden
1. Rookalarm  2. Inbraakalarm  3. Stroomuitval  4. Spraakassistent en meldingen  5. Nachtlicht

## Gedrag

| Toestand | Sirene | RGB | Witte led | Zoemer / luidspreker | Zonder HA? |
|---|---|---|---|---|---|
| Rook, eigen melder | aan | rood knipperend | aan | - | ja |
| Rook, andere node | aan via HA | idem | idem | - | nee |
| Inbraak (HA Alarm) | aan, alle nodes | afwisselend rood/blauw | uit | - | nee |
| Netspanning valt weg (gemeld door HA) | - | uit na korte melding | bij beweging, als het donker is | luid genoeg om wakker te worden: zoemer + toon via luidspreker, elke minuut herhaald tot bevestiging in HA, max. 10 min | nee |
| Netspanning terug | - | normaal | uit | kort piepje | nee |
| Nacht + beweging | - | blauw gedimd | - | - | ja |
| Deurbel | - | - | - | RTTTL-deuntje via HA | nee |

- Sirene loeit minstens 15 minuten (instelbaar) en gaat door zolang de rookmelder alarm geeft.
- Sirene eerder stilzetten: enkel via HA (geen IR-bediening).
- Nachtlicht: per node uitschakelbaar (slaapkamers), instelling blijft bewaard na herstart.
- Noodlicht: lichtsterkte meten nadat de netspanning wegviel; bij hermeting de led kort doven, anders meet de sensor zijn eigen licht.
- Noodlicht brandt enkel bij beweging, en dooft 2 minuten na de laatste beweging (instelbaar).

## Stroomuitval

- De 13,8 V-voeding van alle nodes staat in het netwerkrack, achter de UPS (beslist op 01/01/2027). De nodes hebben geen eigen accu meer.
- Een node merkt niet zelf dat de netspanning wegvalt: Home Assistant meldt dat. Het noodlicht en de uitvalmelding hangen dus van HA af (aanvaard door David).
- Tijdens een uitval uit: luidspreker (na de uitvalmelding), microfoon/wekwoord en RGB. Dat spaart de UPS.
- Rookmelders hebben een eigen batterij en sirene: zij blijven werken als de voeding, de UPS of een kabel uitvalt.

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
- Voeding 13,8 V DC, centraal; rookmelder met potentiaalvrij NO/NC-contact.

## Montage
- De node dekt een bestaand plafondgat af: diameter 70 mm, diepte ca 20 cm, in betonnen vloerplaat, bovenaan dicht (geen luchtstroom) (nu analoge bewegingsmelders).
- In het gat, van onder naar boven: print met PIR en sirene (rond, 52 mm, 48 mm hoog).
- Print heeft uitsparingen om het geluid van de sirene door te laten. Klimaatsensoren weg van die openingen.
- Achterkant van de print: geen onderdelen buiten de cirkel van 70 mm (praktisch 66 mm) (rand rust op het plafond).
- Bekabeling: CAT5e UTP. De aanwezige 230V-kabel (3G1,5) wordt niet gebruikt en moet veilig afgewerkt worden.
- UTP: alle 4 paren voor 12 V (4x +, 4x GND), langste kabel ca 40 m (ca 1,9 ohm heen en terug). Voeding: 13,8 V.
- Rookmelder en luidspreker: aparte, nog te boren kabels. Externe I2C over de UTP vervalt.
- Print blijft zichtbaar (geen kap).

## Te verwerken in het ontwerp
- ESP32-S3 N16R8, zoemer MLT-8530 op 5 V via 2,2 ohm, sterkere IR-zender, SCD40. (Uitschakelbare 5 V: vervallen in v4.9.)

## Componentenkeuze (voorstel, zie componenten.md)

## Aanvulling v4.2 (27/12/2026)

- Groene statusled (GPIO38): brandt bij verbinding met Home Assistant, helderheid volgt het omgevingslicht, 's nachts heel zwak, uitschakelbaar. Voorbeeld: esphome/statusled.yaml.
- Polariteit van de 13,8 V-voeding maakt niet uit; herstelbare zekeringen.
- J10 (2x5, leeg) voor latere uitbreiding: GPIO2, 10, 16 en 39-42 met 5 V, 3,3 V en GND. GPIO2 en GPIO10 kunnen ook analoog meten; GPIO16 niet zolang wifi werkt.
- Print in het wit.

## Aanvulling v4.4 (28/12/2026)

- Microfoon is PDM: in ESPHome `pdm: true`, klok GPIO11, data GPIO12.
- Temperatuurcorrectie van de SHT40 instellen in ESPHome na meting op het prototype.
- Geen schroefgaten: een nog te ontwerpen 3D-geprinte houder draagt de sirene en klikt in de openingen van de print.
- JLCPCB bestukt enkel de voorkant; klemmen, C1 en C4 worden zelf gesoldeerd. Sinds v4.5 ook de SCD40 (6 nodes).
- Idee voor de houder: een geluidsgeleider (waveguide) die het geluid van de sirene naar de twee openingen in de print leidt.

## Aanvulling v4.7 (30/12/2026)

- PIR: pinheader J8 recht tegenover de header van de module, met dezelfde volgorde (5V, OUT, GND): drie rechte draden.
- Luidsprekerklem met + en -, zodat meerdere luidsprekers in fase aangesloten worden.
- Eerst één prototype bestellen, de rest later.

## Aanvulling v4.9 (30/12/2026)

- Versterker en RGB-leds hangen vast aan de 5 V; de ESP32 zet ze uit met hun stuursignaal.

## Aanvulling v4.10 (01/01/2027): centrale noodvoeding

- Het 18650-shield, de lader, de omvormer en de accubeveiliging uit v4.6 tot v4.9 zijn geschrapt.
- **Voeding in het rack:** 13,8 V, minstens 10 A, liefst 15 A, achter de UPS. Nooit boven 15 V.
- **Zekering per kabel in het rack**, dicht bij de voeding. De zekeringen op de print beschermen de kabel zelf niet.
- **Home Assistant:** een entiteit die aan is als er netspanning is (standaardnaam `binary_sensor.netspanning`). De UPS moet daarvoor nog aan Home Assistant gekoppeld worden.
- **Aanbevolen:** laat Home Assistant waarschuwen als nodes wegvallen, want zonder voeding zwijgen ze.
- De node meldt "Voedingsspanning te laag" onder 11 V.
- UPS: APC SRT3000RMXLI (2700 W, online, 8x 12 V 5 Ah). Geschatte werktijd met enkel de nodes: 2 tot 4 uur; elke andere last in het rack verkort dat. Niet gemeten, en het eigen verbruik van de UPS op batterij is niet bekend.

## Houder (31/12/2026)

- 3D-geprinte houder in twee delen, zie `houder/README.md`: beker met veerarmen, geluidskanalen en haakjes, en een plat deksel (sinds v4.10).
- Niet boren in het plafond: de beker klemt in het gat. De print klikt vast in de twee geluidsgaten en ligt tegen het plafond.
- De montagelip van de sirene moet eraf. De witte rand is ca. 52,3 mm, de behuizing ca. 54,5 mm, met lip ca. 68,6 mm.
- Nodige diepte in het gat: minstens 85 mm, plus plaats voor de kabels.
- Eén soort schroef: 4x M3x12 per node, zonder inserts of moeren.
- De geluidskanalen eindigen gelijk met de voorkant van de print; enkel de haakjes steken 1,6 mm uit.

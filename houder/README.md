# Houder voor print, sirene en 18650-shield

Twee delen, te printen in PETG. Niet boren: de beker klemt met vier veerarmen in het plafondgat. Model: `houder.scad` (OpenSCAD, maten bovenaan). **Nog niet geprint of gepast.** Print eerst één set.

![Overzicht](overzicht.png)

| Deel | Functie | Op het printbed |
|---|---|---|
| `stl/1-beker.stl` | Klemt in het gat, houdt de sirene, leidt het geluid door de twee openingen in de print, houdt de print vast met vier haakjes en duwt de PIR-module op haar plaats | haakjes onder, zoals in de STL; brim, en steunmateriaal onder de kanalen (1,6 mm boven het bed) en de trechter |
| `stl/2-drager.stl` | Houdt het shield; kabelinvoer met trekontlasting | ronde voet onder |

Laagdikte 0,2 mm, lijnbreedte 0,4 mm, 4 wanden. Samen ca. 53 cm3. Haal al het steunmateriaal weg uit de sleufjes naast de haakjes, anders veren ze niet.

## Eerst doen: montagelip van de sirene afzagen

Met de lip heeft de sirene een cirkel van ca. 68,6 mm nodig in een gat van 70 mm. Zonder lip is het ca. 54,6 mm. Zaag de lip gelijk met de ronde behuizing af. Pas op voor de rode en zwarte draad naast de lip.

## Nodig per node

- **8 bouten M3x12** met cilinder- of bolkop: 4 voor de drager op de beker, 4 voor het shield op de drager. Geen moeren of inserts: ze snijden hun eigen draad in gaten van 2,6 mm. Draai ze de eerste keer langzaam en recht in, en niet te vast.
- 1 kabelbinder van hoogstens 4 mm breed; naar keuze een klittenbandje rond de accu

## Monteren

1. Leg de sirene met de witte rand onderaan in de beker, met de draden naar een open kant (tussen de veerarmen). Schroef de drager erop tot de sirene klem zit. De spleet tussen palen en drager hoort zo en vangt maatverschillen op.
2. Schroef het shield op de drager: minpool onderaan, USB-A bovenaan, schakelaar op OFF. De bovenste gaten zijn korte sleuven, voor kleine maatverschillen.
3. Leid de voedingskabel door een van de twee brede openingen in de schijf en zet hem vast met een kabelbinder door de twee sleufjes. **Sla dit niet over:** de kabel is ook de beveiliging als de klemming ooit loskomt. Alle andere draden gaan door dezelfde openingen.
4. Sluit alle draden aan op de achterkant van de print.
5. Zet de PIR-module in het lensgat en klik de print op de vier haakjes.
6. Duw het geheel recht omhoog in het gat tot de print tegen het plafond ligt. Duw op de print naast de twee geluidsgaten, niet op onderdelen.

## Print losmaken of accu vervangen

1. Duw in elk geluidsgat de twee haakjes naar elkaar toe en laat de print zakken. De connectoren liggen nu vrij.
2. Voor de accu: neem de beker vast in de twee kanalen en trek hem recht naar beneden uit het gat. De accu zit aan de open kant van het shield en kan er zonder gereedschap uit.

Trek niet aan de print om de beker uit het gat te halen.

## Klemkracht (berekend, niet gemeten)

Gerekend met PETG van 1900 MPa en een lage wrijving van 0,3 op beton. Geschat gewicht van het geheel: ca. 300 g, dus 3 N.

| Gat | Houdkracht, nieuw | Na jaren, als de helft van de veerkracht weg is |
|---|---|---|
| 68 mm | 23 N | 11 N |
| 70 mm | 14 N | 7 N |
| 71 mm | 10 N | 5 N |
| 72 mm | 5 N | 2,6 N: te weinig |

- Is een gat groter dan 71 mm, maak dan `veer_r` groter (nu 36,6). Klemt het te hard, maak `veer_r` of `veer_d` kleiner.
- Een strookje dun rubber of schuimtape op de uiteinden van de armen geeft meer grip op glad of stoffig beton.

## Maten

- Diepte in het gat: ca. 190 mm. Het gat moet dus minstens 192 mm diep zijn.
- Grootste diameter zonder veerarmen: 66,5 mm.
- De geluidskanalen eindigen gelijk met de voorkant van de print. Enkel de vier haakjes steken uit: 1,6 mm.
- Kabelopeningen in de schijf: twee bogen van 84 graden, elk ca. 45 mm lang en 5,7 mm diep; met de speling tot de wand van het gat ca. 7,4 mm.
- Sirene en shield zijn gemeten op foto's met schaalkaart, op ca. 0,5 mm nauwkeurig.
- In OpenSCAD nagekeken op botsingen met vereenvoudigde modellen van print, klemmen, PIR, sirene, shield en gat: geen, behalve de bedoelde klemming van de veerarmen. Draden en kabels zitten niet in die controle. De haakjes blijven minstens 0,5 mm van de soldeervlakken op de print.

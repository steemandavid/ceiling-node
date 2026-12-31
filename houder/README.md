# Houder voor print, sirene en 18650-shield

Twee delen, te printen in PETG. Niet boren: de beker klemt met vier veerarmen in het plafondgat. Model: `houder.scad` (OpenSCAD, maten bovenaan). **Eerste draft in PLA geprint op 31/12/2026**; de aanpassingen daarna zijn nog niet geprint, en er is nog niet gepast met een echte print. Print eerst één set.

![Overzicht](overzicht.png)

| Deel | Functie | Op het printbed |
|---|---|---|
| `stl/1-beker.stl` | Klemt in het gat, houdt de sirene, leidt het geluid door de twee openingen in de print, houdt de print vast met vier haakjes en duwt de PIR-module op haar plaats | haakjes onder, zoals in de STL; brim, en steunmateriaal onder de kanalen (1,6 mm boven het bed) en de trechter |
| `stl/0-pasringen.stl` | Acht losse ringen om de passing van de sirene te kiezen (zie onder) | plat, zonder steun |
| `stl/2-drager.stl` | Houdt het shield; kabelinvoer met trekontlasting | ronde voet onder |

Laagdikte 0,2 mm, lijnbreedte 0,4 mm, 4 wanden. Samen ca. 53 cm3. Haal al het steunmateriaal weg uit de sleufjes naast de haakjes, anders veren ze niet.

## Eerst doen: montagelip van de sirene afzagen

Met de lip heeft de sirene een cirkel van ca. 68,6 mm nodig in een gat van 70 mm. Zonder lip is het ca. 54,5 mm. Zaag de lip gelijk met de ronde behuizing af. Pas op voor de rode en zwarte draad naast de lip.

## Sirene passen met de ringen

- **R52.1, R52.2, R52.3**: schuif ze over de witte rand.
- **B53.4, B53.6, B53.8, B54.0, B54.2**: schuif ze over het breedste stuk van de zwarte behuizing (na het afzagen van de lip).
- Dit is de tweede set. De eerste had R52.4 tot R53.0 en B54.8 tot B55.4.
- Resultaat: R52.3 spant en R52.4 past losjes, dus `rand_boring` = 52,4. B54.2 is veel te strak en B54.8 te groot, dus `romp_boring` = 54,6.
- Enkel nodig als je een ander filament of een andere sirene gebruikt: kies dan opnieuw en pas deze twee maten aan.
- Print de ringen met hetzelfde filament en profiel als de beker: PETG kan anders uitvallen dan PLA.

## Nodig per node

- **8 bouten M3x12** met cilinder- of bolkop: 4 voor de drager op de beker, 4 voor het shield op de drager. Geen moeren of inserts: ze snijden hun eigen draad in gaten van 2,6 mm. Draai ze de eerste keer langzaam en recht in, en niet te vast.
- 1 kabelbinder van hoogstens 4 mm breed; naar keuze een klittenbandje rond de accu

## Monteren

1. Leg de sirene met de witte rand onderaan in de beker, met de draden naar een open kant (tussen de veerarmen). Laat het schuimpad op de achterkant zitten. Schroef de drager erop tot hij op de vier palen rust: hij drukt het schuim dan ca. 1 mm in en dat klemt de sirene vast.
2. Schroef het shield op de drager: minpool onderaan, USB-A bovenaan, schakelaar op OFF. De bovenste gaten zijn korte sleuven, voor kleine maatverschillen. De groeven in de schijf geven plaats aan de onderste schroefkoppen en de schroevendraaier.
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

- Diepte in het gat: ca. 185 mm. Het gat moet dus minstens 187 mm diep zijn.
- Grootste diameter zonder veerarmen: 66,5 mm.
- De geluidskanalen eindigen gelijk met de voorkant van de print. Enkel de vier haakjes steken uit: 1,6 mm.
- Kabelopeningen in de schijf: twee bogen van 84 graden, elk ca. 45 mm lang en 5,7 mm diep; met de speling tot de wand van het gat ca. 7,4 mm.
- Sirene en shield zijn gemeten op foto's met schaalkaart, op ca. 0,5 mm nauwkeurig.
- In OpenSCAD nagekeken op botsingen met vereenvoudigde modellen van print, klemmen, PIR, sirene, shield en gat: geen, behalve de bedoelde klemming van de veerarmen. Draden en kabels zitten niet in die controle. De haakjes blijven minstens 0,5 mm van de soldeervlakken op de print.

## Aandachtspunten na de eerste draft (nakijken als de printplaten er zijn)

- **Tabs achter de PIR-module:** de onderkant zakte door bij het printen. Ze steken daardoor uit en duwen de module te ver naar de print (op de foto ca. 1 mm). Kijk in de slicer na of er steun onder staat; "Remove small overhangs" stond aan en kan die weglaten. Pas daarna `pir_print` (nu 5,0) aan indien nodig.
- **Vlakke plaat achter de PIR:** 2 mm dichter bij de print (`pir_top` van 16,5 naar 14,5). Op de foto was er ca. 3 mm vrij, maar ca. 1 mm daarvan verdwijnt als de tabs juist printen. Verder verlagen pas na het passen.
- **Speling van de kanalen in de print:** nu 0,2 mm per kant (`mond_speling`). De eerste draft had 0,3 mm, en 0,6 mm aan de kant van de PIR. Nagemeten op foto's met een nauwkeurig uitgeknipte papieren print: het kanaal valt nog ca. 0,1 mm per kant kleiner uit dan getekend. Past de echte print niet over de kanalen, vijl ze dan licht bij of zet `mond_speling` terug op 0,3.
- **Klemming van de sirene:** gerekend met 48,5 mm sirene (gemeten) plus 2 mm schuim, waarvan 1 mm wordt ingedrukt. Zit de sirene los of raakt de drager de palen niet, pas dan `sirene_h` of `schuim_druk` aan.
- **Steunrand van de sirene:** 1,2 mm breed (was 2,4) en weggelaten aan de twee kanten van de geluidskanalen.
- **Drager na de tweede draft:** het shield zit 2 mm dichter bij de schijf (`shield_af`: 1 mm onder de rand van het shield). De bovenste sleuven zijn 1 mm langer, naar boven toe (`sleuf`), want het shield paste maar net.

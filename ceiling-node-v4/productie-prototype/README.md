# Prototype bestellen: 2 printen met CO2-sensor (v4.11, 01/01/2027)

Dezelfde print als in `../productie/`, maar hier bestukt JLCPCB ook de CO2-sensor (U11, SCD40). De map `../productie/` is voor de latere serie, waar U11 niet bestukt wordt.

| Bestand | Waarvoor |
|---|---|
| `gerbers-prototype.zip` | Gerbers en boorbestanden |
| `bom-prototype.csv` | Onderdelenlijst (BOM) |
| `plaatsing-prototype.csv` | Plaatsing (CPL) |

## Instellingen bij JLCPCB

1. Laad `gerbers-prototype.zip` op. Kies 4 lagen, 100 x 100 mm, 1,6 mm dik, soldeermasker wit, opdruk zwart, **5 stuks** (minimum).
2. Zet PCB Assembly aan: **Standard**, enkel de **bovenkant**, **2 stuks** bestukken. De SCD40-D-R1 en SCD41 staan bij JLCPCB als "Standard Only"; voor deze versie (D-R2) is dat niet bevestigd.
3. Edge rails en fiducials: laat JLCPCB ze toevoegen. Vraag om de randen na het bestukken te verwijderen, anders komen de printen met randen aan.
4. Laad de BOM en de CPL op. Alle 54 soorten moeten gevonden worden, ook U11 (C3659421).
5. **Kijk in de viewer de draairichting na.** Dat is nog niet gebeurd. Het belangrijkst: U3, U4, U6 tot U16, alle diodes en leds, Q3 tot Q12, C24, C47, L5 en J4. Pin 1 en de polariteit staan op `../preview/4-onderdelen.png` en in KiCad.
6. Kies **geen** board cleaning en geen conformal coating: de SCD40 mag na het solderen niet gewassen worden. Standaard wast JLCPCB niet.

## Zelf te solderen (achterkant)

J1, J2, J5, J6, J7 (schroefklemmen), J8 (PIR-pinheader), C1 en C4. Bestellijst voor 2 printen: `../productie/bom-farnell-prototype.csv`.
J10 (uitbreiding, 2x5, 2,54 mm) blijft leeg, tenzij je hem nodig hebt.

Was de print ook zelf niet, en soldeer de SCD40 geen tweede keer in een oven of op een kookplaat. Na het solderen kan de CO2-meting tot vijf dagen wat afwijken (datasheet).

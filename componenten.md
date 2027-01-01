# Ceiling node: componentenkeuze (goedgekeurd door David op 27/12/2026)

Voorraad en stuksprijs (USD, kleinste afname) uit de JLCPCB-catalogus op 27/12/2026. Vóór het bestellen opnieuw nakijken.

| Functie | Keuze | JLCPCB | Voorraad | Prijs | Opmerking |
|---|---|---|---|---|---|
| Processor | ESP32-S3-WROOM-1-N16R8 | C2913202 | 26880 | 5,44 | GPIO35-37 niet bruikbaar; antenne aan printrand, kamerzijde |
| Temperatuur, vocht | SHT40-AD1B-R2 | C2909890 | 5904 | 1,65 | |
| Luchtdruk | SPA06-003 | C30589048 | 59667 | 0,74 | |
| Licht | LTR-303ALS-01 | C364577 | 7862 | 0,53 | |
| CO2 (enkel werkkamer, 4 slaapkamers, woonkamer = 6 stuks) | SCD40-D-R2 | C3659421 | 1895 | 15,87 | ook C3037696 (R1): 758 stuks, 15,63 |
| CO2, niet gekozen alternatief | STCC4-D-R3 | C49191471 | 1839 | 11,30 | minder nauwkeurig, gevoelig voor lokale warmte |
| Microfoon | ICS-43434 | C5656610 | 2999 | 4,24 | vervallen in v4.4, zie onderaan |
| Versterker | MAX98357AETE+T | C910544 | 25117 | 1,25 | 1,4 W aan 8 ohm |
| Zoemer | MLT-8530 | C94599 | 32887 | 0,20 | passief, via 2,2 ohm op 5 V; vervangt CEM-1203 (nog 45 stuks) |
| RGB | 4x WS2812B-B-V6 | C52941391 | 75746 | 0,09 | |
| Niveau-omzetter | SN74AHCT1G125DBVR | C7484 | 11198 | 0,13 | |
| Noodlicht | 3x XL-2835UWC-05 in serie | C2843881 | 232590 | 0,02 | koudwit |
| IR-ontvanger | IRM-H638T/TR2 | C91447 | 103666 | 0,25 | kijkrichting controleren bij de printlay-out |
| IR-zender (breed, ±60°) | 6x VSMY5940X01 | C6326600 | 3001 | 1,06 | vervallen in v4.5, zie onderaan |
| 3,3 V voor SCD40 en microfoon | AP2112K-3.3TRG1 | C51118 | 50031 | 0,17 | |
| Regelaar 5 V (sinds v4.10 nog 1x) | AP63205WU-7 | C2071056 | 24107 | 0,46 | 2 A, 3,8-32 V in |
| Regelaar 3,3 V (sinds v4.7) | AP63200WU-7 | C2071868 | 13202 | 0,98 | 2 A, 3,8-32 V in, regelbaar |
| MOSFET N | AO3400A | C20917 | 1176333 | 0,08 | basic part |
| MOSFET P (accu-omschakeling) | 2x AO3407A | C15155 | 82970 | 0,10 | vervallen in v4.9; het type blijft in gebruik voor Q9 en Q11 |
| Spanningsbewaker | TLV431ASN1T1G (onsemi, 16 V) | C127592 | 10797 | 0,18 | vervallen in v4.9 |
| 5 V uit in spaarstand | TPS22918DBVR | C131941 | 14540 | 0,34 | vervallen in v4.9 |
| Klemmen 3,5 mm | KF350-3.5-2P | C474892 | 20324 | 0,12 | |

Zelf te monteren: HC-SR501 (in huis), sirene (rond, 52 mm, 48 mm hoog).
Voeding: 13,8 V, centraal achter de UPS (v4.10); elco's op de ingang 25 V.
Aantal: ca 20 nodes.
Volledige lijst met alle kleine onderdelen: ceiling-node-v4/ceiling-node-v4-bom.csv.

## HC-SR501: maatregelen tegen valse meldingen
- Voeding 5 V (module aanvaardt 4,5-20 V, eigen 3,3V-regelaar), van de 5 V die ook in spaarstand aan blijft.
- Vooraf op elke module: keramische condensator tussen pin 12 en 13 van de BISS0001 (2OUT en 2IN-). Dit is een laagdoorlaatfilter,
  parallel met de bestaande terugkoppeling (volgens het voorbeeldschema in de datasheet 1 Mohm // 10 nF).
  Kantelfrequentie: origineel ca 16 Hz, +47 nF 2,8 Hz, +100 nF 1,4 Hz, +220 nF 0,7 Hz.
- Op de node: 100 ohm + 100 uF in de voeding van de PIR, 1 kohm + 100 nF aan de uitgang bij de ESP.
- Zo ver mogelijk van de antenne, korte draden.

## Toegevoegd in v4.2 (27/12/2026)

| Functie | Onderdeel | LCSC | Voorraad | Prijs $ |
|---|---|---|---|---|
| Herstelbare zekering (3x) | SMD1812P110TF/24 | C20999 | 5901 | 0,14 |
| Overspanning ingang | SMBJ15CA | C78809 | 21051 | 0,13 |
| Polariteitsbrug N-FET (2x, met 2x AO3407A) | AO3404A | C30010 | 16410 | 0,10 |
| Smoorspoel ingang | ACM7060-701-2PL-TL01 | C78246 | 48047 | 0,77 |
| Spoel ingangsfilter 10 uH | SWPA6045S100MT | C79272 | 23063 | 0,07 |
| ESD-diode (4x) | PESD5V0S1BA | C19224 | 194538 | 0,06 |
| Statusled groen | NCD0805G1 | C84260 | 367711 | 0,02 |

Print: wit soldeermasker, zwarte opdruk. J10 (uitbreiding, 2x5 sinds v4.11) blijft onbestukt.

## Toegevoegd in v4.3 (27/12/2026)

| Functie | Onderdeel | LCSC | Voorraad | Prijs $ |
|---|---|---|---|---|
| Klapferriet op de voedingskabel (los onderdeel, niet door JLCPCB te plaatsen) | TDK ZCAT3035-1330-BK, opening 13 mm | C383425 | 323 | 2,33 |
| Lage 100 uF voor C24 en C47 | TAJC107K010RNJ (tantaal 10 V) | C8649 | 137746 | 0,40 |

## Gewijzigd in v4.4 (28/12/2026)

| Functie | Onderdeel | LCSC | Voorraad | Prijs $ |
|---|---|---|---|---|
| Microfoon, geluidsopening bovenaan, PDM (vervangt ICS-43434) | MP34DT05TR-A | C2688664 | 503 | 2,03 |

- Extra buffers: C78-C81 10 uF bij de RGB-leds, C82 bij de IR-leds, C83 bij de sirene, C84 bij het noodlicht, C85 bij de zoemer, C86 bij de sensoren, C87 1 uF bij de microfoon.
- C1 en C4 (100 uF) staan achteraan, met verlengde soldeervlakken (5 x 2,2 mm) om met de hand te solderen.
- Q6 (BC847) blijft: hij meet en begrenst de stroom van het noodlicht. Alle schakelaars zijn al MOSFETs.
- Kleinste voorraden (30/12/2026): klapferriet 285, MP34DT05 502.
- Volledige lijst met prijzen: ceiling-node-v4/productie/bom-ceiling-node-v4.xlsx.

## Gewijzigd in v4.5 (28/12/2026)

| Functie | Onderdeel | LCSC | Voorraad | Prijs $ |
|---|---|---|---|---|
| 6 IR-leds, 940 nm, ±60°, typ. 30 mW/sr bij 100 mA (vervangt VSMY5940X01, $0,76) | XL-2835IR-T202 | C5221243 | 9933 | 0,09 |
| R36, R37 voor de IR-leds: 100 ohm in plaats van 82 (lagere doorlaatspanning) | 1206W4F1000T5E | C17901 | 1439917 | 0,005 |

- USB-connector van onderaan naar linksboven, bij de ESP32. Microfoon van linksboven naar rechtsonder de CO2-sensor.

- Eén bestelling van 20 gelijke printen bij JLCPCB, zonder SCD40 (U11, "do not populate" in schema en print). Die wordt op 6 nodes zelf gesoldeerd (hete lucht of kookplaat). Reden: laadkosten van $1,53 per soort onderdeel en opstartkosten gelden per bestelling.

## Gewijzigd in v4.7 (30/12/2026)

| Functie | Onderdeel | Nieuw type? |
|---|---|---|
| U4, regelaar 3,3 V | AP63200WU-7 (C2071868) in plaats van AP63203WU-7 | ja, vervangt AP63203 |
| L3 | 10 uH, SWPA6045S100MT (C79272) in plaats van 3,9 uH | nee (ook L4) |
| R53 68k, R54 22k | stellen 3,27 V in | nee |
| J8 | gewone pinheader 1x3, 2,54 mm | zelf te solderen, geen LCSC-nummer gekozen |

De AP63203 was op 29/12/2026 bij JLCPCB terug op 1 stuk, met levertijden van 12 tot 32 weken elders.

## Processormodule

ESP32-S3-WROOM-1-N16R8 blijft. De grootste uitvoering, WROOM-2-N32R16V (C42417293, $11,23, 373 stuks), zet GPIO47 en GPIO48 op 1,8 V. Daar hangen nu de versterker en de RGB-leds aan. De firmware gebruikt 19 % van de beschikbare programmaruimte.

## Gewijzigd in v4.9 (30/12/2026)

Vervallen: U1 (TLV431), Q1, Q2, R3 tot R7, C3, U5 (TPS22918), C21, C22.

## Gewijzigd in v4.10 (01/01/2027)

Alle onderdelen voor het 18650-shield zijn vervallen: U2, U17, U18, Q13 tot Q15, D24, D25, F4, FB3, L1, L6, J3, J9, R8 tot R10, R50 tot R52, R55 tot R58, C5 tot C10, C56, C68 tot C71 en C88 tot C94. Er zijn geen nieuwe onderdelen. MT3608, TLV803S, AO3401A en de 3 A-zekering zijn niet meer nodig.

## Prototypes (01/01/2027)

Twee printen, met de SCD40 (C3659421, 1880 op voorraad, $15,92) door JLCPCB bestukt. Bestanden en stappen: `ceiling-node-v4/productie-prototype/`.

## Zelf te solderen onderdelen: Farnell in plaats van LCSC (30/12/2026)

Bestellijst: `ceiling-node-v4/productie/bom-farnell.xlsx` (gemaakt met `tools/farnell.py`). De print verandert niet.

| Onderdeel | Was (LCSC) | Wordt (Farnell) |
|---|---|---|
| Schroefklemmen (7 per print) | KF350-3.5-2P | CamdenBoss CTBP3051/2, 2527545 |
| C1, C4 | RVT1V101M0607 | Panasonic EEEFK1V101XP, 1850114 |
| J8 | geen type gekozen | Harwin M20-9990345, 1022248 |
| Klapferriet FC1 | ZCAT3035-1330-BK | hetzelfde, 2364663 |
| CO2-sensor (6 nodes) | SCD40-D-R2 | SCD40-D-R1, 3677905: zelfde sensor, kleinere rol |

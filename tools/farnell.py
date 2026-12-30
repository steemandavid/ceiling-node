#!/usr/bin/env python3
"""Bestellijst bij Farnell voor de onderdelen die niet door JLCPCB geplaatst worden.
Gebruik: python3 tools/farnell.py   (schrijft in ceiling-node-v4/productie/)"""
import csv, os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ceiling-node-v4', 'productie')
# referenties, functie, bestelcode, fabrikant, type, specificatie, per print, nodig(2), bestellen(2), nodig(20), bestellen(20), reserve, opmerking
R = [
 ('J1, J2, J3, J5, J6, J7, J9', 'Schroefklemmen: 13,8 V (2x), shield (2x), luidspreker, sirene, rookmelder', '2527545', 'CamdenBoss', 'CTBP3051/2',
  '2-polig, steek 3,5 mm, 7 x 6,8 x 8,4 mm, gat 1,1 mm, 10 A, draad 24-18 AWG (hoogstens 1 mm²)', 7, 14, 20, 140, 150, '',
  'Vervangt KF350-3.5-2P. Zelfde gatenpatroon en pendikte volgens beide tekeningen. Minstens 10 stuks. J3 en J9 staan tegen elkaar: samen plaatsen en dan pas solderen.'),
 ('C1, C4', 'Buffer van de ingang en van de 12 V', '1850114', 'Panasonic', 'EEEFK1V101XP',
  '100 µF, 35 V, SMD, 6,3 x 7,7 mm, 105 °C', 2, 4, 5, 40, 45, '2611381 (Multicomp Pro MCVVT035M101EA6L, zelfde maat)',
  'Vervangt RVT1V101M0607. Let op de polariteit. Geen type van 8 mm nemen: dat past niet op de soldeervlakken.'),
 ('J8', 'Pinheader voor de PIR-module', '1022248', 'Harwin', 'M20-9990345',
  '1x3, steek 2,54 mm, recht, pen 0,64 mm', 1, 2, 5, 20, 25, '', 'Elke gewone rechte pinheader van 2,54 mm is ook goed.'),
 ('FC1', 'Klapferriet op de voedingskabel (niet solderen)', '2364663', 'TDK', 'ZCAT3035-1330-BK',
  'voor kabel tot 13 mm', 1, 2, 2, 20, 20, '1301661 (TDK ZCAT3035-1330, ook 13 mm)', 'Zelfde type als in het ontwerp. Een Farnell-pagina noemt het "niet meer geproduceerd", een andere heeft het op voorraad: nakijken.'),
 ('U11', 'CO2-sensor, enkel op 6 nodes', '3677905', 'Sensirion', 'SCD40-D-R1',
  'zelfde sensor als SCD40-D-R2, op rol van 60 in plaats van 600', 1, 0, 0, 6, 6, '', 'Neem niet 3805716 (SCD40-D-R2): daar is de minimumafname 600. Voorkant, soldeervlak onderaan: hete lucht of kookplaat nodig.'),
]
wb = Workbook(); w = wb.active; w.title = 'Farnell'
w.append(['Ceiling node v4.9: te bestellen bij Farnell']); w['A1'].font = Font(bold=True, size=14)
w.append(['Bestelcodes en maten gecontroleerd op 30/12/2026 via zoekresultaten en fabrikantgegevens. De Farnell-site zelf was niet bereikbaar: voorraad, prijs en minimumafname nakijken in het winkelmandje.']); w['A2'].font = Font(italic=True)
w.append([])
w.append(['Referenties', 'Functie', 'Farnell-bestelcode', 'Fabrikant', 'Fabrikantnummer', 'Specificatie', 'Per print', 'Prototype: nodig (2 printen)', 'Prototype: bestellen', 'Serie: nodig (20 printen)', 'Serie: bestellen', 'Reserve', 'Opmerking'])
for c in w[4]:
    c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='1F4E78')
for r in R: w.append(r)
for row in w.iter_rows(min_row=4):
    for c in row: c.alignment = Alignment(wrap_text=True, vertical='top')
    if row[0].row > 4:
        row[2].font = row[8].font = row[10].font = Font(bold=True)
        row[8].fill = row[10].fill = PatternFill('solid', fgColor='E2EFDA')
for i, x in enumerate((20, 34, 14, 13, 20, 38, 8, 12, 12, 12, 12, 30, 58)): w.column_dimensions[chr(65+i)].width = x
w.freeze_panes = 'A5'; w.page_setup.orientation = 'landscape'; w.page_setup.fitToWidth = 1; w.page_setup.fitToHeight = 0; w.sheet_properties.pageSetUpPr.fitToPage = True
wb.save(f'{P}/bom-farnell.xlsx')
for n, i in (('prototype', 8), ('serie', 10)):
    with open(f'{P}/bom-farnell-{n}.csv', 'w', newline='') as f:
        c = csv.writer(f); c.writerow(['Order Code', 'Quantity', 'Manufacturer Part Number', 'Reference'])
        c.writerows([r[2], r[i], r[4], r[0].replace(', ', ' ')] for r in R if r[i])

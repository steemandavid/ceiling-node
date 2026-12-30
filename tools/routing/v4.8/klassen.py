# netklasse: doelbreedte, afstand, kleinste breedte vlak bij een pad
WC={'Default':(.2,.15,.15),'Ingang':(1.5,.2,.6),'V12':(1.5,.15,.4),'V1':(1.0,.15,.25),'Mid':(.5,.15,.2)}
KL={'Ingang':['Net-(J1-Pin_1)','Net-(J2-Pin_1)','Net-(J2-Pin_2)','Net-(D1-A1)','Net-(D1-A2)','IN_A','IN_B'],
'V12':['+VBR','+12V','+12V_IN','UPS_12V','UPS_OUT','UPS_ACCU','VBAT','ACCU_PLUS','ACCU_MIN','+5V_UPS'],
'V1':['+5V','+5V_SW','+3V3','VBUS','Net-(D4-A)','Net-(U2-SW)','Net-(U3-SW)','Net-(U4-SW)','Net-(D24-A)'],
'Mid':['+3V3_A','GND','PIR_5V','SPK_P','SPK_N','Net-(U13-OUTP)','Net-(U13-OUTN)','Net-(BZ1-+)','Net-(BZ1--)','Net-(D6-A)','Net-(D6-K)','Net-(D7-A)','Net-(D10-A)','Net-(D10-K)','Net-(D11-A)','Net-(D12-A)','Net-(D12-K)','Net-(D13-A)','Net-(D14-A)','Net-(Q5-S)','Net-(U15-Vcc)']}
NC_={n:k for k,l in KL.items() for n in l}

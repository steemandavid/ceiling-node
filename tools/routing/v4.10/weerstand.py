import re
s=open('res11.py').read().split("if __name__")[0]; exec(s)
for net,a,c in(('+VBR','Q9.2','L4.1'),('+VBR','Q11.2','L4.1'),('+12V_IN','L4.2','D2.2'),('+12V_IN','L4.2','C1.1'),('+12V','D2.1','J6.1'),('+12V','D2.1','U3.3'),('+12V','D2.1','U4.3'),('+12V','D2.1','R36.1'),('+12V','D2.1','C4.1'),('+3V3','L3.2','U7.2'),('+5V','L2.2','U13.7'),('+5V','L2.2','D22.1'),('+5V','L2.2','U16.1'),('+12V','D3.1','U4.3')):
    print(net,a,c,'v4.9',R('bak49/ceiling-node-v4.kicad_pcb',net,a,c),'v4.10',R('E/i7.kicad_pcb',net,a,c),'mohm',flush=True)

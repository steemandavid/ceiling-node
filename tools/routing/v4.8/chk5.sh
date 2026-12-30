cd /tmp/claude-1000/s/099863721060/scratchpad; cp $1 E/ceiling-node-v4/ceiling-node-v4.kicad_pcb; cp E/klas.kicad_pro E/ceiling-node-v4/ceiling-node-v4.kicad_pro
cd E/ceiling-node-v4; kicad-cli pcb drc --severity-all --schematic-parity --format json -o ../drc.json ceiling-node-v4.kicad_pcb | tail -3
python3 - <<'P'
import json,collections
d=json.load(open('../drc.json')); c=collections.Counter(v['type'] for v in d['violations']); print(dict(c)); print('parity',collections.Counter((v['type'],v['description'][:60]) for v in d['schematic_parity']).most_common(6),'open',len(d['unconnected_items']))
for v in d['violations']:
    if v['type'] in('track_dangling','via_dangling','silk_overlap','lib_footprint_issues','lib_footprint_mismatch'): continue
    print(v['type'],v['description'][-75:],' || '.join(f"{i['description'][:60]} @{i['pos']['x']-150:.2f},{i['pos']['y']-120:.2f}" for i in v['items']))
P

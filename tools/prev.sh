T=/tmp/claude-1000/s/099863721060/scratchpad; D=/home/john/claudecode/projects/ceiling-node/ceiling-node-v4; N=ceiling-node-v4; cd $D; mkdir -p preview; rm -f preview/*
kicad-cli sch export pdf -o $N-schema.pdf $N.kicad_sch >/dev/null; kicad-cli sch export bom --fields 'Reference,Value,Footprint,LCSC,MPN,${QUANTITY},${DNP}' --labels 'Designator,Comment,Footprint,LCSC,MPN,Qty,DNP' --group-by 'Value,Footprint,LCSC' -o $N-bom.csv $N.kicad_sch >/dev/null
R="kicad-cli pcb render --background opaque --use-board-stackup-colors --quality high"
$R --side top -w 2000 --height 2000 -o preview/1-print-voorkant.png $N.kicad_pcb >/dev/null 2>&1
$R --side bottom -w 2000 --height 2000 -o preview/2-print-achterkant.png $N.kicad_pcb >/dev/null 2>&1
$R --side top --rotate "-55,0,40" --perspective -w 2000 --height 1400 -o preview/3-print-voorkant-schuin.png $N.kicad_pcb >/dev/null 2>&1
$R --side bottom --rotate "-50,0,25" --perspective -w 2000 --height 1400 -o preview/4-print-achterkant-schuin.png $N.kicad_pcb >/dev/null 2>&1
kicad-cli pcb export pdf --mode-single --black-and-white -l F.Fab,F.Mask,Edge.Cuts,Cmts.User -o $T/f.pdf $N.kicad_pcb >/dev/null 2>&1
kicad-cli pcb export pdf --mode-single --black-and-white --mirror -l B.Fab,B.Mask,Edge.Cuts,Cmts.User,B.Silkscreen -o $T/b.pdf $N.kicad_pcb >/dev/null 2>&1
pdftoppm -r 480 -singlefile -png $T/f.pdf $T/r/f; pdftoppm -r 480 -singlefile -png $T/b.pdf $T/r/b; pdftoppm -r 200 -singlefile -png $N-schema.pdf $T/r/s

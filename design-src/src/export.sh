#!/bin/sh
# inside container: gerbers + drill + zip + pictures for one half
set -e
h=$1; d=/work/out/pcb/$h; g=$d/gerber_$h
rm -rf $g; mkdir -p $g
kicad-cli pcb export gerbers --no-x2 --subtract-soldermask -l F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts -o $g/ $d/$h.kicad_pcb >/dev/null
kicad-cli pcb export drill --format excellon --excellon-separate-th --generate-map --map-format gerberx2 -o $g/ $d/$h.kicad_pcb >/dev/null
cd $g && rm -f ../${h}_gerber.zip && python3 -c "
import zipfile,os,sys
z=zipfile.ZipFile('../${h}_gerber.zip','w',zipfile.ZIP_DEFLATED)
[z.write(f) for f in sorted(os.listdir('.'))]
print(len(z.namelist()),'files')"
kicad-cli pcb export svg --mode-single --fit-page-to-board --exclude-drawing-sheet -l F.Cu,F.SilkS,Edge.Cuts -o $d/${h}_top.svg $d/$h.kicad_pcb >/dev/null
kicad-cli pcb export svg --mode-single --fit-page-to-board --exclude-drawing-sheet --mirror -l B.Cu,B.SilkS,Edge.Cuts -o $d/${h}_bottom.svg $d/$h.kicad_pcb >/dev/null

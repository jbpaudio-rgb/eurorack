#!/bin/bash
set -e
O=/home/claude/work/vca5u/out; B=$O/octavio-902-vca-5u.kicad_pcb
cd /home/claude/work/vca5u && MARG=0.85 python3 gen5u.py out | tail -2 > out/env.txt
cd /home/claude/work/fab
python3 dsn5u.py import /home/claude/work/vca5u parts5u $O/placement.json $O/vca5u.ses $B
FIN=0.4,0.3,1.0,0.5 python3 finish2.py $B | tail -1
python3 drc.py $B
rm -rf $O/gerbers; python3 gerber.py $B $O/gerbers octavio-902-vca-5u 222
python3 render.py $O/gerbers octavio-902-vca-5u 48 122 $O/apercu-carte.png

#!/bin/bash
# usage: route5u.sh MARG PASSES
set -e
cd /home/claude/work/vca5u
MARG=$1 python3 gen5u.py out | tail -2 > out/env.txt
export $(cat out/env.txt | xargs)
cd /home/claude/work/fab
python3 dsn5u.py export /home/claude/work/vca5u parts5u /home/claude/work/vca5u/out/placement.json /home/claude/work/vca5u/out/vca5u.dsn 0 2
cd /home/claude/work/vca5u/out && rm -f vca5u.ses
timeout 1500 xvfb-run -a java -jar /home/claude/work/freerouting.jar -de vca5u.dsn -do vca5u.ses -mp $2 > fr.log 2>&1 || true
cd /home/claude/work/fab
python3 dsn5u.py import /home/claude/work/vca5u parts5u /home/claude/work/vca5u/out/placement.json /home/claude/work/vca5u/out/vca5u.ses /home/claude/work/vca5u/out/octavio-902-vca-5u.kicad_pcb
python3 drc.py /home/claude/work/vca5u/out/octavio-902-vca-5u.kicad_pcb

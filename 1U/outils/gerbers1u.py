# Gerbers des façades 1U (alu 1 couche) : python3 gerbers1u.py
import os, sys, glob, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "..", "outils"))
import gerber
from modules1u import H1U
OUT = os.path.join(ROOT, "FABRICATION"); os.makedirs(OUT, exist_ok=True)
KEEP = ("F_Cu.gtl", "F_Mask.gts", "F_SilkS.gto", "Edge_Cuts.gm1", "NPTH.drl")
for pcb in sorted(glob.glob(os.path.join(ROOT, "*", "*-panel.kicad_pcb"))):
    name = os.path.basename(pcb)[:-10]
    tmp = os.path.join(OUT, "_tmp", name)
    M, n = gerber.board(pcb, tmp, name, 100.0 + H1U, pour=False)
    z = os.path.join(OUT, name.replace("-panel", "-facade-gerber") + ".zip")
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for k in KEEP: zf.write(os.path.join(tmp, f"{name}-{k}"), f"{name}-{k}")
    print(os.path.basename(z), "trous", n[1], "textes", len(M["texts"]))

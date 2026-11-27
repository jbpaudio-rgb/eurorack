# Board generator for the ocTavio 902 VCA 5U (through-hole).  Writes the .kicad_pcb (placed), placement.json and
# the BOM.  Routing : dsn5u.py export -> Freerouting -> dsn5u.py import.
import sys, json, csv, os
sys.path.insert(0, "/home/claude/work"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fp5u
from kicadgen import FP, footprint_pcb, footprint_mod, fp_bbox, q, f, U
import parts5u as M

OUT = sys.argv[1]
PROJ = "octavio-902-vca-5u"
os.makedirs(OUT, exist_ok=True)
OX, OY = 100.0, 100.0
W = 48.0                     # board width (fits behind a 2.125" panel)
parts = {p["ref"]: p for p in M.P}

ORDER = [
    ["J2", "J3", "J4", "J5", "J6", "J7", "J8"], ["J9", "J10", "J11"],
    ["U2", "C5", "C6", "R4", "R5", "R6", "R7", "R8", "R1", "R2", "R3", "R9"],
    ["U1", "C3", "C4", "R10", "R11", "C9", "R14", "R15", "R16", "D4", "D5", "R17", "R18"],
    ["U3", "C7", "C8", "R21", "C11", ("Q3", "Q4"), "R19", "C10", "R20", "R12", "D3", "R13", "Q5"],
    [("Q1", "Q2"), "R22", "R23", "C12", "R24", "R25", "R26", "R27", "R28", "R29", "RV1", "R30"],
    ["R31", "R32", "RV2", "R33", "R34", "C13", "R35", "R36", "R37", "D6", "D7", "R38", "R39", "R40", "R41"],
    ["J1", "D1", "D2", "C1", "C2"],
]
PAIR_DY = 3.0
MARG = float(os.environ.get("MARG", "0.55"))   # matched TO-92 pair : flat faces together, glued

def bbox_of(item, x, y):
    if isinstance(item, tuple):
        a = fp_bbox(parts[item[0]]["fp"], x, y, 0, "F", 0.5)
        b = fp_bbox(parts[item[1]]["fp"], x, y + PAIR_DY, 180, "F", 0.5)
        return (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))
    return fp_bbox(parts[item]["fp"], x, y, 0, "F", 0.5)

import numpy as np
X0, X1 = OX + 2.0, OX + W - 2.0
Y0 = OY + 6.5
RES = 0.25
GW = int((X1 - X0) / RES); GH = int(260 / RES)
occ = np.zeros((GH, GW), bool)
def rbbox(it, rot):
    if isinstance(it, tuple):
        a = fp_bbox(parts[it[0]]["fp"], 0, 0, rot, "F", MARG)
        dx, dy = (0, PAIR_DY) if rot == 0 else (PAIR_DY, 0)
        b = fp_bbox(parts[it[1]]["fp"], dx, dy, rot + 180, "F", MARG)
        return (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))
    return fp_bbox(parts[it]["fp"], 0, 0, rot, "F", MARG)
ymax = Y0
for grp in ORDER:
    for it in grp:
        best = None
        rots = (0,) if (isinstance(it, str) and it.startswith("J")) else (0, 90)
        for rot in rots:
            b = rbbox(it, rot)
            w = int(np.ceil((b[2] - b[0]) / RES)); h = int(np.ceil((b[3] - b[1]) / RES))
            for gy in range(0, GH - h, 2):
                if best and gy * RES + (b[3]-b[1]) >= best[0] + 0.01:
                    break
                row = occ[gy:gy + h]
                colfree = ~row.any(axis=0)
                run = 0; found = None
                for gx in range(GW):
                    run = run + 1 if colfree[gx] else 0
                    if run >= w:
                        found = gx - w + 1; break
                if found is not None:
                    key = gy * RES + (b[3] - b[1])
                    if best is None or key < best[0] - 0.01:
                        best = (key, rot, gx := found, gy, w, h, b)
                    break
        key, rot, gx, gy, w, h, b = best
        occ[gy:gy + h, gx:gx + w] = True
        xx = X0 + gx * RES - b[0]; yy = Y0 + gy * RES - b[1]
        if isinstance(it, tuple):
            parts[it[0]].update(X=xx, Y=yy, rot=rot)
            dx, dy = (0, PAIR_DY) if rot == 0 else (PAIR_DY, 0)
            parts[it[1]].update(X=xx + dx, Y=yy + dy, rot=rot + 180)
        else:
            parts[it].update(X=xx, Y=yy, rot=rot)
        ymax = max(ymax, Y0 + (gy + h) * RES)
y = ymax + 2.0
H = round(y - OY + 6.0)
BX0, BY0, BX1, BY1 = OX, OY, OX + W, OY + H
print("board", W, "x", H, "mm")

netnames = ["GND", "+15V", "-15V"]
for p in M.P:
    for n in p["pins"].values():
        if n and n not in netnames:
            netnames.append(n)
NETS = {"": 0}
for i, n in enumerate(netnames):
    NETS[n] = i + 1

pl = {}
for p in M.P:
    p["side"] = "F"
    pl[p["ref"]] = dict(fp=p["fp"], X=p["X"], Y=p["Y"], rot=p["rot"], side="F")
json.dump(pl, open(f"{OUT}/placement.json", "w"), indent=1)

def gr_text(t, x, y, layer, size=1.0, th=0.15, just="", mirror=False, ang=0):
    j = ""
    if just or mirror:
        j = " (justify" + (" " + just if just else "") + (" mirror" if mirror else "") + ")"
    return f'  (gr_text {q(t)} (at {f(x)} {f(y)} {f(ang)}) (layer {q(layer)}) (uuid {q(U())}) (effects (font (size {f(size)} {f(size)}) (thickness {f(th)})){j}))'

def npth(x, y, d):
    return f'''  (footprint "octavio_5u:MountingHole_M3" (layer "F.Cu") (uuid {q(U())}) (at {f(x)} {f(y)})
    (property "Reference" "H" (at 0 0 0) (layer "F.Fab") (uuid {q(U())}) (effects (font (size 0.5 0.5) (thickness 0.08)) hide))
    (property "Value" "M3" (at 0 0 0) (layer "F.Fab") (uuid {q(U())}) (effects (font (size 0.5 0.5) (thickness 0.08)) hide))
    (attr exclude_from_pos_files exclude_from_bom)
    (pad "" np_thru_hole circle (at 0 0) (size {f(d)} {f(d)}) (drill {f(d)}) (layers "*.Cu" "*.Mask") (uuid {q(U())})))'''

HDR = f'''(kicad_pcb (version 20240108) (generator "octavio_gen") (generator_version "8.0")
  (general (thickness 1.6) (legacy_teardrops no))
  (paper "A4")
  (title_block (title "ocTavio {M.NAME}") (company "ocTavio / Sinecraft") (rev "{M.REV}"))
  (layers
    (0 "F.Cu" signal) (31 "B.Cu" signal)
    (32 "B.Adhes" user "B.Adhesive") (33 "F.Adhes" user "F.Adhesive")
    (34 "B.Paste" user) (35 "F.Paste" user)
    (36 "B.SilkS" user "B.Silkscreen") (37 "F.SilkS" user "F.Silkscreen")
    (38 "B.Mask" user) (39 "F.Mask" user)
    (40 "Dwgs.User" user "User.Drawings") (41 "Cmts.User" user "User.Comments")
    (42 "Eco1.User" user "User.Eco1") (43 "Eco2.User" user "User.Eco2")
    (44 "Edge.Cuts" user) (45 "Margin" user)
    (46 "B.CrtYd" user "B.Courtyard") (47 "F.CrtYd" user "F.Courtyard")
    (48 "B.Fab" user) (49 "F.Fab" user)
  )
  (setup (pad_to_mask_clearance 0) (allow_soldermask_bridges_in_footprints no))
'''
pcb = [HDR]
for n, i in NETS.items():
    pcb.append(f"  (net {i} {q(n)})")
for p in M.P:
    pn = {k: v for k, v in p["pins"].items() if v}
    pcb.append("  " + footprint_pcb(p["fp"], p["ref"], p["val"], p["X"], p["Y"], p["rot"], "F", pn, NETS).replace("\n", "\n  "))
# silkscreen : "REF value" next to every part (what to solder where)
LBL = []
for p in M.P:
    fp = p["fp"].split(":")[1]
    b = fp_bbox(p["fp"], p["X"], p["Y"], p["rot"], "F", 0)
    v = p["rot"] % 180 == 90
    lab = p["val"].replace("1N4148", "4148")
    if fp.startswith(("R_", "D_", "C_Disc")):
        if v:
            LBL.append(gr_text(lab, p["X"] + 0.05, p["Y"], "F.SilkS", 0.75, 0.12, ang=90))
        else:
            LBL.append(gr_text(lab, p["X"], p["Y"] - 0.05, "F.SilkS", 0.75, 0.12))
    elif fp.startswith("Header") or fp.startswith("MTA"):
        LBL.append(gr_text(f'{p["ref"]} {p["val"]}', p["X"], b[1] - 0.6, "F.SilkS", 0.75, 0.13))
    elif fp.startswith("TO92"):
        off = {0: (0, b[1] - p["Y"] - 0.5), 180: (0, b[3] - p["Y"] + 0.5), 90: (b[0] - p["X"] - 0.5, 0), 270: (b[2] - p["X"] + 0.5, 0)}[p["rot"] % 360]
        LBL.append(gr_text(p["ref"], p["X"] + off[0], p["Y"] + off[1], "F.SilkS", 0.7, 0.11, ang=90 if v else 0))
    elif v:
        LBL.append(gr_text(f'{p["ref"]} {p["val"]}', b[0] - 0.6, p["Y"], "F.SilkS", 0.75, 0.12, ang=90))
    else:
        LBL.append(gr_text(f'{p["ref"]} {p["val"]}', p["X"], b[1] - 0.6, "F.SilkS", 0.75, 0.12))
pcb += LBL
# pin labels on the panel headers
for p in M.P:
    if p["fp"].endswith(("Header_1x02", "Header_1x03")):
        labs = {"Header_1x02": ["T", "G"], "Header_1x03": ["1", "2", "3"]}[p["fp"].split(":")[1]]
        for i, L in enumerate(labs):
            pcb.append(gr_text(L, p["X"] + (i - (len(labs) - 1) / 2) * 2.54, p["Y"] + 2.0, "F.SilkS", 0.7, 0.11))
j1 = parts["J1"]
for i, L in enumerate(["+15", "KEY", "+5", "GND", "-15", "-"]):
    pcb.append(gr_text(L, j1["X"] + (i - 2.5) * 2.54, j1["Y"] + 2.1, "F.SilkS", 0.55, 0.1))
pcb.append(gr_rect := f'  (gr_rect (start {f(BX0)} {f(BY0)}) (end {f(BX1)} {f(BY1)}) (stroke (width 0.1) (type default)) (fill none) (layer "Edge.Cuts") (uuid {q(U())}))')
HOLES = [(BX0 + 3.5, BY0 + 3.5), (BX1 - 3.5, BY0 + 3.5), (BX0 + 3.5, BY1 - 3.5), (BX1 - 3.5, BY1 - 3.5)]
for (hx, hy) in HOLES:
    pcb.append(npth(hx, hy, 3.2))
pcb.append(gr_text("ocTavio 902 VCA 5U", OX + W / 2, BY1 - 4.6, "F.SilkS", 1.3, 0.22))
pcb.append(gr_text(f"rev {M.REV}  dotcom +/-15 V", OX + W / 2, BY1 - 2.6, "F.SilkS", 0.9, 0.15))
pcb.append(gr_text("ocTavio 902 VCA 5U", OX + W / 2, BY1 - 4.6, "B.SilkS", 1.3, 0.22, "", True))
pcb.append(gr_text("cote soudure (vers la facade)", OX + W / 2, BY1 - 2.6, "B.SilkS", 0.9, 0.15, "", True))
def zone(net, layer):
    return f'''  (zone (net {NETS[net]}) (net_name {q(net)}) (layer {q(layer)}) (uuid {q(U())}) (hatch edge 0.5)
    (connect_pads (clearance 0.4)) (min_thickness 0.25) (filled_areas_thickness no)
    (fill (thermal_gap 0.5) (thermal_bridge_width 0.5))
    (polygon (pts (xy {f(BX0 + 0.5)} {f(BY0 + 0.5)}) (xy {f(BX1 - 0.5)} {f(BY0 + 0.5)}) (xy {f(BX1 - 0.5)} {f(BY1 - 0.5)}) (xy {f(BX0 + 0.5)} {f(BY1 - 0.5)}))))'''
pcb.append(zone("GND", "F.Cu")); pcb.append(zone("GND", "B.Cu"))
pcb.append(")")
open(f"{OUT}/{PROJ}.kicad_pcb", "w").write("\n".join(pcb) + "\n")
os.makedirs(f"{OUT}/octavio_5u.pretty", exist_ok=True)
for name in FP:
    if name.startswith("octavio_5u:"):
        open(f"{OUT}/octavio_5u.pretty/{name.split(':')[1]}.kicad_mod", "w").write(footprint_mod(name))
json.dump(dict(W=W, H=H, holes=HOLES), open(f"{OUT}/board.json", "w"))
print(f"BOUNDS={BX0 + 0.6},{BY0 + 0.6},{BX1 - 0.6},{BY1 - 0.6}")
print("HOLES=" + ";".join(f"{x}:{y}" for x, y in HOLES))

# ocTavio 902 VCA - 5U / MU (dotcom) front panel, 1 MU = 2.125" x 8.75" (53.975 x 222.25 mm).
# Same layout and style as the Eurorack 902 (rev 0.7), re-spaced for 1" Moog-style knobs and 1/4" jacks.
# Text sizes = Eurorack sizes x 1.73 (5U scale).  Aluminium PCB 1.6 mm, black mask, white silk, HASL silver bands.
import re, sys, json, math, os
sys.path.insert(0, "/home/claude/work")
from kicadgen import q, f, U

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
OX, OY = 100.0, 100.0
W, H = 53.975, 222.25
CX = W / 2
S = 1.73                                     # Eurorack -> 5U text scale
BAND = 2.25                                  # silver side bands (bent-flange look)
JACK_HOLE, POT_HOLE = 9.7, 9.7               # 3/8" bushings
el = []

def X(x): return OX + x
def Y(y): return OY + y
def text(t, x, y, size, bold=True, ang=0):
    th = size * (0.2 if bold else 0.15)
    el.append(f'  (gr_text {q(t)} (at {f(X(x))} {f(Y(y))} {f(ang)}) (layer "F.SilkS") (uuid {q(U())}) (effects (font (size {f(size)} {f(size)}) (thickness {f(th)}))))')
def line(x1, y1, x2, y2, w=0.35):
    el.append(f'  (gr_line (start {f(X(x1))} {f(Y(y1))}) (end {f(X(x2))} {f(Y(y2))}) (stroke (width {f(w)}) (type default)) (layer "F.SilkS") (uuid {q(U())}))')
def rect(x1, y1, x2, y2, layer):
    el.append(f'  (gr_rect (start {f(X(x1))} {f(Y(y1))}) (end {f(X(x2))} {f(Y(y2))}) (stroke (width 0)) (fill solid) (layer "{layer}") (uuid {q(U())}))')
def hole(x, y, d, oval=None):
    if oval:
        pad = f'(pad "" np_thru_hole oval (at 0 0) (size {f(oval[0])} {f(oval[1])}) (drill oval {f(oval[0])} {f(oval[1])}) (layers "*.Cu" "*.Mask") (uuid {q(U())}))'
    else:
        pad = f'(pad "" np_thru_hole circle (at 0 0) (size {f(d)} {f(d)}) (drill {f(d)}) (layers "*.Cu" "*.Mask") (uuid {q(U())}))'
    el.append(f'''  (footprint "octavio_5u:Hole" (layer "F.Cu") (uuid {q(U())}) (at {f(X(x))} {f(Y(y))})
    (property "Reference" "H" (at 0 0 0) (layer "F.Fab") (uuid {q(U())}) (effects (font (size 0.5 0.5) (thickness 0.08)) hide))
    (property "Value" "hole" (at 0 0 0) (layer "F.Fab") (uuid {q(U())}) (effects (font (size 0.5 0.5) (thickness 0.08)) hide))
    (attr exclude_from_pos_files exclude_from_bom)
    {pad})''')

def ticks(cx, cy, angles, r1=13.6, r2=15.4):
    for a in angles:
        t = math.radians(a)
        line(cx + r1 * math.sin(t), cy - r1 * math.cos(t), cx + r2 * math.sin(t), cy - r2 * math.cos(t))

# ---------------------------------------------------------------- layout (mm from the panel's top-left corner)
TITLE_Y = 5.4
K_CVL, K_RESP, K_FIX = 29.0, 69.5, 110.0       # equal spacing : 40.5 mm
JX = 11.8                                    # jack columns : CX -/+ JX
J_IN1, J_IN2 = 141.0, 160.0
J_CV12, J_CV3 = 185.0, 201.5
FR1, FR2 = 126.0, 170.0                      # frame lines

# mounting : 4 slots (top/bottom, left/right) centred on the 3/8" rails, 4.76 mm from the edges
MOUNT = [(8.0, 4.76), (W - 8.0, 4.76), (8.0, H - 4.76), (W - 8.0, H - 4.76)]
for (x, y) in MOUNT:
    hole(x, y, 0, oval=(6.0, 3.6))
# PCB standoffs (board 48 x 122 mm, M3 holes 3.5 mm from its corners), board centred, top edge at y = 16.5
PCB_TOP = 16.5
PCB_X0 = (W - 48.0) / 2
STAND = [(PCB_X0 + 3.5, PCB_TOP + 3.5), (PCB_X0 + 44.5, PCB_TOP + 3.5), (PCB_X0 + 3.5, PCB_TOP + 118.5), (PCB_X0 + 44.5, PCB_TOP + 118.5)]
for (x, y) in STAND:
    hole(x, y, 3.4)

# silver bands : bare copper, no mask (order HASL lead-free -> silver)
for x0 in (0.3, W - 0.3 - BAND):
    rect(x0, 0.3, x0 + BAND, H - 0.3, "F.Cu"); rect(x0, 0.3, x0 + BAND, H - 0.3, "F.Mask")

text("VCA", CX, TITLE_Y, 2.6 * S)
# CV LEVEL
text("CV LEVEL", CX, 11.4, 1.062 * S)
hole(CX, K_CVL, POT_HOLE); ticks(CX, K_CVL, (-135, -67.5, 0, 67.5, 135))
# RESPONSE
text("RESPONSE", CX, K_RESP - 17.3, 1.062 * S)
hole(CX, K_RESP, POT_HOLE); ticks(CX, K_RESP, (-135, -67.5, 0, 67.5, 135))
text("LIN.", CX - 16.2, K_RESP + 14.6, 0.938 * S); text("EXP.", CX + 16.2, K_RESP + 14.6, 0.938 * S)
# FIXED CONTROL VOLTAGE
text("FIXED", CX, 84.0, 1.062 * S); text("CONTROL VOLTAGE", CX, 87.8, 1.062 * S)
hole(CX, K_FIX, POT_HOLE)
ang = [-135 + 45 * i for i in range(7)]
ticks(CX, K_FIX, ang, 14.6, 16.2)
for i, a in enumerate(ang):
    t = math.radians(a); r = 18.8
    text(str(i), CX + r * math.sin(t), K_FIX - r * math.cos(t), 1.0 * S)
# signal frame
line(4.0, FR1, W - 4.0, FR1, 0.5); line(4.0, FR2, W - 4.0, FR2, 0.5); line(CX, FR1, CX, FR2, 0.5)
text("SIGNAL  INPUTS", CX - JX, 130.3, 0.775 * S); text("SIGNAL  OUTPUTS", CX + JX, 130.3, 0.775 * S)
JACKS = {"IN 1": (CX - JX, J_IN1), "IN 2": (CX - JX, J_IN2), "OUT +": (CX + JX, J_IN1), "OUT -": (CX + JX, J_IN2),
         "CV 1": (CX - JX, J_CV12), "CV 2": (CX + JX, J_CV12), "CV 3": (CX, J_CV3)}
for (x, y) in JACKS.values():
    hole(x, y, JACK_HOLE)
text("CONTROL  INPUTS", CX, 174.4, 0.775 * S)

# ocTavio logo : the Eurorack bitmap (16 mm wide) scaled x 1.73, centred at y = 212.6
src = open("/home/claude/eurorack/VCA/panel/octavio-902-vca-panel.kicad_pcb").read()
logo = [tuple(map(float, m)) for m in re.findall(r'\(gr_rect \(start ([\d.]+) ([\d.]+)\) \(end ([\d.]+) ([\d.]+)\) \(stroke \(width 0\)\) \(fill solid\) \(layer "F.SilkS"\)', src)]
lx0 = min(r[0] for r in logo); lx1 = max(r[2] for r in logo); ly0 = min(r[1] for r in logo); ly1 = max(r[3] for r in logo)
lcx, lcy = (lx0 + lx1) / 2, (ly0 + ly1) / 2
for (a, b, c, d) in logo:
    rect(CX + (a - lcx) * S, 212.6 + (b - lcy) * S, CX + (c - lcx) * S, 212.6 + (d - lcy) * S, "F.SilkS")

HDR = open("/home/claude/eurorack/VCA/panel/octavio-902-vca-panel.kicad_pcb").read().split('  (net 0 "")')[0]
HDR = HDR.replace("Octavio 902", "ocTavio 902 VCA 5U").replace("6HP", "1 MU")
pcb = [HDR.rstrip(), '  (net 0 "")'] + el
pcb.append(f'  (gr_rect (start {f(OX)} {f(OY)}) (end {f(X(W))} {f(Y(H))}) (stroke (width 0.1) (type default)) (fill none) (layer "Edge.Cuts") (uuid {q(U())}))')
pcb.append(f'  (gr_text "ocTavio 902 VCA 5U panel - 1 MU (2.125 x 8.75 in) - aluminium 1.6 mm, black mask, white silk, HASL" (at {f(OX)} {f(Y(H) + 4)} 0) (layer "Cmts.User") (uuid {q(U())}) (effects (font (size 1 1) (thickness 0.15)) (justify left)))')
pcb.append(")")
open(f"{OUT}/octavio-902-vca-5u-panel.kicad_pcb", "w").write("\n".join(pcb) + "\n")
json.dump(dict(jacks=JACKS, pots={"CV LEVEL": (CX, K_CVL), "RESPONSE": (CX, K_RESP), "FIXED CV": (CX, K_FIX)},
               mount=MOUNT, standoffs=STAND), open(f"{OUT}/panel.json", "w"), indent=1)
print("panel ok", len(el))

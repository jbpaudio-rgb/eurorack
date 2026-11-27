# Through-hole footprints for the ocTavio 5U (dotcom) boards.  Origin = centre of the part.
import sys
sys.path.insert(0, "/home/claude/work")
from kicadgen import FP, _tht, _rect

def axial(name, pitch, pad, drill, body, band=False):
    g = _rect(-body[0] / 2, -body[1] / 2, body[0] / 2, body[1] / 2, "SilkS")
    g += [("line", -pitch / 2 + 0.9, 0, -body[0] / 2, 0, "SilkS"), ("line", body[0] / 2, 0, pitch / 2 - 0.9, 0, "SilkS")]
    if band:  # cathode band on pad 1 side
        x = -body[0] / 2 + 0.6
        g += [("line", x, -body[1] / 2, x, body[1] / 2, "SilkS"), ("line", x + 0.25, -body[1] / 2, x + 0.25, body[1] / 2, "SilkS")]
    FP[name] = dict(pads=[_tht("1", -pitch / 2, 0, pad, drill, "rect" if band else "circle"), _tht("2", pitch / 2, 0, pad, drill)],
                    gfx=g, attr="through_hole", ref_y=-body[1] / 2 - 1.0)

axial("octavio_5u:R_Axial_P7.62", 7.62, 1.6, 0.8, (5.6, 2.2))
axial("octavio_5u:D_DO35_P7.62", 7.62, 1.6, 0.8, (4.0, 2.0), band=True)
axial("octavio_5u:D_DO41_P10.16", 10.16, 2.0, 1.0, (5.2, 2.7), band=True)
FP["octavio_5u:C_Disc_P5.08"] = dict(pads=[_tht("1", -2.54, 0, 1.6, 0.8), _tht("2", 2.54, 0, 1.6, 0.8)],
                                     gfx=_rect(-3.5, -1.3, 3.5, 1.3, "SilkS"), attr="through_hole", ref_y=-2.3)
FP["octavio_5u:CP_Radial_D5_P2.0"] = dict(pads=[_tht("1", -1.0, 0, 1.6, 0.8, "rect"), _tht("2", 1.0, 0, 1.6, 0.8)],
                                          gfx=[("circle", 0, 0, 2.6, "SilkS"), ("line", -2.2, -2.9, -2.2, -1.9, "SilkS"),
                                               ("line", -2.7, -2.4, -1.7, -2.4, "SilkS"),
                                               ("line", -2.6, -2.6, 2.6, -2.6, "Fab"), ("line", -2.6, 2.6, 2.6, 2.6, "Fab")],
                                          attr="through_hole", ref_y=-3.6)

def dip(name, n):
    half = n // 2
    pads = []
    y0 = -(half - 1) * 2.54 / 2
    for i in range(half):
        pads.append(_tht(str(i + 1), -3.81, y0 + i * 2.54, 1.5, 0.8, "rect" if i == 0 else "circle"))
    for i in range(half):
        pads.append(_tht(str(half + i + 1), 3.81, -y0 - i * 2.54, 1.5, 0.8))
    L = -y0 + 1.27
    g = _rect(-2.6, -L, 2.6, L, "SilkS") + [("line", -0.8, -L, 0, -L + 1.0, "SilkS"), ("line", 0, -L + 1.0, 0.8, -L, "SilkS"),
                                          ("line", -5.0, -L, 5.0, -L, "Fab"), ("line", -5.0, L, 5.0, L, "Fab")]
    FP[name] = dict(pads=pads, gfx=g, attr="through_hole", ref_y=-L - 1.0)
dip("octavio_5u:DIP14", 14)
dip("octavio_5u:DIP8", 8)

# TO-92, legs in line 2.54 mm, BC547 order seen from the flat face : C B E
FP["octavio_5u:TO92_CBE"] = dict(pads=[_tht("C", -2.54, 0, 1.5, 0.75, "rect"), _tht("B", 0, 0, 1.5, 0.75), _tht("E", 2.54, 0, 1.5, 0.75)],
                                 gfx=[("line", -2.4, 1.4, 2.4, 1.4, "SilkS"), ("line", -2.4, 1.4, -2.4, -1.0, "SilkS"),
                                      ("line", 2.4, 1.4, 2.4, -1.0, "SilkS"), ("line", -2.4, -1.0, 0, -2.6, "SilkS"),
                                      ("line", 0, -2.6, 2.4, -1.0, "SilkS")],
                                 attr="through_hole", ref_y=-3.4)

def header(name, n, key=None):
    pads = [_tht(str(i + 1), (i - (n - 1) / 2) * 2.54, 0, 1.8, 1.0, "rect" if i == 0 else "circle") for i in range(n)]
    L = n * 2.54 / 2
    g = _rect(-L, -1.3, L, 1.3, "SilkS")
    if key:  # dotcom key : pin 2 removed
        g += [("line", pads[key - 1]["x"] - 0.6, -0.6, pads[key - 1]["x"] + 0.6, 0.6, "SilkS"),
              ("line", pads[key - 1]["x"] - 0.6, 0.6, pads[key - 1]["x"] + 0.6, -0.6, "SilkS")]
    FP[name] = dict(pads=pads, gfx=g, attr="through_hole", ref_y=-2.3)
header("octavio_5u:Header_1x02", 2)
header("octavio_5u:Header_1x03", 3)
header("octavio_5u:MTA100_1x06_Dotcom", 6, key=2)

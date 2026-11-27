# ocTavio 902 VCA 5U : bent-aluminium front panel (Moog / dotcom style) for sheet-metal fabrication (JLCCNC).
# Reads the artwork of the flat panel (panel/octavio-902-vca-5u-panel.kicad_pcb) and writes :
#   - STEP 3D model (mandatory for the sheet-metal quote) : 1.5 mm aluminium 5052, both sides bent back 90 deg,
#     the flanges stop 10.5 mm from top and bottom so the panel still sits flat on the 3/8" rails (relief notches);
#   - DXF of the front face (outline, holes, silkscreen as outlines) for the silkscreen order ;
#   - PNG preview of the front.
import sys, math, os
sys.path.insert(0, "/home/claude/work/fab")
from gerber import load, FONT
from matplotlib.textpath import TextPath
import cadquery as cq
import ezdxf
from PIL import Image, ImageDraw

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
NAME = "octavio-902-vca-5u-tole"
T = 1.5                 # 0.062" aluminium, like the dotcom panels
W = 53.8                # 2.125" minus 0.175 mm so neighbouring panels never bind
H = 222.25              # 8.75"
D = 12.7                # flange depth (1/2")
RAIL = 10.5             # top / bottom zone left flat for the rails (0.4" + margin)
RIN = 1.25              # inner bend radius (outer 2.75 mm, JLCCNC table for 1.5 mm)
SHIFT = (53.975 - W) / 2

M = load(SRC)
def px(x): return x - 100.0 - SHIFT
def py(y): return y - 100.0

# ------------------------------------------------------------------ geometry from the flat artwork
holes = []
for p in M["pads"]:
    if p["drill"]:
        if p["drill"][0] == "hole":
            holes.append(("c", px(p["x"]), py(p["y"]), p["drill"][1]))
        else:
            holes.append(("s", px(p["x"]), py(p["y"]), p["drill"][1], p["drill"][2]))
HOLES_SILK = []
silk = []           # closed polygons (front-face coordinates, y down)
def text_polys(t, x, y, size, ang=0.0):
    em = size / 0.73
    tp = TextPath((0, 0), t, size=em, prop=FONT)
    bb = tp.get_extents(); dx = -(bb.x0 + bb.x1) / 2; dy = -size / 2
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    polys = [p for p in tp.to_polygons(closed_only=True) if len(p) > 2]
    def area(p):
        return 0.5 * sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))
    if not polys:
        return []
    sg = 1 if area(max(polys, key=lambda p: abs(area(p)))) > 0 else -1
    out = []
    for poly in polys:
        pts = [(x + (u + dx) * ca - (v + dy) * sa, y - ((u + dx) * sa + (v + dy) * ca)) for u, v in poly]
        (HOLES_SILK if area(poly) * sg < 0 else out).append(pts)
    return out
for t in M["texts"]:
    if t["layer"] == "F.SilkS":
        silk += text_polys(t["t"], px(t["x"]), py(t["y"]), t["size"], t.get("ang", 0.0))
for g in M["gfx"]:
    if g[1] == "F.SilkS" and g[0] == "line":
        _, _, x1, y1, x2, y2, w = g
        x1, y1, x2, y2 = px(x1), py(y1), px(x2), py(y2)
        L = math.hypot(x2 - x1, y2 - y1) or 1e-6
        nx, ny = -(y2 - y1) / L * w / 2, (x2 - x1) / L * w / 2
        silk.append([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny), (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)])
logo = [r for r in M["rects"] if r[0] == "F.SilkS"]
# merge the logo bitmap rows into runs (fewer, cleaner polygons)
for (_, a, b, c, d) in logo:
    silk.append([(px(a), py(b)), (px(c), py(b)), (px(c), py(d)), (px(a), py(d))])

# ------------------------------------------------------------------ STEP (cadquery), front face at z = 0, metal towards +z
face = cq.Workplane("XY").box(W, H, T, centered=False)
for h in holes:
    if h[0] == "c":
        face = face.cut(cq.Workplane("XY").center(h[1], h[2]).circle(h[3] / 2).extrude(T))
    else:
        w_, h_ = h[3], h[4]
        L_, R_ = max(w_, h_), min(w_, h_)
        sl = cq.Workplane("XY").center(h[1], h[2]).slot2D(L_, R_, 0 if w_ >= h_ else 90).extrude(T)
        face = face.cut(sl)
y0, y1 = RAIL, H - RAIL
ro = RIN + T
def flange(left):
    # quarter-round bend + straight flange, swept along y between the rails
    if left:
        prof = (cq.Workplane("XZ", origin=(0, y0, 0))
                .moveTo(ro, 0).threePointArc((ro - ro * math.cos(math.radians(45)), ro - ro * math.sin(math.radians(45))), (0, ro))
                .lineTo(0, D).lineTo(T, D).lineTo(T, ro)
                .threePointArc((ro - RIN * math.cos(math.radians(45)), ro - RIN * math.sin(math.radians(45))), (ro, T))
                .lineTo(ro, 0).close())
    else:
        prof = (cq.Workplane("XZ", origin=(0, y0, 0))
                .moveTo(W - ro, 0).threePointArc((W - ro + ro * math.cos(math.radians(45)), ro - ro * math.sin(math.radians(45))), (W, ro))
                .lineTo(W, D).lineTo(W - T, D).lineTo(W - T, ro)
                .threePointArc((W - ro + RIN * math.cos(math.radians(45)), ro - RIN * math.sin(math.radians(45))), (W - ro, T))
                .lineTo(W - ro, 0).close())
    return prof.extrude(-(y1 - y0))   # XZ normal is -y : extrude negative = towards +y
body = face
# round the face corners where the bends are : remove the square edge strip, add the bent sections
strip = cq.Workplane("XY").box(ro, y1 - y0, T, centered=False).translate((0, y0, 0))
body = body.cut(strip).cut(strip.translate((W - ro, 0, 0)))
body = body.union(flange(True)).union(flange(False))
# bend relief notches (1.5 mm wide, into the face up to the bend tangent) at the four ends of the bends
for (x, y) in ((0, y0 - T), (W - ro, y0 - T), (0, y1), (W - ro, y1)):
    body = body.cut(cq.Workplane("XY").box(ro, T, T, centered=False).translate((x, y, 0)))
cq.exporters.export(body, f"{OUT}/{NAME}.step")
bb = body.val().BoundingBox()
print("STEP bbox", round(bb.xlen, 2), round(bb.ylen, 2), round(bb.zlen, 2), "valid", body.val().isValid())

# ------------------------------------------------------------------ DXF (front face, as seen from the front, y up in DXF)
doc = ezdxf.new("R2010"); doc.units = ezdxf.units.MM
msp = doc.modelspace()
for name, col in (("CONTOUR", 7), ("TROUS", 1), ("PLIS", 3), ("SERIGRAPHIE_BLANC", 5), ("NOTES", 8)):
    doc.layers.add(name, color=col)
def Y(y): return H - y
msp.add_lwpolyline([(0, 0), (W, 0), (W, H), (0, H)], close=True, dxfattribs={"layer": "CONTOUR"})
for x in (ro, W - ro):
    msp.add_line((x, Y(y0)), (x, Y(y1)), dxfattribs={"layer": "PLIS", "linetype": "DASHED"} if "DASHED" in doc.linetypes else {"layer": "PLIS"})
for h in holes:
    if h[0] == "c":
        msp.add_circle((h[1], Y(h[2])), h[3] / 2, dxfattribs={"layer": "TROUS"})
    else:
        w_, h_ = h[3], h[4]; r = min(w_, h_) / 2; a = (max(w_, h_) - min(w_, h_)) / 2
        cx, cy = h[1], Y(h[2])
        if w_ >= h_:
            msp.add_lwpolyline([(cx - a, cy - r, 0), (cx + a, cy - r, 1), (cx + a, cy + r, 0), (cx - a, cy + r, 1)], format="xyb", close=True, dxfattribs={"layer": "TROUS"})
        else:
            msp.add_lwpolyline([(cx + r, cy - a, 0), (cx + r, cy + a, 1), (cx - r, cy + a, 0), (cx - r, cy - a, 1)], format="xyb", close=True, dxfattribs={"layer": "TROUS"})
for poly in silk + HOLES_SILK:
    msp.add_lwpolyline([(x, Y(y)) for x, y in poly], close=True, dxfattribs={"layer": "SERIGRAPHIE_BLANC"})
msp.add_text("ocTavio 902 VCA 5U - alu 5052 1.5 mm, anodise noir, serigraphie blanche, cotes pliees a 90 deg vers l'arriere (12.7 mm)",
             dxfattribs={"layer": "NOTES", "height": 2.0}).set_placement((0, -6))
doc.saveas(f"{OUT}/{NAME}-serigraphie.dxf")

# ------------------------------------------------------------------ PNG preview (front, the bends drawn as a shaded edge)
S = 16
img = Image.new("RGB", (int(W * S) + 40, int(H * S) + 40), (217, 214, 208))
d = ImageDraw.Draw(img)
O = 20
def P(x, y): return (O + x * S, O + y * S)
d.rectangle([P(0, 0), P(W, H)], fill=(22, 22, 24))
for x0 in (0, W - ro):   # bend : lighter gradient where the metal curves away
    for k in range(int(ro * S)):
        f_ = abs((k / (ro * S)) - (0 if x0 == 0 else 1))
        c = int(150 - 110 * (1 - f_) ** 0.5) if x0 == 0 else int(150 - 110 * f_ ** 0.5)
        d.line([(O + x0 * S + k, O + y0 * S), (O + x0 * S + k, O + y1 * S)], fill=(c, c, c + 4))
for (x, y) in ((0, y0 - T), (W - ro, y0 - T), (0, y1), (W - ro, y1)):
    d.rectangle([P(x, y), P(x + ro, y + T)], fill=(217, 214, 208))
for poly in silk:
    d.polygon([P(x, y) for x, y in poly], fill=(240, 240, 240))
for poly in HOLES_SILK:
    d.polygon([P(x, y) for x, y in poly], fill=(22, 22, 24))
for h in holes:
    if h[0] == "c":
        r = h[3] / 2; d.ellipse([P(h[1] - r, h[2] - r), P(h[1] + r, h[2] + r)], fill=(217, 214, 208))
    else:
        w_, h_ = h[3], h[4]; d.rounded_rectangle([P(h[1] - w_ / 2, h[2] - h_ / 2), P(h[1] + w_ / 2, h[2] + h_ / 2)], radius=min(w_, h_) * S / 2, fill=(217, 214, 208))
img.save(f"{OUT}/apercu-tole.png")
print("silk polys", len(silk), "holes", len(holes))

# Génère les façades ocTavio 1U (KiCad + aperçus). Usage : python3 gen1u.py
import os, sys, math, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, "..", "outils", "generateur"))
from kicadgen import U, q, f
from modules1u import MODS, H1U
from PIL import Image
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch, Polygon
from matplotlib.colors import LinearSegmentedColormap

LOGO = np.array(Image.open(os.path.join(ROOT, "..", "logo-ocTavio.png")).convert("RGBA"))[:, :, 3] > 128
LOGO_W = 10.0
STRIP = (0.3, 1.6)
BANDES = False      # bandes argent sur les côtés : retirées (façades tout en noir)
HOLE = dict(jack=6.2, pot=7.5, led=3.2, btn=5.4, enc=7.2)   # perçages ronds (mm) ; potards 9 mm à écrou : 7,5 mm (un peu de jeu)
TOG_DD = (5.4, 4.3)   # inverseurs 1U : trou « double-D » (Ø 5,4 mm, méplats haut/bas à 4,3 mm), relevé sur une façade Quadratt
def dd_points(x, y, D=TOG_DD[0], F=TOG_DD[1], n=24):
    r = D / 2; a0 = math.asin(F / 2 / r); P = []
    for a in np.linspace(-a0, a0, n): P.append((x + r * math.cos(a), y + r * math.sin(a)))
    for a in np.linspace(math.pi - a0, math.pi + a0, n): P.append((x + r * math.cos(a), y + r * math.sin(a)))
    return P   # polygone fermé (y vers le bas), méplats en haut et en bas
OX = OY = 100.0
TRI = {"down": [(-0.8, -0.6), (0.8, -0.6), (0, 0.7)], "right": [(-0.6, -0.8), (-0.6, 0.8), (0.7, 0)]}

def slots(m):
    xs = [7.5] if m["hp"] <= 4 else [7.5, 7.5 + (m["hp"] - 3) * 5.08]
    return [(x, y) for x in xs for y in (3.0, H1U - 3.0)]

def logo_pos(m):
    if m["hp"] <= 4: return None
    lx = m["logo_x"] if m["logo_x"] is not None else m["W"] / 2
    lh = LOGO.shape[0] * LOGO_W / LOGO.shape[1]
    return (lx - LOGO_W / 2, H1U - 3.0 - lh / 2, LOGO_W, lh)

from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
_FONT = FontProperties(family="DejaVu Sans", weight="bold")
def title_size(m):
    # 2,4 mm comme en 3U, réduit si le titre ne passe pas entre les fentes du haut (1 mm de marge de chaque côté)
    if not m["title"]: return 0
    sl = sorted(x for x, y in slots(m) if y < 10)
    avail = (sl[1] - sl[0] - 5.2 - 2.0) if len(sl) > 1 else m["W"] - 4
    s = 2.4
    while TextPath((0, 0), m["title"], size=s / 0.73, prop=_FONT).get_extents().width > avail and s > 1.6: s = round(s - 0.1, 2)
    return s

def kicad(m, out):
    W = m["W"]; L = []
    L.append(f'''(kicad_pcb (version 20240108) (generator "octavio_gen") (generator_version "8.0")
  (general (thickness 1.6) (legacy_teardrops no))
  (paper "A4")
  (title_block (title "ocTavio {m['title'] or m['key']} 1U panel ({m['hp']} HP)") (company "ocTavio") (rev "0.1"))
  (layers (0 "F.Cu" signal) (31 "B.Cu" signal) (36 "B.SilkS" user "B.Silkscreen") (37 "F.SilkS" user "F.Silkscreen")
    (38 "B.Mask" user) (39 "F.Mask" user) (41 "Cmts.User" user "User.Comments") (44 "Edge.Cuts" user) (49 "F.Fab" user))
  (setup (pad_to_mask_clearance 0))
  (net 0 "")''')
    def npth(x, y, d, oval=None):
        sh = f'oval (at 0 0) (size {f(oval[0])} {f(oval[1])}) (drill oval {f(oval[0])} {f(oval[1])})' if oval else f'circle (at 0 0) (size {f(d)} {f(d)}) (drill {f(d)})'
        L.append(f'''  (footprint "octavio_mu:Hole" (layer "F.Cu") (uuid {q(U())}) (at {f(OX+x)} {f(OY+y)})
    (property "Reference" "H" (at 0 0 0) (layer "F.Fab") (uuid {q(U())}) (effects (font (size 0.5 0.5) (thickness 0.08)) hide))
    (property "Value" "hole" (at 0 0 0) (layer "F.Fab") (uuid {q(U())}) (effects (font (size 0.5 0.5) (thickness 0.08)) hide))
    (attr exclude_from_pos_files exclude_from_bom)
    (pad "" np_thru_hole {sh} (layers "*.Cu" "*.Mask") (uuid {q(U())})))''')
    def ln(x1, y1, x2, y2, layer="F.SilkS", w=0.3):
        L.append(f'  (gr_line (start {f(OX+x1)} {f(OY+y1)}) (end {f(OX+x2)} {f(OY+y2)}) (stroke (width {w}) (type default)) (layer {q(layer)}) (uuid {q(U())}))')
    def frect(x0, y0, x1, y1, layer):
        L.append(f'  (gr_rect (start {f(OX+x0)} {f(OY+y0)}) (end {f(OX+x1)} {f(OY+y1)}) (stroke (width 0)) (fill solid) (layer {q(layer)}) (uuid {q(U())}))')
    def txt(t, x, y, s):
        L.append(f'  (gr_text {q(t)} (at {f(OX+x)} {f(OY+y)} 0) (layer "F.SilkS") (uuid {q(U())}) (effects (font (size {f(s)} {f(s)}) (thickness {f(round(s*0.2,3))}))))')
    L.append(f'  (gr_rect (start {f(OX)} {f(OY)}) (end {f(OX+W)} {f(OY+H1U)}) (stroke (width 0.1) (type default)) (fill none) (layer "Edge.Cuts") (uuid {q(U())}))')
    for x, y in slots(m): npth(x, y, 3.2, (5.2, 3.2))
    for x0, x1 in (((STRIP[0], STRIP[1]), (W - STRIP[1], W - STRIP[0])) if BANDES else ()):
        for lay in ("F.Cu", "F.Mask"): frect(x0, 0.3, x1, H1U - 0.3, lay)
    if m["title"]: txt(m["title"], W / 2, 3.0, title_size(m))
    for e in m["E"]:
        k = e[0]
        if k in HOLE: npth(e[1], e[2], HOLE[k])
        if k == "tog":
            P = dd_points(e[1], e[2])
            for (a, b), (c, d) in zip(P, P[1:] + P[:1]): ln(a, b, c, d, layer="Edge.Cuts", w=0.1)
        if k == "hole": npth(e[1], e[2], e[3])
        elif k == "rect":   # découpe rectangulaire (écran, USB)
            _, cx, cy, w, h = e
            L.append(f'  (gr_rect (start {f(OX+cx-w/2)} {f(OY+cy-h/2)}) (end {f(OX+cx+w/2)} {f(OY+cy+h/2)}) (stroke (width 0.1) (type default)) (fill none) (layer "Edge.Cuts") (uuid {q(U())}))')
        elif k == "frame":
            _, cx, cy, w, h = e; x0, y0, x1, y1 = cx-w/2, cy-h/2, cx+w/2, cy+h/2
            for a in ((x0,y0,x1,y0),(x1,y0,x1,y1),(x1,y1,x0,y1),(x0,y1,x0,y0)): ln(*a)
        elif k == "text": txt(e[1], e[2], e[3], e[4])
        elif k == "box":
            _, x0, y0, x1, y1 = e
            for a in ((x0,y0,x1,y0),(x1,y0,x1,y1),(x1,y1,x0,y1),(x0,y1,x0,y0)): ln(*a)
        elif k == "line":
            for (a, b) in zip(e[1], e[1][1:]): ln(a[0], a[1], b[0], b[1], w=0.25)
        elif k == "tri":
            pts = " ".join(f"(xy {f(OX+e[1]+dx)} {f(OY+e[2]+dy)})" for dx, dy in TRI[e[3]])
            L.append(f'  (gr_poly (pts {pts}) (stroke (width 0.1) (type solid)) (fill solid) (layer "F.SilkS") (uuid {q(U())}))')
        elif k == "pot":
            _, x, y, r1, r2 = e
            for i in range(11):
                a = math.radians(-135 + 27 * i)
                ln(x + r1*math.sin(a), y - r1*math.cos(a), x + r2*math.sin(a), y - r2*math.cos(a), w=0.25)
    lp = logo_pos(m)
    if lp:
        px = LOGO_W / LOGO.shape[1]
        for r in range(LOGO.shape[0]):
            row = LOGO[r]; c = 0
            while c < len(row):
                if row[c]:
                    s = c
                    while c < len(row) and row[c]: c += 1
                    frect(lp[0] + s*px, lp[1] + r*px, lp[0] + c*px, lp[1] + (r+1)*px, "F.SilkS")
                else: c += 1
    L.append(f'  (gr_text "ocTavio 1U {m["key"]} - alu 1.6 mm, vernis noir, serigraphie blanche" (at {f(OX)} {f(OY+H1U+4)} 0) (layer "Cmts.User") (uuid {q(U())}) (effects (font (size 1 1) (thickness 0.15)) (justify left)))')
    L.append(")")
    name = f"octavio-1u-{m['key'].lower()}-panel"
    open(os.path.join(out, name + ".kicad_pcb"), "w").write("\n".join(L) + "\n")
    open(os.path.join(out, name + ".kicad_pro"), "w").write(json.dumps({"meta": {"filename": name + ".kicad_pro", "version": 1}}, indent=2))

LOGO_IMG = np.zeros(LOGO.shape + (4,)); LOGO_IMG[LOGO] = (1, 1, 1, 1)
ALU = LinearSegmentedColormap.from_list("al", ["#8d8d8d", "#e6e6e6", "#9c9c9c"])
def draw(ax, m, x0, ppm):
    W = m["W"]
    ax.add_patch(Rectangle((x0, 0), W, H1U, fc="#111111", ec="#555", lw=0.4))
    for a, b in (((STRIP[0]-0.3, STRIP[1]), (W-STRIP[1], W-STRIP[0]+0.3)) if BANDES else ()):
        ax.imshow(np.linspace(0, 1, 32).reshape(1, -1), extent=(x0+a, x0+b, H1U, 0), cmap=ALU, aspect="auto", zorder=2)
    for x, y in slots(m):
        ax.add_patch(FancyBboxPatch((x0+x-1.0, y), 2.0, 0.0, boxstyle="round,pad=1.6", fc="#d9d6d0", ec="none", zorder=3))
    T = lambda t, x, y, s: ax.text(x0+x, y, t, color="white", ha="center", va="center", fontsize=s*ppm*1.45, fontweight="bold", family="DejaVu Sans", zorder=5)
    if m["title"]: T(m["title"], W/2, 3.0, title_size(m))
    for e in m["E"]:
        k = e[0]
        if k == "jack":
            ax.add_patch(Circle((x0+e[1], e[2]), 3.6, fc="#a8a49a", ec="#666", lw=0.4, zorder=4)); ax.add_patch(Circle((x0+e[1], e[2]), 1.8, fc="#050505", zorder=4))
        elif k == "pot":
            _, x, y, r1, r2 = e
            for i in range(11):
                a = math.radians(-135 + 27*i)
                ax.plot([x0+x+r1*math.sin(a), x0+x+r2*math.sin(a)], [y-r1*math.cos(a), y-r2*math.cos(a)], color="white", lw=0.6, zorder=4)
            ax.add_patch(Circle((x0+x, y), 6.0, fc="#151515", ec="#777", lw=0.6, zorder=4)); ax.add_patch(Circle((x0+x, y), 3.9, fc="#b9b4a6", ec="#666", lw=0.4, zorder=4))
            ax.plot([x0+x-2.4, x0+x-4.2], [y+2.4, y+4.2], color="white", lw=1.0, zorder=5)
        elif k == "enc":
            ax.add_patch(Circle((x0+e[1], e[2]), 6.4, fc="#151515", ec="#777", lw=0.6, zorder=4)); ax.add_patch(Circle((x0+e[1], e[2]), 4.6, fc="#2a2a2a", ec="#555", lw=0.4, zorder=4))
        elif k == "tog":
            ax.add_patch(Polygon([(x0+a, b) for a, b in dd_points(e[1], e[2])], fc="#9a9a9a", ec="#666", lw=0.4, zorder=4)); ax.plot([x0+e[1]]*2, [e[2], e[2]-3.0], color="#ddd", lw=2.2, solid_capstyle="round", zorder=5)
        elif k == "led":
            ax.add_patch(Circle((x0+e[1], e[2]), 1.6, fc="#c0282d", ec="#666", lw=0.4, zorder=4))
        elif k == "btn":
            ax.add_patch(Circle((x0+e[1], e[2]), 3.0, fc="#1c1c1c", ec="#777", lw=0.5, zorder=4)); ax.add_patch(Circle((x0+e[1], e[2]), 2.3, fc="#2c2c2c", ec="#555", lw=0.3, zorder=4))
        elif k == "hole":
            ax.add_patch(Circle((x0+e[1], e[2]), 2.6, fc="#b8b8b8", ec="#666", lw=0.4, zorder=4)); ax.plot([x0+e[1]-1.3, x0+e[1]+1.3], [e[2]]*2, color="#555", lw=0.8, zorder=5)
        elif k == "rect":
            _, cx, cy, w, h = e
            if w > 20:
                ax.add_patch(Rectangle((x0+cx-w/2, cy-h/2), w, h, fc="#061018", ec="#333", lw=0.4, zorder=4))
                xs = np.linspace(-w/2+1.5, w/2-1.5, 120); ax.plot(x0+cx+xs, cy+3.5*np.sin(xs/3.2), color="#5fc6d9", lw=0.8, zorder=5)
            else:
                ax.add_patch(Rectangle((x0+cx-w/2, cy-h/2), w, h, fc="#b0b0b0", ec="#555", lw=0.4, zorder=4)); ax.add_patch(Rectangle((x0+cx-w/2+1.2, cy-1.0), w-2.4, 2.0, fc="#111", zorder=5))
        elif k in ("frame", "box"):
            if k == "frame": _, cx, cy, w, h = e; a, b, c, d = cx-w/2, cy-h/2, cx+w/2, cy+h/2
            else: _, a, b, c, d = e
            ax.plot([x0+a, x0+c, x0+c, x0+a, x0+a], [b, b, d, d, b], color="#9a9a9a", lw=0.3*ppm*0.6, zorder=3)
        elif k == "line":
            ax.plot([x0+p[0] for p in e[1]], [p[1] for p in e[1]], color="#9a9a9a", lw=0.25*ppm*0.6, zorder=3)
        elif k == "tri":
            ax.add_patch(Polygon([(x0+e[1]+dx, e[2]+dy) for dx, dy in TRI[e[3]]], fc="white", ec="none", zorder=5))
        elif k == "text": T(e[1], e[2], e[3], e[4])
    lp = logo_pos(m)
    if lp: ax.imshow(LOGO_IMG, extent=(x0+lp[0], x0+lp[0]+lp[2], lp[1]+lp[3], lp[1]), zorder=5, interpolation="bilinear")

def preview(mods, path, mm_px=9.0):
    W = sum(m["W"] for m in mods) + 0.34 * (len(mods) - 1)
    fig = plt.figure(figsize=((W+4)*mm_px/100, (H1U+4)*mm_px/100), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(-2, W+2); ax.set_ylim(H1U+2, -2); ax.axis("off"); fig.patch.set_facecolor("#d9d6d0")
    ppm = mm_px * 0.72
    x = 0.0
    for m in mods: draw(ax, m, x, ppm); x += m["W"] + 0.34
    fig.savefig(path, facecolor=fig.get_facecolor()); plt.close(fig)

def gabarits(mods, path):
    # Gabarits papier 1:1 (Letter), à imprimer à 100 % : contour, trous avec croix de centrage, découpes.
    from matplotlib.backends.backend_pdf import PdfPages
    PW, PH = 215.9, 279.4; MX, MY, GAP = 15.0, 22.0, 14.0
    pages, cur, y = [], [], MY + 8
    for m in mods:
        if y + H1U > PH - 15: pages.append(cur); cur, y = [], MY + 8
        cur.append((m, y)); y += H1U + GAP
    pages.append(cur)
    with PdfPages(path) as pdf:
        for n, page in enumerate(pages):
            fig = plt.figure(figsize=(PW / 25.4, PH / 25.4))
            ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, PW); ax.set_ylim(PH, 0); ax.axis("off")
            ax.text(MX, 10, f"ocTavio 1U - gabarits 1:1 ({n+1}/{len(pages)}) - imprimer à 100 % (taille réelle, sans « ajuster à la page »)", fontsize=8, va="center")
            ax.plot([MX, MX + 100], [15, 15], color="k", lw=0.8)
            for t in (0, 50, 100): ax.plot([MX + t] * 2, [13.5, 16.5], color="k", lw=0.8)
            ax.text(MX + 102, 15, "contrôle : cette ligne doit mesurer 100 mm", fontsize=6.5, va="center")
            for m, oy in page:
                X = lambda v: MX + v; Y = lambda v: oy + v
                ax.add_patch(Rectangle((X(0), Y(0)), m["W"], H1U, fc="none", ec="k", lw=0.6))
                ax.text(X(0), Y(-2.2), f"{m['title'] or 'USB'}  -  {m['hp']} HP  -  {m['W']} x {H1U} mm" + ("  (x2)" if m["key"] == "VCA1U" else ""), fontsize=7, va="center", fontweight="bold")
                def hole(x, y, d):
                    ax.add_patch(Circle((X(x), Y(y)), d / 2, fc="none", ec="k", lw=0.4))
                    ax.plot([X(x) - d/2 - 1, X(x) + d/2 + 1], [Y(y)] * 2, color="#888", lw=0.25); ax.plot([X(x)] * 2, [Y(y) - d/2 - 1, Y(y) + d/2 + 1], color="#888", lw=0.25)
                for x, y in slots(m):
                    ax.add_patch(FancyBboxPatch((X(x) - 1.0, Y(y)), 2.0, 0.0, boxstyle="round,pad=1.6", fc="none", ec="k", lw=0.4))
                for e in m["E"]:
                    k = e[0]
                    if k in HOLE: hole(e[1], e[2], HOLE[k])
                    if k == "tog":
                        ax.add_patch(Polygon([(X(a), Y(b)) for a, b in dd_points(e[1], e[2])], fc="none", ec="k", lw=0.4))
                        ax.plot([X(e[1]) - 3.7, X(e[1]) + 3.7], [Y(e[2])] * 2, color="#888", lw=0.25); ax.plot([X(e[1])] * 2, [Y(e[2]) - 3.2, Y(e[2]) + 3.2], color="#888", lw=0.25)
                    elif k == "hole": hole(e[1], e[2], e[3])
                    elif k == "rect":
                        _, cx, cy, w, h = e; ax.add_patch(Rectangle((X(cx - w/2), Y(cy - h/2)), w, h, fc="none", ec="k", lw=0.4, hatch="////"))
                    elif k == "text": ax.text(X(e[2]), Y(e[3]), e[1], fontsize=e[4] * 2.0, color="#aaa", ha="center", va="center")
            pdf.savefig(fig); plt.close(fig)

if __name__ == "__main__":
    for m in MODS:
        d = os.path.join(ROOT, m["key"]); os.makedirs(d, exist_ok=True)
        kicad(m, d); preview([m], os.path.join(d, f"apercu-facade-{m['key'].lower()}.png"), 14.0)
    K = {m["key"]: m for m in MODS}
    row1 = [K[k] for k in ("USB", "SCOPE", "NOISE1U", "VCA1U", "VCA1U", "FX1U", "MULT1U", "OUT1U")]
    preview(row1, os.path.join(ROOT, "apercu-rangee-1U.png"), 9.0)
    preview([m for m in MODS if m["key"] == "ATT1U"], os.path.join(ROOT, "ATT1U", "apercu-facade-att1u.png"), 14.0)
    gabarits([K[k] for k in ("USB", "SCOPE", "NOISE1U", "VCA1U", "FX1U", "MULT1U", "OUT1U", "ATT1U")], os.path.join(ROOT, "gabarits-1U-1-1.pdf"))
    print("HP rangée :", sum(m["hp"] for m in row1))

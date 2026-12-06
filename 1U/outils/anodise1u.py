# Fichiers pour façades en VRAI aluminium anodisé noir (au lieu du circuit imprimé) :
#   -decoupe.dxf     contour + perçages (1:1, mm)                      -> Front Panel Express, JLC (2D)
#   .step            modèle 3D de la plaque                             -> JLC CNC / tôlerie (obligatoire)
#   -impression.pdf/.svg/.png  lettrage BLANC pour impression UV        -> option 2
#   -gravure.pdf/.svg          zones à graver au laser (alu mis à nu)   -> option 3
#   -plan.pdf        plan coté : tableau des trous + notes de fabrication
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from modules1u import MODS, H1U
from gen1u import slots, logo_pos, title_size, HOLE, TRI, LOGO, LOGO_W, STRIP, TOG_DD, dd_points
import numpy as np
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch, Rectangle, Circle, FancyBboxPatch
from matplotlib.path import Path
import ezdxf, cadquery as cq

T_ALU = 1.6                       # épaisseur (mm) : même épaisseur que les façades en circuit imprimé
SLOT = (5.2, 3.2)
R_CUT = 1.0                       # rayon des coins des découpes (fraise)
FONT = FontProperties(family="DejaVu Sans", weight="bold")
OUT = os.path.join(ROOT, "ANODISE")

# ------------------------------------------------------------------ géométrie commune
def holes(m):
    H = [("slot", x, y, SLOT[0], SLOT[1]) for x, y in slots(m)]
    for e in m["E"]:
        if e[0] in HOLE: H.append(("circle", e[1], e[2], HOLE[e[0]]))
        elif e[0] == "tog": H.append(("dd", e[1], e[2], TOG_DD[0], TOG_DD[1]))
        elif e[0] == "hole": H.append(("circle", e[1], e[2], e[3]))
        elif e[0] == "rect": H.append(("rect", e[1], e[2], e[3], e[4]))
    return H

def text_paths(t, x, y, size):
    tp = TextPath((0, 0), t, size=size / 0.73, prop=FONT)
    bb = tp.get_extents(); dx = -(bb.x0 + bb.x1) / 2
    v = tp.vertices.copy(); v[:, 0] = x + v[:, 0] + dx; v[:, 1] = y + size / 2 - v[:, 1]   # y vers le bas
    return Path(v, tp.codes)

def artwork(m):
    """Liste de (Path, kind) : 'fill' = surface pleine, ('stroke', w) = trait. Coordonnées panneau (mm, y vers le bas)."""
    A = []
    W = m["W"]
    def rect(x0, y0, x1, y1): return Path([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], [1, 2, 2, 2, 79])
    def seg(pts): return Path(pts, [1] + [2] * (len(pts) - 1))
    if m["title"]: A.append((text_paths(m["title"], W / 2, 3.0, title_size(m)), "fill"))
    for e in m["E"]:
        k = e[0]
        if k == "text": A.append((text_paths(e[1], e[2], e[3], e[4]), "fill"))
        elif k == "box":
            _, x0, y0, x1, y1 = e; A.append((seg([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]), ("stroke", 0.3)))
        elif k == "frame":
            _, cx, cy, w, h = e; A.append((seg([(cx-w/2, cy-h/2), (cx+w/2, cy-h/2), (cx+w/2, cy+h/2), (cx-w/2, cy+h/2), (cx-w/2, cy-h/2)]), ("stroke", 0.3)))
        elif k == "line": A.append((seg(list(e[1])), ("stroke", 0.25)))
        elif k == "tri":
            pts = [(e[1] + dx, e[2] + dy) for dx, dy in TRI[e[3]]]; A.append((Path(pts + [pts[0]], [1, 2, 2, 79]), "fill"))
        elif k == "pot":
            _, x, y, r1, r2 = e
            for i in range(11):
                a = math.radians(-135 + 27 * i)
                A.append((seg([(x + r1*math.sin(a), y - r1*math.cos(a)), (x + r2*math.sin(a), y - r2*math.cos(a))]), ("stroke", 0.25)))
    lp = logo_pos(m)
    if lp:
        px = LOGO_W / LOGO.shape[1]; V, C = [], []
        for r in range(LOGO.shape[0]):
            row = LOGO[r]; c = 0
            while c < len(row):
                if row[c]:
                    s = c
                    while c < len(row) and row[c]: c += 1
                    x0, y0, x1, y1 = lp[0] + s*px, lp[1] + r*px, lp[0] + c*px, lp[1] + (r+1)*px
                    V += [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]; C += [1, 2, 2, 2, 79]
                else: c += 1
        A.append((Path(V, C), "fill"))
    strips = [rect(STRIP[0], 0.3, STRIP[1], H1U - 0.3), rect(W - STRIP[1], 0.3, W - STRIP[0], H1U - 0.3)]
    return A, strips

# ------------------------------------------------------------------ DXF
def dxf(m, path):
    doc = ezdxf.new("R2010", setup=True); doc.units = ezdxf.units.MM
    msp = doc.modelspace(); doc.layers.add("DECOUPE", color=7)
    Y = lambda y: H1U - y                                       # DXF : y vers le haut
    W = m["W"]; at = {"layer": "DECOUPE"}
    msp.add_lwpolyline([(0, 0), (W, 0), (W, H1U), (0, H1U)], close=True, dxfattribs=at)
    for h in holes(m):
        if h[0] == "circle": msp.add_circle((h[1], Y(h[2])), h[3] / 2, dxfattribs=at)
        elif h[0] == "dd": msp.add_lwpolyline([(a, Y(b)) for a, b in dd_points(h[1], h[2])], close=True, dxfattribs=at)
        elif h[0] == "slot":
            _, x, y, w, hh = h; r = hh / 2; a = w / 2 - r; yy = Y(y)
            msp.add_lwpolyline([(x - a, yy - r, 0), (x + a, yy - r, 1), (x + a, yy + r, 0), (x - a, yy + r, 1)], format="xyb", close=True, dxfattribs=at)
        else:
            _, cx, cy, w, hh = h; r = R_CUT; x0, x1, y0, y1 = cx - w/2, cx + w/2, Y(cy) - hh/2, Y(cy) + hh/2
            b = math.tan(math.pi / 8)
            msp.add_lwpolyline([(x0 + r, y0, 0), (x1 - r, y0, b), (x1, y0 + r, 0), (x1, y1 - r, b), (x1 - r, y1, 0), (x0 + r, y1, b), (x0, y1 - r, 0), (x0, y0 + r, b)],
                               format="xyb", close=True, dxfattribs=at)
    doc.saveas(path)

# ------------------------------------------------------------------ STEP
def step(m, path):
    W = m["W"]
    wp = cq.Workplane("XY").box(W, H1U, T_ALU, centered=(False, False, False))
    for h in holes(m):
        x, y = h[1], H1U - h[2]
        if h[0] == "circle": cut = cq.Workplane("XY").center(x, y).circle(h[3] / 2).extrude(T_ALU)
        elif h[0] == "dd": cut = cq.Workplane("XY").polyline([(a, H1U - b) for a, b in dd_points(h[1], h[2])]).close().extrude(T_ALU)
        elif h[0] == "slot": cut = cq.Workplane("XY").center(x, y).slot2D(h[3], h[4]).extrude(T_ALU)
        else: cut = cq.Workplane("XY").center(x, y).rect(h[3], h[4]).extrude(T_ALU).edges("|Z").fillet(R_CUT)
        wp = wp.cut(cut)
    cq.exporters.export(wp, path)

# ------------------------------------------------------------------ artwork 1:1 (SVG/PDF/PNG)
def art_fig(m, mode):
    W = m["W"]; M = 0.0   # image = exactement la façade (alignement direct)
    fig = plt.figure(figsize=((W + 2*M) / 25.4, (H1U + 2*M) / 25.4))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(-M, W + M); ax.set_ylim(H1U + M, -M); ax.axis("off")
    A, strips = artwork(m)
    if mode == "impression":    # blanc sur noir (le fond noir = l'anodisation, à NE PAS imprimer)
        fig.patch.set_alpha(0); ink, strip_ink = "#ffffff", None   # seul le blanc est imprimé ; les bandes sont gravées au laser (fichier -laser-bandes)
    elif mode == "bandes":       # laser : seulement les bandes latérales (noir = graver)
        fig.patch.set_facecolor("white"); ink, strip_ink = None, "#000000"
    else:                        # gravure : noir = surface à graver
        fig.patch.set_facecolor("white"); ink, strip_ink = "#000000", "#000000"
    for p, kind in (A if ink else []):
        if kind == "fill": ax.add_patch(PathPatch(p, fc=ink, ec="none", lw=0))
        else: ax.add_patch(PathPatch(p, fc="none", ec=ink, lw=kind[1] * 72 / 25.4, capstyle="butt", joinstyle="miter"))
    for s in (strips if strip_ink else []): ax.add_patch(PathPatch(s, fc=strip_ink, ec="none"))
    return fig

# ------------------------------------------------------------------ plan coté
def plan(m, path, process):
    W = m["W"]
    fig = plt.figure(figsize=(11, 8.5)); ax = fig.add_axes([0.05, 0.45, 0.9, 0.48]); ax.set_aspect("equal")
    ax.set_xlim(-8, W + 8); ax.set_ylim(H1U + 8, -10); ax.axis("off")
    A, strips = artwork(m)
    ax.add_patch(Rectangle((0, 0), W, H1U, fc="#1a1a1a", ec="k", lw=1))
    for p, kind in A:
        ax.add_patch(PathPatch(p, fc="#cfcfcf" if kind == "fill" else "none", ec="none" if kind == "fill" else "#cfcfcf", lw=0.5))
    for s in strips: ax.add_patch(PathPatch(s, fc="#9a9a9a", ec="none"))
    H = holes(m)
    for i, h in enumerate(H):
        if h[0] == "circle": ax.add_patch(Circle((h[1], h[2]), h[3]/2, fc="white", ec="k", lw=0.6))
        elif h[0] == "dd": ax.add_patch(matplotlib.patches.Polygon(dd_points(h[1], h[2]), fc="white", ec="k", lw=0.6))
        elif h[0] == "slot": ax.add_patch(FancyBboxPatch((h[1] - (h[3]-h[4])/2, h[2]), h[3]-h[4], 0, boxstyle=f"round,pad={h[4]/2}", fc="white", ec="k", lw=0.6))
        else: ax.add_patch(Rectangle((h[1]-h[3]/2, h[2]-h[4]/2), h[3], h[4], fc="white", ec="k", lw=0.6))
        ax.text(h[1], h[2], str(i + 1), ha="center", va="center", fontsize=5, color="#c00000", fontweight="bold", zorder=9)
    # cotes hors-tout
    ax.annotate("", (0, -5), (W, -5), arrowprops=dict(arrowstyle="<->", lw=0.6)); ax.text(W/2, -6.5, f"{W:.2f}", ha="center", fontsize=8)
    ax.annotate("", (-4, 0), (-4, H1U), arrowprops=dict(arrowstyle="<->", lw=0.6)); ax.text(-5.5, H1U/2, f"{H1U:.2f}", ha="center", va="center", rotation=90, fontsize=8)
    
    rows = []
    for i, h in enumerate(H):
        if h[0] == "circle": rows.append((i + 1, f"{h[1]:.2f}", f"{h[2]:.2f}", f"Ø {h[3]:.1f}"))
        elif h[0] == "dd": rows.append((i + 1, f"{h[1]:.2f}", f"{h[2]:.2f}", f"double-D Ø{h[3]:.1f}, flats {h[4]:.1f}"))
        elif h[0] == "slot": rows.append((i + 1, f"{h[1]:.2f}", f"{h[2]:.2f}", f"slot {h[3]:.1f} x {h[4]:.1f}"))
        else: rows.append((i + 1, f"{h[1]:.2f}", f"{h[2]:.2f}", f"rect cutout {h[3]:.1f} x {h[4]:.1f} R{R_CUT:.0f}"))
    n = len(rows); cols = 2 if n > 12 else 1; per = math.ceil(n / cols)
    for c in range(cols):
        tax = fig.add_axes([0.05 + c * 0.32, 0.05, 0.3, 0.36]); tax.axis("off")
        part = rows[c*per:(c+1)*per]
        if part:
            t = tax.table(cellText=[list(map(str, r)) for r in part], colLabels=["#", "X (mm)", "Y (mm)", "Hole"], loc="upper left", cellLoc="center")
            t.auto_set_font_size(False); t.set_fontsize(7); t.scale(1, 1.15)
    notes = [f"ocTavio 1U - {m['title'] or 'USB'} ({m['hp']} HP)" + ("  - QTY 2" if m["key"] == "VCA1U" else ""),
             f"Material: aluminium 6061 (or 5052), thickness {T_ALU:.1f} mm",
             "Finish: bead blasting, then BLACK anodizing",
             "Hole tolerance: +/-0.1 mm; deburr all edges",
             ("Legend: WHITE UV printing, file '-impression.pdf' (1:1)." if process == "impression" else
              "Legend: LASER marking (remove anodizing, bare aluminium), file '-gravure.pdf' (1:1)."),
             ("Side strips (1.3 mm, left and right edges): LASER marking to remove the anodizing, file '-laser-bandes.pdf' (1:1)."
              if process == "impression" else "Side strips are included in the laser file."),
             "Artwork files are exactly the panel size: align with the panel outline.",
             "Origin (0,0) = TOP-LEFT corner, front view. X to the right, Y down."]
    nax = fig.add_axes([0.70 if cols == 2 else 0.40, 0.05, 0.28 if cols == 2 else 0.55, 0.36]); nax.axis("off")
    for i, t in enumerate(notes): nax.text(0, 1 - i * 0.11, t, fontsize=8 if i else 10, fontweight="bold" if i == 0 else "normal", va="top", wrap=True)
    fig.savefig(path); plt.close(fig)

if __name__ == "__main__":
    for m in MODS:
        base = f"octavio-1u-{m['key'].lower()}"
        d = os.path.join(OUT, m["key"]); os.makedirs(d, exist_ok=True)
        dxf(m, os.path.join(d, base + "-decoupe.dxf"))
        step(m, os.path.join(d, base + ".step"))
        for mode in ("impression", "bandes", "gravure"):
            fig = art_fig(m, mode)
            nm = "laser-bandes" if mode == "bandes" else mode
            for ext in ("pdf", "svg"): fig.savefig(os.path.join(d, f"{base}-{nm}.{ext}"), transparent=(mode == "impression"))
            if mode == "impression": fig.savefig(os.path.join(d, f"{base}-impression-1200dpi.png"), dpi=1200, transparent=True)
            plt.close(fig)
        plan(m, os.path.join(d, base + "-plan-UV.pdf"), "impression")
        plan(m, os.path.join(d, base + "-plan-LASER.pdf"), "gravure")
        print(m["key"], "ok")

# ------------------------------------------------------------------ DXF d'impression / laser (JLC n'accepte que DXF/DWG)
def _stroke_poly(p0, p1, w):
    (x0, y0), (x1, y1) = p0, p1; L = math.hypot(x1 - x0, y1 - y0) or 1e-9
    nx, ny = -(y1 - y0) / L * w / 2, (x1 - x0) / L * w / 2
    return [(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)]

def art_dxf(m, path, with_print=True, with_strips=True):
    doc = ezdxf.new("R2010", setup=True); doc.units = ezdxf.units.MM; msp = doc.modelspace()
    doc.layers.add("OUTLINE_REFERENCE_DO_NOT_PRINT", color=1)
    doc.layers.add("UV_PRINT_WHITE", color=7)
    doc.layers.add("LASER_REMOVE_ANODIZING", color=5)
    Y = lambda y: H1U - y
    W = m["W"]
    ref = {"layer": "OUTLINE_REFERENCE_DO_NOT_PRINT"}
    msp.add_lwpolyline([(0, 0), (W, 0), (W, H1U), (0, H1U)], close=True, dxfattribs=ref)
    for h in holes(m):
        if h[0] == "circle": msp.add_circle((h[1], Y(h[2])), h[3] / 2, dxfattribs=ref)
        elif h[0] == "dd": msp.add_lwpolyline([(a, Y(b)) for a, b in dd_points(h[1], h[2])], close=True, dxfattribs=ref)
        elif h[0] == "slot":
            _, x, y, w, hh = h; r = hh / 2; a = w / 2 - r; yy = Y(y)
            msp.add_lwpolyline([(x - a, yy - r, 0), (x + a, yy - r, 1), (x + a, yy + r, 0), (x - a, yy + r, 1)], format="xyb", close=True, dxfattribs=ref)
        else:
            _, cx, cy, w, hh = h; msp.add_lwpolyline([(cx-w/2, Y(cy)-hh/2), (cx+w/2, Y(cy)-hh/2), (cx+w/2, Y(cy)+hh/2), (cx-w/2, Y(cy)+hh/2)], close=True, dxfattribs=ref)
    A, strips = artwork(m)
    def hatch(polys, layer):
        hz = msp.add_hatch(color=7 if layer == "UV_PRINT_WHITE" else 5, dxfattribs={"layer": layer})
        hz.set_solid_fill(color=7 if layer == "UV_PRINT_WHITE" else 5); hz.dxf.hatch_style = 0   # normal : les contours intérieurs (trous des lettres) restent vides
        for poly in polys:
            pts = [(x, Y(y)) for x, y in poly]
            if len(pts) >= 3:
                hz.paths.add_polyline_path(pts, is_closed=True)
    if with_print:
        for p, kind in A:
            if kind == "fill":
                hatch([pl[:-1] if len(pl) > 1 and tuple(pl[0]) == tuple(pl[-1]) else pl for pl in p.to_polygons(closed_only=True)], "UV_PRINT_WHITE")
            else:
                v = p.vertices
                hatch([_stroke_poly(v[i], v[i + 1], kind[1]) for i in range(len(v) - 1)], "UV_PRINT_WHITE")
    if with_strips:
        hatch([s.vertices[:-1] for s in strips], "LASER_REMOVE_ANODIZING")
    doc.saveas(path)

if __name__ == "__main__":
    for m in MODS:
        base = f"octavio-1u-{m['key'].lower()}"; d = os.path.join(OUT, m["key"])
        art_dxf(m, os.path.join(d, base + "-impression-UV.dxf"), True, False)
        art_dxf(m, os.path.join(d, base + "-laser-bandes.dxf"), False, True)
        art_dxf(m, os.path.join(d, base + "-UV-et-laser.dxf"), True, True)

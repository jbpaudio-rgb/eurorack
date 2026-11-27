import sys, json, math
sys.path.insert(0, "/home/claude/work/vca5u"); sys.path.insert(0, "/home/claude/work/fab")
# reuse geometry from tole5u without re-running cadquery: exec the top part
src = open("tole5u.py").read().split("# ------------------------------------------------------------------ STEP")[0]
sys.argv = ["x", "out/panel/octavio-902-vca-5u-panel.kicad_pcb", "/tmp/tv"]
g = {}
exec(src, g)
W, H, T, D, RAIL, RIN, SHIFT = g["W"], g["H"], g["T"], g["D"], g["RAIL"], g["RIN"], g["SHIFT"]
holes, silk, hs = g["holes"], g["silk"], g["HOLES_SILK"]
from PIL import Image, ImageDraw
S = 16
im = Image.new("RGBA", (int(W * S), int(H * S)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
for p in silk: d.polygon([(x * S, y * S) for x, y in p], fill=(238, 238, 234, 255))
for p in hs: d.polygon([(x * S, y * S) for x, y in p], fill=(0, 0, 0, 0))
im.save("viewer/silk.png", optimize=True)
pj = json.load(open("out/panel/panel.json"))
def ppx(x): return x - SHIFT
pots = [dict(name=k, x=ppx(v[0]), y=v[1], pointer=(k == "FIXED CV")) for k, v in pj["pots"].items()]
jacks = [dict(name=k, x=ppx(v[0]), y=v[1]) for k, v in pj["jacks"].items()]
stand = [dict(x=ppx(x), y=y) for x, y in pj["standoffs"]]
pl = json.load(open("out/placement.json"))
import parts5u as M
vals = {p["ref"]: p["val"] for p in M.P}
PCB_X0 = (53.975 - 48) / 2 - SHIFT; PCB_TOP = 16.5
comps = []
for ref, v in pl.items():
    comps.append(dict(ref=ref, val=vals[ref], fp=v["fp"].split(":")[1], x=PCB_X0 + 48 - (v["X"] - 100), y=PCB_TOP + (v["Y"] - 100), rot=v["rot"]))
data = dict(W=W, H=H, T=T, D=D, RAIL=RAIL, RIN=RIN,
            holes=[[h[0], round(h[1], 3), round(h[2], 3)] + [round(a, 3) for a in h[3:]] for h in holes],
            pots=pots, jacks=jacks, standoffs=stand, pcb=dict(x0=PCB_X0, y0=PCB_TOP, w=48, h=122, z=-(T + 35)), comps=comps)
json.dump(data, open("viewer/data.json", "w"))
print(len(comps), "comps", im.size)

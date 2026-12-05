# ocTavio panel text sizes (rev dec. 2026) : readable labels. Cap height in mm.
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
FONT = FontProperties(family="DejaVu Sans", weight="bold")
MAP = {0.75: 1.6, 0.8: 1.4, 0.85: 1.9}
def width(t, s):
    if not t.strip(): return 0.0
    return TextPath((0, 0), t, size=s / 0.73, prop=FONT).get_extents().width
def make(title, panel_w):
    hp = round(panel_w / 5.08)
    avail = (hp - 3) * 5.08 - 5.2 - 4.4 if hp > 4 else panel_w - 3.0
    def fs(t, s):
        if t == title:
            st = 3.0
            while width(t, st) > avail and st > 2.0: st = round(st - 0.1, 2)
            return st
        return MAP.get(s, round(s * 2.0, 3))
    return fs

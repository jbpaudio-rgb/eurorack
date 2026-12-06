# ocTavio 1U (format Intellijel) : positions en mm depuis le coin haut-gauche de chaque façade.
# Positions relevées sur des captures d'écran (±0,3 mm) : à vérifier au pied à coulisse sur les vrais modules.
H1U = 39.65
# Largeurs réelles du tableau Doepfer A-100 (24 HP absent du tableau : 24 x 5,08 - 0,34)
DOEPFER_W = {4: 20.0, 8: 40.3, 14: 70.8, 16: 80.9, 22: 111.4, 24: 121.58, 28: 141.9}
def M(key, title, hp, logo_x=None):
    return dict(key=key, title=title, hp=hp, W=DOEPFER_W.get(hp, round(hp * 5.08 - 0.34, 2)), E=[], logo_x=logo_x)

MODS = []
def mod(*a, **k):
    m = M(*a, **k); MODS.append(m); return m

def jack(m, x, y, lab=None, ly=None, out=False):
    m["E"].append(("jack", x, y))
    if lab: m["E"].append(("text", lab, x, ly, 1.3))
    if out:
        if lab and ly < y: y0, y1 = ly - 1.4, y + 4.3
        elif lab: y0, y1 = y - 4.3, ly + 1.4
        else: y0, y1 = y - 4.3, y + 4.3
        m["E"].append(("box", x - 4.4, y0, x + 4.4, y1))
def pot(m, x, y, labs=(), ly=30.6, r1=7.3, r2=8.1):
    m["E"].append(("pot", x, y, r1, r2))
    for i, t in enumerate(labs): m["E"].append(("text", t, x, ly + 2.0 * i, 1.3))
def tog(m, x, y, top=None, bot=None):
    m["E"].append(("tog", x, y))
    if top: m["E"].append(("text", top, x, y - 4.1, 1.1))
    if bot: m["E"].append(("text", bot, x, y + 4.2, 1.1))
def led(m, x, y): m["E"].append(("led", x, y))
def text(m, t, x, y, s=1.3): m["E"].append(("text", t, x, y, s))
def line(m, *pts): m["E"].append(("line", pts))
def arrow(m, x, y, d="down"): m["E"].append(("tri", x, y, d))
def vsep(m, x, y0=6.0, y1=34.0): m["E"].append(("line", [(x, y0), (x, y1)]))

# ---------------------------------------------------------------- USB 4 HP
m = mod("USB", "", 4)
m["E"] += [("rect", 10.16, 19.7, 13.6, 6.2), ("hole", 10.16, 12.3, 3.2), ("hole", 10.16, 27.4, 3.2)]
text(m, "USB", 10.16, 32.6)

# ---------------------------------------------------------------- SCOPE 16 HP
m = mod("SCOPE", "SCOPE", 16)
for x, n in ((7.5, "1"), (19.9, "2")):
    jack(m, x, 13.6, "CH " + n, 7.8)
    jack(m, x, 25.7, "THRU", 31.6, out=True)
    arrow(m, x, 19.6)
m["E"].append(("rect", 42.6, 16.95, 23.6, 12.9))       # fenêtre de l'écran
m["E"].append(("frame", 42.6, 16.95, 25.2, 14.5))
m["E"].append(("enc", 67.8, 17.2))
line(m, (55.2, 16.95), (61.0, 16.95))

# ---------------------------------------------------------------- NOISE TOOLS 22 HP
m = mod("NOISE1U", "NOISE TOOLS", 22)
pot(m, 11.0, 19.4, ("PULSE", "RATE"), r1=6.8, r2=7.5)
led(m, 22.0, 14.7); tog(m, 27.7, 14.7, "CLOCK", "RANDOM")
jack(m, 40.6, 13.3, "PULSE", 8.0, out=True)
jack(m, 27.6, 25.7, "PINK", 31.6, out=True)
jack(m, 40.6, 25.7, "WHITE", 31.6, out=True)
vsep(m, 48.2, 6.0, 10.0); vsep(m, 48.2, 29.0, 33.4)
jack(m, 55.6, 13.3, "TRIG", 8.0); jack(m, 55.6, 25.7, "IN", 31.6)
line(m, (45.2, 13.3), (51.0, 13.3)); arrow(m, 51.0, 13.3, "right")
line(m, (45.2, 25.7), (51.0, 25.7)); arrow(m, 51.0, 25.7, "right")
led(m, 63.2, 14.7); tog(m, 68.8, 14.7, "SAMPLE", "TRACK")
jack(m, 68.6, 25.7, "HOLD", 31.6, out=True)
vsep(m, 76.1, 6.0, 10.0); vsep(m, 76.1, 29.0, 33.4)
jack(m, 83.7, 13.3, "IN", 8.0); jack(m, 83.7, 25.7, "SLEW", 31.6, out=True)
line(m, (73.2, 25.7), (76.1, 25.7), (76.1, 13.3), (79.1, 13.3)); arrow(m, 79.1, 13.3, "right")
led(m, 91.4, 14.7)
pot(m, 100.5, 19.4, ("SLEW", "TIME"), r1=6.8, r2=7.5)

# ---------------------------------------------------------------- DUAL VCA 8 HP (x2)
if True:
    m = mod("VCA1U", "DUAL VCA", 8)
    jack(m, 6.6, 14.0, "IN A", 7.7); jack(m, 6.6, 25.7, "IN B", 31.7); arrow(m, 6.6, 19.7)
    jack(m, 20.2, 14.0, "CV A", 7.7); jack(m, 20.2, 25.7, "CV B", 31.7); arrow(m, 20.2, 19.7)
    led(m, 13.5, 17.3); led(m, 13.5, 22.3)
    jack(m, 33.9, 14.0, "VCA A", 7.7, out=True); jack(m, 33.9, 25.7, "VCA B", 31.7, out=True); arrow(m, 33.9, 19.7)

# ---------------------------------------------------------------- STEREO FX 24 HP
m = mod("FX1U", "STEREO FX", 24, logo_x=97.0)
m["E"].append(("btn", 6.0, 12.2)); text(m, "TAP", 6.0, 7.9, 1.1)
led(m, 6.0, 18.7); jack(m, 6.0, 25.8, "CLK", 31.7)
pot(m, 19.4, 19.8, ("PRE-DELAY", "TIME/DIV", "RATE"), ly=30.2)
pot(m, 41.7, 19.8, ("TONE",), ly=30.2)
tog(m, 52.5, 11.6)
for t, x in (("REV", 46.6), ("DLY", 52.5), ("CHO", 58.4)): text(m, t, x, 6.0, 1.1)
line(m, (46.6, 6.9), (46.6, 7.7), (49.0, 7.7)); line(m, (58.4, 6.9), (58.4, 7.7), (56.0, 7.7))
pot(m, 63.9, 19.8, ("DECAY", "REPEATS", "DEPTH"), ly=30.2)
pot(m, 85.8, 19.8, ("MIX",), ly=30.2)
text(m, "DRY", 78.4, 28.4, 1.1); text(m, "WET", 93.2, 28.4, 1.1)
jack(m, 102.5, 13.3, "IN L", 8.0); jack(m, 102.5, 25.6, "IN R", 31.6); arrow(m, 102.5, 19.5)
jack(m, 114.5, 13.6, "OUT L", 8.0, out=True); jack(m, 114.5, 25.6, "OUT R", 31.6, out=True)

# ---------------------------------------------------------------- MULT 14 HP
m = mod("MULT1U", "MULT", 14)
jack(m, 6.7, 13.4, "IN A", 8.0); jack(m, 6.7, 25.6, "IN B", 31.6); arrow(m, 6.7, 19.5)
for y, lab, ly in ((13.4, "OUT A", 7.3), (25.6, "OUT B", 31.9)):
    for x in (20.7, 34.8, 48.9, 63.0): m["E"].append(("jack", x, y))
    line(m, (10.9, y), (16.0, y))
    m["E"].append(("box", 16.0, y - 4.4, 67.7, y + 4.4)); text(m, lab, 41.85, ly)

# ---------------------------------------------------------------- OUTPUT 8 HP  (relevé sur le dessin « Stereo Line Out 1U »)
m = mod("OUT1U", "OUTPUT", 8)
jack(m, 7.1, 13.8, "L", 8.2); jack(m, 7.1, 26.1, "R", 32.2); arrow(m, 7.1, 19.95)
led(m, 15.9, 18.3); led(m, 15.9, 22.3)          # LED 3 mm, 4,0 mm entre les centres
pot(m, 27.25, 20.2, ("L + R",), ly=31.0)

# ---------------------------------------------------------------- ATT / INV x4, 28 HP  (trous relevés sur une vraie façade de remplacement « Quadratt »)
m = mod("ATT1U", "ATT / INV", 28)
for tx, kx, n in ((9.9, 9.85, "A"), (31.8, 31.75, "B"), (53.7, 53.7, "C"), (75.9, 75.8, "D")):
    tog(m, tx, 11.15)
    text(m, "UNI", tx - 5.3, 7.2, 1.1); text(m, "-/+", tx + 5.3, 7.2, 1.1)
    line(m, (tx - 5.3, 8.2), (tx - 5.3, 9.0), (tx - 3.3, 9.0)); line(m, (tx + 5.3, 8.2), (tx + 5.3, 9.0), (tx + 3.3, 9.0))
    pot(m, kx, 22.25, (n,), ly=31.6, r1=6.9, r2=7.5)
for x in (21.0, 42.85, 64.85): vsep(m, x, 5.4, 35.2)
xs = (93.2, 107.35, 121.45, 135.55)
for x, n in zip(xs, "ABCD"):
    jack(m, x, 14.6, n, 8.3); arrow(m, x, 20.5)
    m["E"].append(("jack", x, 26.6)); m["E"].append(("box", x - 4.4, 22.2, x + 4.4, 31.0))
for a, b in zip(xs, xs[1:]): arrow(m, (a + b) / 2, 26.6, "right")
text(m, "OUT", 114.4, 32.7)

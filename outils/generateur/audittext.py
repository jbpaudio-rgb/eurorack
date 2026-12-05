import json, sys
sys.path.insert(0, '/home/claude/work')
from textsize import width
MODS = {'ad': 30.0, 'adsr': 40.3, 'cx': 151.6, 'lfo': 60.66, 'mix': 40.3, 'att': 40.3, 'nt': 50.5, 'mult': 20.02, 'stg': 151.6,
        'vcf': 50.5, 'vco': 60.66, '.': 30.0, 'sh': 40.3, 'ring': 40.3, 'rev': 50.5}
def rad(d, kind):
    if isinstance(kind, list): return None          # mounting slot handled separately
    if d < 3.0: return d / 2 + 0.2
    if d < 4.0: return 1.9                            # LED
    if d < 6.6: return 4.0                            # jack / toggle nut
    if d < 8.0: return 5.6                            # pot + knob
    return 7.0                                        # rotary switch knob
def boxes(pj):
    out = []
    for (t, x, y, s, th) in pj['PANEL_TEXT']:
        w = width(t, s)
        out.append((t, x - w / 2 - 0.15, y - s / 2 - 0.15, x + w / 2 + 0.15, y + s / 2 + 0.15))
    return out
def segbox(x1, y1, x2, y2, b):
    for k in range(401):
        x = x1 + (x2 - x1) * k / 400; y = y1 + (y2 - y1) * k / 400
        if b[1] <= x <= b[3] and b[2] <= y <= b[4]: return True
    return False
only = sys.argv[1:] or list(MODS)
for m in only:
    pj = json.load(open(f'{m}/panel.json')); W = MODS[m]
    B = boxes(pj); issues = []
    for i in range(len(B)):
        for j in range(i + 1, len(B)):
            a, b = B[i], B[j]
            if a[1] < b[3] and b[1] < a[3] and a[2] < b[4] and b[2] < a[4]: issues.append(f'texte/texte {a[0]!r} {b[0]!r}')
    for b in B:
        if b[1] < 1.6 or b[3] > W - 1.6: issues.append(f'bord {b[0]!r}')
        for h in pj['PANEL_HOLES']:
            x, y, d, k = h[0], h[1], h[2], h[3]
            if isinstance(k, list):
                if b[1] < x + 2.8 and x - 2.8 < b[3] and b[2] < y + 1.8 and y - 1.8 < b[4]: issues.append(f'vis {b[0]!r}')
                continue
            r = rad(d, k); cx = min(max(x, b[1]), b[3]); cy = min(max(y, b[2]), b[4])
            if (cx - x) ** 2 + (cy - y) ** 2 < r * r: issues.append(f'trou {b[0]!r} @({x:.1f},{y:.1f}) d{d}')
        for L in pj.get('DIV', []) + [t[:4] for t in pj.get('TICKS', [])]:
            if segbox(*L[:4], b): issues.append(f'trait {b[0]!r}'); break
    print(m, len(B), 'OK' if not issues else '')
    for s in sorted(set(issues)): print('   ', s)

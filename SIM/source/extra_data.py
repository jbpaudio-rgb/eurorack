# Added to the simulator after the original build_data.py : STEREO REVERB (layout from outils/generateur/partsstereo.py)
# and one title size (2.4 mm) on every panel. BRASS was added to the page data by its own session.
import json, re
W = '/home/claude/work/'
def silk_lines(fn):
    s = open(fn).read(); out = []
    for m in re.finditer(r'\(gr_line \(start ([\d.\-]+) ([\d.\-]+)\) \(end ([\d.\-]+) ([\d.\-]+)\) \(stroke \(width ([\d.]+)\)[^)]*\)\) \(layer "F.SilkS"\)', s):
        x1, y1, x2, y2, w = map(float, m.groups())
        out.append([round(x1 - 100, 3), round(y1 - 100, 3), round(x2 - 100, 3), round(y2 - 100, 3), w])
    return out
def panel(pj_path, kicad):
    pj = json.load(open(pj_path))
    return dict(text=[[t, round(x, 2), round(y, 2), s] for (t, x, y, s, th) in pj['PANEL_TEXT']], lines=silk_lines(kicad),
                holes=[[round(h[0], 2), round(h[1], 2), h[2], h[3]] for h in pj['PANEL_HOLES'] if h[3]], logo=[round(v, 3) for v in pj['LOGO']])
def K(id, x, y, s, v, label=''): return dict(t='knob', id=id, x=x, y=y, s=s, v=v, label=label)
def J(id, x, y, d): return dict(t='jack', id=id, x=x, y=y, d=d)
def stereoreverb():
    KX = (14.0, 38.4, 62.9, 87.3); KY = (24.0, 47.5, 71.0)
    JX = [round(10.5 + i * 13.38, 2) for i in range(7)]; JY = (93.0, 109.0)
    p = panel(W + 'stereo/panel.json', W + 'out/STEREOREVERB/panel/octavio-stereoreverb-panel.kicad_pcb')
    ctl = [K('size', KX[0], KY[0], 0.8, 0.55, 'SIZE'), K('decay', KX[1], KY[0], 0.8, 0.55, 'DECAY'), K('pre', KX[2], KY[0], 0.8, 0.25, 'PRE-DELAY'), K('mix', KX[3], KY[0], 0.8, 0.4, 'MIX'),
           K('damp', KX[0], KY[1], 0.8, 0.6, 'DAMP'), K('locut', KX[1], KY[1], 0.8, 0.15, 'LOW CUT'), K('diff', KX[2], KY[1], 0.8, 0.7, 'DIFFUSION'), K('width', KX[3], KY[1], 0.8, 0.5, 'WIDTH'),
           K('rate', KX[0], KY[2], 0.8, 0.3, 'MOD RATE'), K('depth', KX[1], KY[2], 0.8, 0.35, 'MOD DEPTH'),
           dict(t='cbutton', id='model', label='MODEL', x=KX[2], y=76.0, v=0, n=4),
           dict(t='cbutton', id='freeze', label='FREEZE', x=KX[3], y=76.0, v=0, n=2),
           dict(t='led', id='fled', x=KX[3], y=66.0)]
    for i, x in enumerate((KX[2] - 9.0, KX[2] - 3.0, KX[2] + 3.0, KX[2] + 9.0)):
        ctl.append(dict(t='pled', id='model', val=i, x=x, y=66.0, c='amber'))
    for i, jid in enumerate(['size', 'decay', 'pre', 'damp', 'locut', 'diff', 'mod']):
        ctl.append(J(jid, JX[i], JY[0], 'in'))
    for i, (jid, d) in enumerate([('mixcv', 'in'), ('freeze', 'in'), ('clock', 'in'), ('inl', 'in'), ('inr', 'in'), ('outl', 'out'), ('outr', 'out')]):
        ctl.append(J(jid, JX[i], JY[1], d))
    return dict(id='prl', name='STEREO REVERB', w=101.3, **p, ctl=ctl)
TITLE = 2.4
def titles(mods):
    for m in mods:
        c = [t for t in m['text'] if t[2] < 9]
        if c: max(c, key=lambda t: t[3])[3] = TITLE
if __name__ == '__main__':
    D = json.load(open(W + 'sim/data_base.json'))
    D['modules'] = [m for m in D['modules'] if m['id'] != 'prl']
    D['modules'].insert(len(D['modules']) - 1, stereoreverb())
    titles(D['modules'])
    if 'prl' not in D['layout'][2]: D['layout'][2].append('prl')
    # the spring reverb now feeds the STEREO REVERB, which feeds the speaker and the scope
    D['patch'] = [c for c in D['patch'] if not (c[0] == 'rev' and c[2] == 'sim')]
    D['patch'] += [['rev', 'out', 'prl', 'inl'], ['prl', 'outl', 'sim', 'audio'], ['prl', 'outl', 'sim', 'scope'], ['stg', 'gate', 'prl', 'clock']]
    D['params'].update({'rev.mix': 0.3, 'prl.mix': 0.4})
    json.dump(D, open(W + 'sim/data.json', 'w'))
    print([m['id'] for m in D['modules']], D['layout'][2])

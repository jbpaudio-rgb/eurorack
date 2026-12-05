// ocTavio Eurorack - behavioural models of our circuits, run per sample (voltages in volts).
// Several instances of each module; ports are indexed per type.
const OCT_TYPES = {
  vco: { ins: ['voct', 'fm', 'pwm', 'sync'], outs: ['sine', 'tri', 'saw', 'pulse', 'blend'] },
  mix: { ins: ['in1', 'in2', 'in3', 'in4'], outs: ['out', 'nout'] },
  vcf: { ins: ['in1', 'in2', 'contour', 'fcv', 'ecv'], outs: ['out'] },
  vca: { ins: ['in1', 'in2', 'cv1', 'cv2', 'cv3'], outs: ['outp', 'outn'] },
  ad: { ins: ['trig', 'acv', 'dcv'], outs: ['out'] },
  adsr: { ins: ['gate'], outs: ['out', 'nout'] },
  stg: { ins: ['clock', 'start', 'strobe', 'tcv', 'analog', 'sel1', 'sel2', 'sel3', 'sel4', 'sel5', 'sel6', 'sel7', 'sel8'],
         outs: ['cva', 'cvb', 'gate', 'end', 'g1', 'g2', 'g3', 'g4', 'g5', 'g6', 'g7', 'g8'] },
  cx: { ins: ['mvoct', 'mcv', 'mfm', 'indexcv', 'plock', 'pvoct', 'pcv', 'pfm', 'symcv', 'timbrecv', 'ordercv'], outs: ['tri', 'signal', 'sine', 'square', 'final'] },
  lfo: { ins: ['clock', 'reset'], outs: ['o1', 'o2', 'o3', 'o4'] },
  att: { ins: ['in1', 'in2', 'in3', 'in4'], outs: ['o1', 'o2', 'o3', 'o4'] },
  mult: { ins: ['a', 'b'], outs: ['a2', 'a3', 'a4', 'b2', 'b3', 'b4'] },
  nt: { ins: ['shin', 'trig', 'slin'], outs: ['pulse', 'white', 'pink', 'sh', 'slew'] },
  shl: { ins: ['shin', 'trig', 'lagin'], outs: ['noise', 'clock', 'sh', 'gate', 'lag'] },
  ring: { ins: ['x', 'y'], outs: ['ring', 'out'] },
  brass: { ins: ['in'], outs: ['out'] },
  rev: { ins: ['in', 'ret', 'mixcv'], outs: ['send', 'wet', 'out'] },
  prl: { ins: ['inl', 'inr', 'size', 'decay', 'pre', 'damp', 'locut', 'diff', 'mod', 'mixcv', 'freeze', 'clock'], outs: ['outl', 'outr'] },
  sim: { ins: ['audio', 'scope'], outs: ['cv', 'gate'] },
};

// STEREO REVERB : JavaScript copy of firmware/octavio_stereoreverb/stereo_reverb.h (same numbers, same topology),
// so the simulator sounds like the module. Digital 1.0 = 9.4 V at the inputs, 8.9 V at the outputs.
const PRL_MODELS = [
  { L: [241, 342, 510, 843, 3491, 4304, 7202, 4040, 3515, 10099], smin: 0.35, smax: 2.4, ki: [0.45, 0.75], kl: [0.45, 0.70], mod: [16, 60, 70], dmp: [1500, 18000], rt: [0.4, 30], early: 0, wg: 1.0 },
  { L: [229, 173, 611, 447, 1084, 2903, 7182, 1464, 4284, 6801], smin: 0.30, smax: 2.0, ki: [0.55, 0.78], kl: [0.40, 0.72], mod: [12, 26, 26], dmp: [3000, 20000], rt: [0.3, 20], early: 0, wg: 1.0 },
  { L: [107, 151, 227, 373, 1093, 1347, 2251, 1263, 1099, 3157], smin: 0.40, smax: 2.6, ki: [0.35, 0.70], kl: [0.30, 0.60], mod: [6, 18, 22], dmp: [1200, 16000], rt: [0.15, 6], early: 0.55, wg: 1.1 },
  { L: [150, 214, 319, 527, 2182, 2690, 4501, 2525, 2197, 6312], smin: 0.25, smax: 3.0, ki: [0.50, 0.70], kl: [0.625, 0.625], mod: [10, 40, 50], dmp: [1000, 16000], rt: [0.3, 25], early: 0, wg: 1.0 },
];
const PRL_EMS = [4.3, 7.9, 11.7, 17.3, 23.9, 31.1], PRL_EL = [0.80, -0.10, 0.55, 0.30, -0.35, 0.22], PRL_ER = [-0.05, 0.75, 0.25, -0.40, 0.45, 0.30];
const PRL_RATIOS = [0, 1 / 16, 1 / 8, 1 / 6, 1 / 4, 1 / 3, 1 / 2, 3 / 4, 1];
const prlClip = x => { const a = Math.abs(x); if (a <= 0.75) return x; const y = 0.75 + 0.25 * Math.tanh((a - 0.75) * 4); return x < 0 ? -y : y; };
const prlQ = x => { let v = Math.round(x * 32768); return (v > 32767 ? 32767 : v < -32768 ? -32768 : v) / 32768; };   // 16-bit storage, like the module
class StereoReverbJS {
  constructor(sr) { this.sr = sr; this.model = 0; this.pend = 0; this.fadingOut = false; this.fade = 1; this.ph = [0, 0.25]; this.lp = [0, 0]; this.hp = [0, 0];
    this.sz = -1; this.pre = 1; this.g = 0; this.send = 0; this.dry = 1; this.wet = 0; this.md = 0; this.preBuf = new Float32Array(32768); this.pw = 0; this.alloc(); }
  alloc() { const M = PRL_MODELS[this.model], sc = this.sr / 48000;
    this.lines = M.L.map((l, i) => { const mod = i === 0 ? M.mod[0] * 2 : i === 6 ? M.mod[1] * 2 : i === 9 ? M.mod[2] * 2 : 0;
      const n = Math.ceil((l * M.smax + mod * M.smax * 2) * sc) + 8; return { b: new Float32Array(n), n, w: 0 }; });
    this.preBuf.fill(0); this.pw = 0; this.lp = [0, 0]; this.hp = [0, 0]; }
  static rd(l, d) { let r = l.w - d; if (r < 0) r += l.n; return l.b[r]; }
  static rdf(l, d) { const di = d | 0, f = d - di; const a = StereoReverbJS.rd(l, di), b = StereoReverbJS.rd(l, di + 1); return a + (b - a) * f; }
  static wr(l, x) { l.b[l.w] = prlQ(x); if (++l.w >= l.n) l.w = 0; }
  static ap(l, x, len, k) { const d = StereoReverbJS.rd(l, len | 0), v = x + k * d; StereoReverbJS.wr(l, v); return d - k * v; }
  static apf(l, x, len, k) { const d = StereoReverbJS.rdf(l, len), v = x + k * d; StereoReverbJS.wr(l, v); return d - k * v; }
  readPre(d) { const N = 32768, di = d | 0, f = d - di; let r = this.pw - di; if (r < 0) r += N; let r2 = r - 1; if (r2 < 0) r2 += N; const a = this.preBuf[r], b = this.preBuf[r2]; return a + (b - a) * f; }
  // p : { size, decay, pre, damp, locut, diff, rate, depth, width, mix (0..1), freeze, clock (s, 0 = none), model }
  ctrl(p, n) {
    if (this.fadingOut && this.fade < 0.01) { this.model = this.pend; this.fadingOut = false; this.sz = -1; this.alloc(); }   // switch between blocks, like the firmware
    if (p.model !== this.model && !this.fadingOut) { this.pend = p.model; this.fadingOut = true; }
    const M = PRL_MODELS[this.model], sr = this.sr, sc = sr / 48000, c01 = x => x < 0 ? 0 : x > 1 ? 1 : x, ps = Math.pow;
    const szT = M.smin * ps(M.smax / M.smin, c01(p.size)); if (this.sz < 0) this.sz = szT;
    this.sz += 0.02 * (n / 32) * (szT - this.sz); const sz = this.sz;
    const rt = M.rt[0] * ps(M.rt[1] / M.rt[0], c01(p.decay));
    const half = (M.L[4] + M.L[5] + M.L[6] + M.L[7] + M.L[8] + M.L[9]) * 0.5 * sz;
    let g = Math.min(0.995, ps(10, -3 * half / (rt * 48000)));
    let klp = 1 - Math.exp(-2 * Math.PI * M.dmp[0] * ps(M.dmp[1] / M.dmp[0], c01(p.damp)) / sr);
    let khp = 1 - Math.exp(-2 * Math.PI * 20 * ps(50, c01(p.locut)) / sr);
    const d = c01(p.diff); this.kin = M.ki[0] + (M.ki[1] - M.ki[0]) * d; this.kl = M.kl[0] + (M.kl[1] - M.kl[0]) * d;
    let send = 1; if (p.freeze) { g = 1; klp = 1; khp = 0; send = 0; }
    this.klp = klp; this.khp = khp;
    this.linc = 0.05 * ps(100, c01(p.rate)) / sr;
    const depth = 2 * c01(p.depth) * sz;
    let ms; if (p.clock > 0) { ms = p.clock * 1000 * PRL_RATIOS[Math.floor(c01(p.pre) * 8.999)]; while (ms > 500) ms *= 0.5; } else ms = 500 * c01(p.pre) * c01(p.pre);
    this.preT = 1 + ms * 0.001 * sr;
    const mx = c01(p.mix); const dryT = Math.cos(mx * Math.PI / 2), wetT = Math.sin(mx * Math.PI / 2) * M.wg;
    this.side = 2 * c01(p.width);
    this.Ls = M.L.map((l, i) => Math.min(l * sz * sc, this.lines[i].n - 3));
    this.ers = sz * 0.001 * sr; this.M = M; this.msc = sc;
    const k = 1 / n;
    this.gi = (g - this.g) * k; this.si = (send - this.send) * k; this.di = (dryT - this.dry) * k; this.wi = (wetT - this.wet) * k; this.mi = (depth - this.md) * k;
    this.fi = ((this.fadingOut ? 0 : 1) - this.fade) * k * Math.min(1, 0.25 * n / 32);
  }
  tick(inl, inr) {
    const M = this.M, L = this.Ls, ln = this.lines, P = StereoReverbJS;
    this.g += this.gi; this.send += this.si; this.dry += this.di; this.wet += this.wi; this.md += this.mi; this.fade += this.fi;
    this.pre += 0.0005 * (this.preT - this.pre);
    this.ph[0] += this.linc; if (this.ph[0] >= 1) this.ph[0] -= 1;
    this.ph[1] += this.linc * 0.6; if (this.ph[1] >= 1) this.ph[1] -= 1;
    const l1 = Math.sin(2 * Math.PI * this.ph[0]), l2 = Math.sin(2 * Math.PI * this.ph[1]);
    const mid = (inl + inr) * 0.5 * this.send, side = (inl - inr) * 0.5 * this.send;
    this.preBuf[this.pw] = prlQ(mid);
    const pd = this.pre; let x = this.readPre(pd);
    let el = 0, er = 0;
    if (M.early > 0) { for (let t = 0; t < 6; t++) { const e = this.readPre(Math.min(32766, pd + PRL_EMS[t] * this.ers)); el += e * PRL_EL[t]; er += e * PRL_ER[t]; } el *= M.early; er *= M.early; }
    if (++this.pw >= 32768) this.pw = 0;
    const mm = this.md * this.msc;
    x *= 0.5;
    x = P.apf(ln[0], x, L[0] - 1 + M.mod[0] * mm * 0.5 * (1 + l1), this.kin);
    x = P.ap(ln[1], x, L[1], this.kin); x = P.ap(ln[2], x, L[2], this.kin); x = P.ap(ln[3], x, L[3], this.kin);
    let a = x + side * 0.5 + this.g * P.rdf(ln[9], L[9] + M.mod[2] * mm * l2);
    a = prlClip(a); this.lp[0] += this.klp * (a - this.lp[0]); a = this.lp[0]; this.hp[0] += this.khp * (a - this.hp[0]); a -= this.hp[0];
    a = P.ap(ln[4], a, L[4], -this.kl); a = P.ap(ln[5], a, L[5], this.kl); P.wr(ln[6], a);
    let b = x - side * 0.5 + this.g * P.rdf(ln[6], L[6] + M.mod[1] * mm * l1);
    b = prlClip(b); this.lp[1] += this.klp * (b - this.lp[1]); b = this.lp[1]; this.hp[1] += this.khp * (b - this.hp[1]); b -= this.hp[1];
    b = P.ap(ln[7], b, L[7], this.kl); b = P.ap(ln[8], b, L[8], -this.kl); P.wr(ln[9], b);
    const wl = a + el, wr = b + er, wm = (wl + wr) * 0.5, ws = (wl - wr) * 0.5 * this.side, wg = this.wet * this.fade * 1.6;
    this.ol = prlClip(inl * this.dry + (wm + ws) * wg); this.or = prlClip(inr * this.dry + (wm - ws) * wg);
    if (this.fade < 0) { this.fade = 0; this.fi = 0; }
  }
}
const BRASS_G = 40;
class OctavioEngine {
  constructor(sr) {
    this.sr = sr; this.P = {}; this.mods = new Map(); this.list = []; this.cabs = []; this.rawCab = [];
    this.held = []; this.key = null; this.cnt = 0; this.seed = 1;
  }
  msg(d) {
    if (d.t === 'p') { this.P[d.k] = d.v; }
    else if (d.t === 'cables') { this.rawCab = d.list; this.resolve(); }
    else if (d.t === 'state') {
      if (d.params) this.P = Object.assign({}, d.params);
      if (d.mods) this.setMods(d.mods);
      if (d.cables) this.rawCab = d.cables;
      this.resolve();
    } else if (d.t === 'note') {
      const i = this.held.indexOf(d.n); if (i >= 0) this.held.splice(i, 1);
      if (d.on) this.held.push(d.n);
      this.key = this.held.length ? this.held[this.held.length - 1] : null;
    }
  }
  setMods(list) {
    const nm = new Map();
    for (const { id, type } of list) {
      let m = this.mods.get(id);
      if (!m || m.type !== type) {
        const T = OCT_TYPES[type];
        m = { id, type, i: new Float64Array(T.ins.length), o: new Float64Array(T.outs.length), pat: new Uint8Array(T.ins.length), s: {} };
        this.init(m);
      }
      nm.set(id, m);
    }
    this.mods = nm; this.list = [...nm.values()];
  }
  init(m) {
    const s = m.s;
    if (m.type === 'vco') { s.ph = Math.random(); s.syncHi = false; }
    else if (m.type === 'vcf') { s.y1 = s.y2 = s.y3 = s.y4 = s.hp = s.hpx = 0; }
    else if (m.type === 'ad') { s.env = 0; s.latch = 0; s.trHi = false; s.ledMax = 0; }
    else if (m.type === 'cx') { s.pm = Math.random(); s.pc = Math.random(); s.plPrev = 0; }
    else if (m.type === 'stg') { s.stage = 0; s.pos = 0; s.run = true; s.held = false; s.pA = 0; s.pB = 0; s.inHi = new Array(13).fill(false); s.lastClk = -1; s.per = 0.5 * this.sr; s.n = 0; s.endUntil = 0; s.btn = 0; }
    else if (m.type === 'att') { s.led = [0, 0, 0, 0]; }
    else if (m.type === 'nt') { s.tri = 0; s.sq = 1; s.bit = 1; s.b = [0, 0, 0, 0, 0, 0, 0]; s.th = false; s.hold = 0; s.sl = 0; s.lp = 0; s.lsh = 0; s.lsl = 0; s.g2 = null; }
    else if (m.type === 'lfo') { s.ph = [0, 0, 0, 0]; s.y1 = [0, 0, 0, 0]; s.y2 = [0, 0, 0, 0]; s.led = [0, 0, 0, 0]; s.ledc = 0; s.t = 0; s.n = 0; s.last = -1; s.per = 0; s.ch = false; s.rh = false; }
    else if (m.type === 'adsr') { s.env = 0; s.att = 0; s.g = false; s.ledMax = 0; }
    else if (m.type === 'shl') { s.tri = 0; s.sq = 1; s.th = false; s.hold = 0; s.lag = 0; s.lc = 0; s.ll = 0; s.g2 = null; }
    else if (m.type === 'ring') { s.led = 0; }
    else if (m.type === 'brass') { s.lp = 0; s.hp = 0; s.tl = 0; s.c1 = 0; s.c2 = 0; s.dc = 0; }
    else if (m.type === 'rev') { // spring tank : 3 springs = delay line + dispersion allpass chain + damping, inside a feedback loop
      const sr = this.sr; s.sp = [0.0371, 0.0433, 0.0517].map((d, k) => ({ buf: new Float32Array(Math.ceil(d * sr) + 2), w: 0, len: Math.round(d * sr), ap: new Float32Array(24), lp: 0, mod: k * 2.1 }));
      s.hp = 0; s.hpx = 0; s.lpIn = 0; s.tone = 0; s.pk = 0; s.t = 0; }
    else if (m.type === 'prl') { s.r = new StereoReverbJS(this.sr); s.clkHi = false; s.last = -1; s.per = 0; s.t = 0; s.fz = 0; }
    else if (m.type === 'sim') { s.seqPh = 0; s.step = 0; s.lastCv = 0; s.scope = new Float32Array(2048); }
  }
  resolve() {
    this.cabs = [];
    for (const m of this.mods.values()) m.pat.fill(0);
    for (const [a, b] of this.rawCab) {
      const [am, ap] = a.split('.'), [bm, bp] = b.split('.');
      const A = this.mods.get(am), B = this.mods.get(bm);
      if (!A || !B) continue;
      const oi = OCT_TYPES[A.type].outs.indexOf(ap), ii = OCT_TYPES[B.type].ins.indexOf(bp);
      if (oi >= 0 && ii >= 0) { this.cabs.push([A.o, oi, B.i, ii]); B.pat[ii] = 1; }
    }
  }
  render(L, R, n) {
    const sr = this.sr, P = this.P, tanh = Math.tanh;
    const cl = (x, a, b) => x < a ? a : (x > b ? b : x);
    const blep = (t, dt) => { if (t < dt) { t /= dt; return t + t - t * t - 1; } if (t > 1 - dt) { t = (t - 1) / dt; return t * t + t + t + 1; } return 0; };
    const potLoad = a => { const par = a / (a + 1 + 1e-9); return par / (1 - a + par + 1e-12); };
    const SEQ = [0, 12, 0, 7, 3, 0, 10, 7, 0, 12, 3, 5, 7, 0, 15, 10];
    const g2 = 1 / (2 * sr);
    const K = this.list.map(m => {
      const p = k => { const v = P[m.id + '.' + k]; return v === undefined ? 0 : v; }, t = m.type;
      if (t === 'vco') { const b = p('blend'), rg = P[m.id + '.range']; return { r: [-7, -2, -1, 0, 1, 2][rg === undefined ? 3 : rg], f: p('fine') - 0.5, w: p('width'), fm: p('fm'), pwm: p('pwm'), c1: cl(3 * b, 0, 1), c2: cl(3 * b - 1, 0, 1), c3: cl(3 * b - 2, 0, 1) }; }
      if (t === 'mix') { const mm = p('master'), Rf = 10 + 100 * mm; return { l: [1, 2, 3, 4].map(k => potLoad(p('l' + k))), G: Rf / 10, slope: 4.7 / (Rf + 4.7) }; }
      if (t === 'vcf') { const md = p('mode'); return { a: md < 0.5 ? 1 - 2 * md : 0, c: md > 0.5 ? 2 * md - 1 : 0, fr: p('freq'), e: p('emph'), co: p('contour'), fc: p('fcv'), ec: p('ecv') }; }
      if (t === 'vca') return { cv: p('cvlevel'), r: p('response'), fx: p('fixed') };
      if (t === 'stg') { const g = (k, d) => { const v = P[m.id + '.' + k]; return v === undefined ? d : v; };
        const A = [], B = [], T = [], SL = [];
        for (let i = 1; i <= 8; i++) { A.push(g('a' + i, 0)); B.push(g('b' + i, 0)); T.push(g('t' + i, .5)); SL.push(g('sl' + i, 0)); }
        return { A, B, T, SL, time: g('time', .4), tatt: g('tcvatt', .5) * 2 - 1, an: g('analogk', 0), end: g('end', 7), mode: g('mode', 0), sb: g('startbtn', 0) }; }
      if (t === 'cx') { const g = (k, d) => { const v = P[m.id + '.' + k]; return v === undefined ? d : v; };
        return { mf: (g('mfreq', .35) - .5) * 8 + (g('mfine', .5) - .5) * 1.16 + (g('range', 0) ? -7 : 0), mcv: g('mcv', .5) * 2 - 1, mfm: g('mfm', 0), mw: g('mwave', 0),
                 ix: g('index', .65) * 2 - 1, am: !g('ampl', 1), pm: !g('pitch', 0), tm: !g('timbresw', 1), pl: g('plock', 0),
                 pf: (g('pfreq', .45) - .5) * 8 + (g('pfine', .5) - .5) * 1.16, pcv: g('pcv', .5) * 2 - 1, pfm: g('pfm', 0),
                 tb: g('timbre', .3) * 10, tcv: g('tcv', 0), sy: g('sym', .5) * 10, or: g('order', 0) * 10 }; }
      if (t === 'att') { const g = (q, d) => { const v = P[m.id + '.' + q]; return v === undefined ? d : v; };
        return { G: [1, 2, 3, 4].map(i => { const a = g('a' + i, .75); return g('s' + i, 0) === 0 ? 2 * a - 1 : a; }) }; }
      if (t === 'nt') { const g = (q, d) => { const v = P[m.id + '.' + q]; return v === undefined ? d : v; };
        const A = x => (Math.pow(10, 2 * x) - 1) / 99;
        return { f: 106 * (A(g('rate', .55)) + 0.0045), rnd: g('mode', 0) === 1, th: g('shmode', 0) === 1, slr: 11 / ((1e3 + 1e6 * A(g('slew', .3))) * 1e-6) / sr }; }
      if (t === 'lfo') { const g = (q, d) => { const v = P[m.id + '.' + q]; return v === undefined ? d : v; };
        return { F: [1, 2, 3, 4].map(i => g('f' + i, .4)), W: [1, 2, 3, 4].map(i => g('w' + i, 0)), C: [1, 2, 3, 4].map(i => g('s' + i, 1) === 0), a: 1 - Math.exp(-2 * Math.PI * 159 / sr) }; }
      if (t === 'adsr') { // RC through switch (~320 ohm) + 1M log pot into 10 uF X7R (~6 uF at 10 V)
        const tc = x => { const R = 320 + 1e6 * (Math.pow(100, x) - 1) / 99; return 1 - Math.exp(-1 / (sr * R * 6e-6)); };
        return { ka: tc(p('attack')), kd: tc(p('decay')), kr: tc(p('release')), S: 10 * p('sustain') }; }
      if (t === 'ad') return { a: p('attack'), d: p('decay'), acv: p('acv'), dcv: p('dcv'), cyc: p('cycle') };
      if (t === 'shl') { const g = (q, d) => { const v = P[m.id + '.' + q]; return v === undefined ? d : v; };
        const A = x => (Math.pow(10, 2 * x) - 1) / 99, C = 2.2e-6;
        return { f: 106 * (A(g('rate', .5)) + 0.0045), th: g('shmode', 0) === 1, kr: 1 / ((1e3 + 1e6 * A(g('rise', .3))) * C * sr), kf: 1 / ((1e3 + 1e6 * A(g('fall', .3))) * C * sr) }; }
      if (t === 'ring') { const g = (q, d) => { const v = P[m.id + '.' + q]; return v === undefined ? d : v; };
        return { x: g('xl', .7), y: g('yl', .7), mx: g('mix', 1) }; }
      if (t === 'brass') { const g = (q, d) => { const v = P[m.id + '.' + q]; return v === undefined ? d : v; };
        const A = x => (Math.pow(10, 2 * x) - 1) / 99, f0 = g('mode', 1) === 1 ? 4980 : 720, G = Math.tan(Math.PI * f0 / sr), kq = 1 / 2.5;
        const a1 = 1 / (1 + G * (G + kq)), a2 = G * a1;
        return { gin: g('inp', .7) / 19, sens: g('drive', .5), bg: A(g('bass', .5)), rg: A(g('brass', .7)), hi: g('harm', 1) === 0,
                 c7: 1 - Math.exp(-2 * Math.PI * 282 / sr), th: 1 - Math.exp(-2 * Math.PI * 80 / sr), tl: 1 - Math.exp(-2 * Math.PI * 5000 / sr),
                 kdc: 1 - Math.exp(-2 * Math.PI * 8 / sr), a1, a2, a3: G * a2, kq }; }
      if (t === 'rev') { const g = (q, d) => { const v = P[m.id + '.' + q]; return v === undefined ? d : v; };
        const A = x => (Math.pow(10, 2 * x) - 1) / 99, fc = 1500 + 9000 * g('tone', .5) * g('tone', .5);
        return { gd: (4.7 + 100 * A(g('drive', .5))) / 22, kt: 1 - Math.exp(-2 * Math.PI * fc / sr), mw: (2 * g('mix', .35) - 1) * 12, cva: g('cv', 0),
                 kd: 1 - Math.exp(-2 * Math.PI * 4200 / sr), kh: Math.exp(-2 * Math.PI * 120 / sr), ki: 1 - Math.exp(-2 * Math.PI * 5000 / sr) }; }
      if (t === 'prl') { const g = (q, d) => { const v = P[m.id + '.' + q]; return v === undefined ? d : v; };
        return { k: ['size', 'decay', 'pre', 'damp', 'locut', 'diff', 'depth', 'mix'].map((q, i) => g(q, [.5, .5, .2, .6, .1, .7, .3, .5][i])), rate: g('rate', .3), width: g('width', .5), model: g('model', 0), fb: g('freeze', 0) }; }
      if (t === 'sim') { const bpm = 50 + 190 * p('tempo'), on = P[m.id + '.seq']; return { on: on === undefined ? 1 : on, v: p('volume'), step: 60 / bpm / 2 }; }
      return {};
    });
    const list = this.list, nm = list.length, cabs = this.cabs, nc = cabs.length;
    for (let i = 0; i < n; i++) {
      for (let j = 0; j < nm; j++) list[j].i.fill(0);
      for (let c = 0; c < nc; c++) { const q = cabs[c]; q[2][q[3]] += q[0][q[1]]; }
      let spk = 0;
      for (let j = 0; j < nm; j++) {
        const m = list[j], I = m.i, O = m.o, s = m.s, k = K[j];
        switch (m.type) {
          case 'vco': { // 921 core : expo -> saw reset, tri, sine shaper, pulse, blend
            let fr = 261.63 * Math.pow(2, k.r + k.f + I[0] + I[1] * k.fm); fr = cl(fr, 0.02, 20000);
            const dt = fr / sr;
            if (I[3] > 1 && !s.syncHi) { s.ph = 0; s.syncHi = true; } else if (I[3] < 0.5) s.syncHi = false;
            s.ph += dt; if (s.ph >= 1) s.ph -= 1;
            const ph = s.ph, saw = (2 * ph - 1 - blep(ph, dt)) * 5, tri = (2 * Math.abs(2 * ph - 1) - 1) * 5;
            const sine = 5 * tanh(1.55 * tri / 5) / tanh(1.55);
            const duty = cl(0.05 + 0.9 * k.w + I[2] * k.pwm * 0.09, 0.02, 0.98);
            let pul = ph < duty ? 1 : -1; pul += blep(ph, dt); pul -= blep((ph + 1 - duty) % 1, dt); pul *= 5;
            O[0] = sine; O[1] = tri; O[2] = saw; O[3] = pul;
            O[4] = sine + k.c1 * (tri - sine) + k.c2 * (saw - tri) + k.c3 * (pul - saw);
            break;
          }
          case 'mix': { // CP3 summer + MASTER GAIN, zener soft knee, rails
            const x = I[0] * k.l[0] + I[1] * k.l[1] + I[2] * k.l[2] + I[3] * k.l[3];
            const lin = k.G * x, ax = Math.abs(lin), z = (ax - 5.8) / 0.3, sp = z > 30 ? z * 0.3 : 0.3 * Math.log(1 + Math.exp(z));
            let y = ax - (1 - k.slope) * sp; y = y / Math.pow(1 + Math.pow(y / 10.5, 8), 0.125);
            O[0] = lin < 0 ? -y : y; O[1] = -O[0];
            break;
          }
          case 'vcf': { // 4-pole ladder, taps y0/y1/y2/y4, LP->BP->HP morph
            let fc = 20 * Math.pow(2, 10 * k.fr + I[3] * k.fc + I[2] * k.co * 0.6); fc = cl(fc, 5, Math.min(20000, 0.45 * sr));
            const g = 1 - Math.exp(-2 * Math.PI * fc * g2), kk = 4.3 * cl(k.e + I[4] * k.ec * 0.1, 0, 1.15);
            this.seed = (this.seed * 16807) % 2147483647;
            const xin = (I[0] + I[1]) * 0.18 + (this.seed / 2147483647 - 0.5) * 1e-4;
            let u = 0;
            for (let o = 0; o < 2; o++) {
              u = tanh(xin - kk * s.y4);
              const t1 = tanh(s.y1), t2 = tanh(s.y2), t3 = tanh(s.y3);
              s.y1 += g * (u - t1); s.y2 += g * (t1 - t2); s.y3 += g * (t2 - t3); s.y4 += g * (t3 - tanh(s.y4));
            }
            const q1 = tanh(s.y1), q2 = tanh(s.y2); // taps after the stage tanh: exact cancellation at low freq, like the real ladder
            const LP = s.y4, BP = 2 * q1 - 2 * q2, HP = u - 2 * q1 + q2;
            const fo = -(BP + k.a * (LP - BP) + k.c * (HP - BP)) / 0.18;
            s.hp = 0.9993 * (s.hp + fo - s.hpx); s.hpx = fo; O[0] = s.hp;
            break;
          }
          case 'vca': { // 902 : diff pair, LIN/EXP blend, soft clip
            const Vc = Math.max(0, 6 * k.fx + k.cv * (I[2] + I[3] + I[4]));
            let ga = (1 - k.r) * Vc / 3 + k.r * 2 * Math.pow(10, 13 * (Vc - 6) / 20);
            if (ga > 2) ga = 2 + 0.6 * tanh((ga - 2) / 0.6);
            let ya = ga * 12.6 * tanh((I[0] - I[1]) / 12.6); ya = 9 * tanh(ya / 9);
            O[0] = ya; O[1] = -ya;
            break;
          }
          case 'ad': { // OTA slew core, expo times, latch, cycle
            if (I[0] > 1 && !s.trHi) { s.trHi = true; s.latch = 1; } else if (I[0] < 0.5) s.trHi = false;
            if (k.cyc && !s.latch && s.env < 0.2) s.latch = 1;
            if (s.latch) {
              const Ta = cl(0.0008 * Math.pow(10, 4 * k.a) * Math.pow(100, I[1] * k.acv / 5), 0.0002, 60);
              s.env += (9.3 / Ta) / sr * tanh((11 - s.env) / 1.5) / tanh(11 / 1.5);
              if (s.env >= 9.3) s.latch = 0;
            } else {
              const Td = cl(0.0008 * Math.pow(10, 4 * k.d) * Math.pow(100, I[2] * k.dcv / 5), 0.0002, 60);
              s.env -= (9.3 / Td) / sr * tanh(s.env / 1.5) / tanh(9.3 / 1.5);
              if (s.env < 0) s.env = 0;
            }
            O[0] = s.env; if (s.env > s.ledMax) s.ledMax = s.env;
            break;
          }
          case 'att': { // 4 attenuverters : pot between +IN and -IN (INV) or ground (ATT), +5 V normal
            for (let c = 0; c < 4; c++) { const x = m.pat[c] ? I[c] : 5, y = cl(x * k.G[c], -11, 11); O[c] = y; const a = Math.abs(y) / 5; if (a > s.led[c]) s.led[c] = a; }
            break;
          }
          case 'mult': { O[0] = O[1] = O[2] = I[0]; O[3] = O[4] = O[5] = I[1]; break; }
          case 'nt': { // NOISE TOOLS : avalanche noise, pinking filter, tri/square clock + CD4013 random gate, JFET S&H, linear slew
            let wn; if (s.g2 !== null) { wn = s.g2; s.g2 = null; } else {
              let u, v, q; do { this.seed = (this.seed * 16807) % 2147483647; u = this.seed / 1073741823.5 - 1; this.seed = (this.seed * 16807) % 2147483647; v = this.seed / 1073741823.5 - 1; q = u * u + v * v; } while (q >= 1 || q === 0);
              const r = Math.sqrt(-2 * Math.log(q) / q); wn = u * r; s.g2 = v * r; }
            const W = cl(1.7 * wn, -5.5, 5.5), b = s.b;   // 10 V peak to peak
            b[0] = 0.99886 * b[0] + W * 0.0555179; b[1] = 0.99332 * b[1] + W * 0.0750759; b[2] = 0.96900 * b[2] + W * 0.1538520;
            b[3] = 0.86650 * b[3] + W * 0.3104856; b[4] = 0.55000 * b[4] + W * 0.5329522; b[5] = -0.7616 * b[5] - W * 0.0168980;
            const pk = (b[0] + b[1] + b[2] + b[3] + b[4] + b[5] + b[6] + W * 0.5362) * 0.24; b[6] = W * 0.115926;
            s.tri -= s.sq * 4 * 5.5 * k.f / sr;                     // triangle +/-5.5 V, square flips at the peaks
            if (s.tri <= -5.5 && s.sq > 0) { s.sq = -1; } else if (s.tri >= 5.5 && s.sq < 0) { s.sq = 1; s.bit = W > 0 ? 1 : 0; }
            const clkHi = s.sq > 0, pulse = (clkHi && (!k.rnd || s.bit)) ? 10.5 : 0;
            const trig = m.pat[1] ? I[1] : pulse, hi = trig > 1.57, shin = m.pat[0] ? I[0] : W;
            if (k.th ? hi : (hi && !s.th)) s.hold = cl(shin, -11, 11);
            s.th = hi;
            const sin_ = m.pat[2] ? I[2] : s.hold, d = sin_ - s.sl;
            s.sl += d > k.slr ? k.slr : d < -k.slr ? -k.slr : d;
            O[0] = pulse; O[1] = W; O[2] = pk; O[3] = s.hold; O[4] = s.sl;
            if (pulse > s.lp) s.lp = pulse; if (s.hold > s.lsh) s.lsh = s.hold; if (s.sl > s.lsl) s.lsl = s.sl;
            break;
          }
          case 'lfo': { // same logic as the RP2040 firmware (octavio_quadlfo.ino), PWM + 2 RC poles at 159 Hz
            s.t++;
            const ch = I[0] > 1.5 ? true : I[0] < 0.8 ? false : s.ch;
            if (ch && !s.ch) { if (s.last >= 0 && s.t - s.last > 0.002 * sr) s.per = s.t - s.last; s.last = s.t; s.n++; s.ledc = s.t + 0.03 * sr; }
            s.ch = ch;
            const rh = I[1] > 1.5 ? true : I[1] < 0.8 ? false : s.rh;
            if (rh && !s.rh) { s.n = 0; s.last = s.t; s.ph = [0, 0, 0, 0]; }
            s.rh = rh;
            const frac = s.per ? cl((s.t - s.last) / s.per, 0, 1) : 0, cpos = (s.n % 48) + frac;
            const RAT = [1 / 16, 1 / 8, 1 / 4, 1 / 3, 1 / 2, 1, 2, 3, 4, 8, 16];
            for (let c = 0; c < 4; c++) {
              const x2 = Math.min(2, Math.max(0, k.W[c] * 2));
              let p;
              if (k.C[c] && s.per) { const x = cpos * RAT[Math.round(k.F[c] * 10)]; p = x - Math.floor(x); s.ph[c] = p; }
              else { s.ph[c] += 0.02 * Math.pow(2, k.F[c] * 10.3) / sr; if (s.ph[c] >= 1) s.ph[c] -= Math.floor(s.ph[c]); p = s.ph[c]; }
              const sn = Math.sin(2 * Math.PI * p), sw = 2 * p - 1, sq = p < 0.5 ? 1 : -1, v = x2 < 1 ? sn + x2 * (sw - sn) : sw + (x2 - 1) * (sq - sw);
              s.y1[c] += k.a * (v - s.y1[c]); s.y2[c] += k.a * (s.y1[c] - s.y2[c]);
              O[c] = 4.9 * s.y2[c];
              const b = 0.5 * (v + 1); s.led[c] = b * b;
            }
            break;
          }
          case 'stg': { // same logic as the RP2040 firmware (octavio_stages.ino)
            const enter = n => { s.pA = k.A[s.stage]; s.pB = k.B[s.stage]; s.stage = n; s.pos = 0; };
            const endSeq = () => { s.endUntil = s.n + 0.005 * sr; if (k.mode === 0) enter(0); else { s.run = false; s.pos = 1; } };
            const startEv = up => { if (up) { s.held = true; if (k.mode === 0) s.run = !s.run; else { enter(0); s.run = true; } } else s.held = false; };
            const aStage = Math.round(cl(k.an + I[4] / 8, 0, 1) * 7);
            s.n++;
            let clk = false;
            for (let q = 0; q < 13; q++) {
              const hi = s.inHi[q] ? I[q] > 0.8 : I[q] > 1.5;
              if (hi !== s.inHi[q]) {
                s.inHi[q] = hi;
                if (q === 0 && hi) { if (s.lastClk >= 0) s.per = s.n - s.lastClk; s.lastClk = s.n; clk = true; }
                else if (q === 1) startEv(hi);
                else if (q === 2 && hi) { enter(aStage); if (k.mode !== 0) s.run = true; }
                else if (q >= 5 && hi) { enter(q - 5); if (k.mode !== 0) s.run = true; }
              }
            }
            if (k.sb !== s.btn) { s.btn = k.sb; startEv(!!k.sb); }
            const ext = s.lastClk >= 0 && s.n - s.lastClk < 3 * sr;
            const hold = k.mode === 2 && s.held && s.stage === aStage && s.run;
            if (s.run) {
              if (ext) { s.pos = Math.min(1, s.pos + 1 / s.per); if (clk && !hold) { if (s.stage === k.end) endSeq(); else enter((s.stage + 1) & 7); } }
              else {
                const tg = 0.01 * Math.pow(1000, k.time) * Math.pow(2, -k.tatt * I[3]);
                const dur = cl(tg * Math.pow(4, k.T[s.stage] * 2 - 1), 0.001, 60);
                s.pos += 1 / (dur * sr);
                if (s.pos >= 1) { if (hold) s.pos = 1; else if (s.stage === k.end) endSeq(); else enter((s.stage + 1) & 7); }
              }
            }
            const st = s.stage, p = Math.min(1, s.pos);
            let a = k.A[st], b = k.B[st];
            if (k.SL[st]) { a = s.pA + (a - s.pA) * p; b = s.pB + (b - s.pB) * p; }
            O[0] = a * 8; O[1] = b * 8;
            const nx = st === k.end ? (k.mode === 0 ? 0 : st) : (st + 1) & 7, act = s.run || hold;
            O[2] = act && (s.pos < .5 || k.SL[nx] || hold) ? 10 : 0;
            O[3] = s.n < s.endUntil ? 10 : 0;
            for (let q = 0; q < 8; q++) O[4 + q] = act && q === st ? 10 : 0;
            break;
          }
          case 'cx': { // after the Buchla 259 : modulation osc, MOD INDEX -> AMPL / PITCH / TIMBRE, principal osc, HARMONICS (fold, saw, M, ORDER)
            let f = cl(440 * Math.pow(2, k.mf + I[0] + k.mcv * I[1] + k.mfm * I[2]), 0.01, 18000), dt = f / sr;
            s.pm += dt; if (s.pm >= 1) s.pm -= 1;
            let ph = s.pm;
            const msaw = (2 * ph - 1 - blep(ph, dt)) * 5, mtri = (2 * Math.abs(2 * ph - 1) - 1) * 5;
            let msq = ph < .5 ? 1 : -1; msq += blep(ph, dt); msq -= blep((ph + .5) % 1, dt); msq *= 5;
            const mw = k.mw === 0 ? mtri : k.mw === 1 ? msq : msaw;
            const MIN = -(k.ix * mw + cl(I[3], 0, 10) / 10 * mw);
            f = cl(440 * Math.pow(2, k.pf + I[5] + k.pcv * I[6] + k.pfm * I[7] + (k.pm ? MIN / 2 : 0)), 0.01, 18000); dt = f / sr;
            s.pc += dt;
            const plv = I[4] * k.pl;                                   // PHASE LOCK : injection into the reset threshold
            if (k.pl > 0 && plv > 0.5 && s.plPrev <= 0.5 && s.pc > 1 - 0.35 * k.pl) s.pc = 1;
            s.plPrev = plv;
            if (s.pc >= 1) s.pc -= 1;
            ph = s.pc;
            const tri = (2 * Math.abs(2 * ph - 1) - 1) * 5, S = 5 * tanh(1.55 * tri / 5) / tanh(1.55);
            const saw = (2 * ph - 1 - blep(ph, dt)) * 5;
            let sq = ph < .5 ? 1 : -1; sq += blep(ph, dt); sq -= blep((ph + .5) % 1, dt); sq *= 5;
            const dz = (v, T) => v > T ? v - T : v < -T ? v + T : 0;
            const tbv = cl(k.tb + k.tcv * I[9] + (k.tm ? MIN : 0), 0, 10.5), syv = cl(k.sy + I[8], 0, 10.5), orv = cl(k.or + I[10], 0, 10.5);
            const x = cl(-(S / 2) * (1 + 3 * tbv / 10) - (2.5 - syv / 2), -10.5, 10.5);
            const F = -2 * (x - 2 * dz(x, 2.6) + 2 * dz(x, 7.8));
            const xm = -0.7 * S, M = 2 * (xm - 2 * dz(xm, 2.5));
            const X = saw + syv / 10 * (M - saw), Y = S + tbv / 10 * (X - S), Z = F + orv / 10 * (Y - F);
            const amv = cl(4.93 - (k.am ? MIN : 0), 0, 10.5);
            O[0] = mtri; O[1] = mw; O[2] = S; O[3] = sq; O[4] = Z * amv / 4.93;
            break;
          }
          case 'adsr': { // Moog 911-style : attack toward +12 V until 10 V, decay toward SUSTAIN, release toward 0
            const gi = I[0];
            if (!s.g && gi > 3.1) { s.g = true; s.att = 1; } else if (s.g && gi < 2.6) { s.g = false; s.att = 0; }
            if (s.att) { s.env += (12 - s.env) * k.ka; if (s.env >= 10) { s.env = 10; s.att = 0; } }
            else if (s.g) s.env += (k.S - s.env) * k.kd;
            else s.env -= s.env * k.kr;
            O[0] = s.env; O[1] = -s.env; if (s.env > s.ledMax) s.ledMax = s.env;
            break;
          }
          case 'shl': { // S&H / LAG : avalanche noise, tri/square clock, JFET S&H / T&H, random gate, comparator-driven lag
            let wn; if (s.g2 !== null) { wn = s.g2; s.g2 = null; } else {
              let u, v, q; do { this.seed = (this.seed * 16807) % 2147483647; u = this.seed / 1073741823.5 - 1; this.seed = (this.seed * 16807) % 2147483647; v = this.seed / 1073741823.5 - 1; q = u * u + v * v; } while (q >= 1 || q === 0);
              const r = Math.sqrt(-2 * Math.log(q) / q); wn = u * r; s.g2 = v * r; }
            const W = cl(1.7 * wn, -5.5, 5.5);
            s.tri -= s.sq * 4 * 5.5 * k.f / sr;
            if (s.tri <= -5.5 && s.sq > 0) s.sq = -1; else if (s.tri >= 5.5 && s.sq < 0) s.sq = 1;
            const clk = s.sq > 0 ? 11 : 0;
            const trig = m.pat[1] ? I[1] : clk, hi = trig > 1.57, shin = m.pat[0] ? I[0] : W;
            if (k.th ? hi : (hi && !s.th)) s.hold = cl(shin, -11, 11);
            s.th = hi;
            const tgt = m.pat[2] ? I[2] : s.hold;
            if (tgt > s.lag) { s.lag += (10.4 - s.lag) * k.kr; if (s.lag > tgt) s.lag = tgt; }
            else { s.lag += (-10.4 - s.lag) * k.kf; if (s.lag < tgt) s.lag = tgt; }
            O[0] = W; O[1] = clk; O[2] = s.hold; O[3] = s.hold > 0 ? 11 : 0; O[4] = s.lag;
            if (clk > s.lc) s.lc = clk; if (s.lag > s.ll) s.ll = s.lag;
            break;
          }
          case 'ring': { // MC1496 : X through the linearised lower pair, Y through the upper pair (tanh), diff amp x1.5, passive MIX
            const x = I[0] * k.x, y = (m.pat[1] ? I[1] : 5) * k.y;
            const ring = cl(1.0636 * cl(x, -10.4, 10.4) * tanh(y * 0.5656), -11, 11);
            const out = x + k.mx * (ring - x);
            O[0] = ring; O[1] = out; const a = Math.abs(out) / 5; if (a > s.led) s.led = a;
            break;
          }
          case 'brass': { // Maestro Brass Master : Q1 preamp (BASS = emitter), SENSITIVITY -> Q4/Q5 fuzz, C7 low-pass,
            // diode ring + 10k CT transformer = full-wave rectifier (octave up), twin-T formant around Q7, Q2/Q3 on 8 V, x2 buffer
            const vg = I[0] * k.gin, q1 = 4 * tanh(-30 * vg / 4);
            const f = tanh(q1 * k.sens * 25);
            s.lp += (f - s.lp) * k.c7;
            const r = Math.abs(s.lp) * 2.2; s.hp += (r - s.hp) * k.th; s.tl += (r - s.hp - s.tl) * k.tl;
            const oct = s.tl;
            const v3 = oct - s.c2, v1 = k.a1 * s.c1 + k.a2 * v3, v2 = s.c2 + k.a2 * s.c1 + k.a3 * v3;
            s.c1 = 2 * v1 - s.c1; s.c2 = 2 * v2 - s.c2;
            const U = 3 * v1 * k.kq * 2.5;
            const J = U / 16 + (k.hi ? oct * 0.11 : 0);
            const q2 = -BRASS_G * (J * k.rg + vg * k.bg), v = 3.5 * tanh(q2 / 3.5);
            s.dc += (v - s.dc) * k.kdc;
            O[0] = 2 * (v - s.dc);
            break;
          }
          case 'rev': { // SPRING REVERB : drive -> 3 springs -> tone -> RETURN ; MIX = PNP pair splitting the OTA currents
            const dry = -I[0], drv = cl(-dry * k.gd, -10.8, 10.8);
            s.lpIn += k.ki * (drv - s.lpIn);
            const x = 0.3 * tanh(s.lpIn / 6) * 6;
            let wet = 0; s.t++;
            for (let q = 0; q < 3; q++) {
              const sp = s.sp[q], L = sp.buf.length;
              let r = sp.w - sp.len - 1.5 - 1.5 * Math.sin(s.t * 0.00021 + sp.mod); while (r < 0) r += L;
              const i0 = Math.floor(r), fr = r - i0, y = sp.buf[i0 % L] * (1 - fr) + sp.buf[(i0 + 1) % L] * fr;
              sp.lp += k.kd * (y - sp.lp);
              let v = x + 0.9 * sp.lp;
              const ap = sp.ap;                                  // dispersion : the "drip" chirp of a real spring
              for (let a = 0; a < 24; a++) { const o = -0.62 * v + ap[a]; ap[a] = v + 0.62 * o; v = o; }
              sp.buf[sp.w] = v; sp.w = (sp.w + 1) % L;
              wet += y;
            }
            const hp = wet - s.hpx + k.kh * s.hp; s.hpx = wet; s.hp = hp;    // the tank passes nothing below ~120 Hz
            s.tone += k.kt * (hp * 1.6 - s.tone);
            const weta = cl(s.tone, -11, 11), wb = m.pat[1] ? I[1] : weta;
            const mctl = cl(-0.47 * (k.mw + I[2] * k.cva), -10.5, 10.5), fw = 1 / (1 + Math.exp(mctl * 0.0215 / 0.02585));
            const out = -1.0045 * 0.0517 * (fw * tanh(wb * 0.002132 / 0.0517) + (1 - fw) * tanh(dry * 0.002132 / 0.0517)) / 0.002132;
            O[0] = drv; O[1] = wb; O[2] = cl(out, -11, 11);
            const a = Math.abs(drv) / 6; if (a > s.pk) s.pk = a;
            break;
          }
          case 'prl': { // STEREO REVERB : knobs + CV (+5 V = full knob travel) -> reverb engine, controls once per block
            if (i === 0) { const c = (q, v) => k.k[q] + (m.pat[2 + q] ? v * 0.2 : 0);
              const fz = (k.fb ? 1 : 0) ^ (I[10] > 1.5 ? 1 : 0); s.fz = fz;
              const clk = s.per > 0 && s.t - s.last < 2.5 * s.per ? s.per / sr : 0;
              s.r.ctrl({ size: c(0, I[2]), decay: c(1, I[3]), pre: c(2, I[4]), damp: c(3, I[5]), locut: c(4, I[6]), diff: c(5, I[7]), depth: c(6, I[8]), mix: c(7, I[9]),
                         rate: k.rate, width: k.width, model: k.model, freeze: fz, clock: clk }, n); }
            s.t++;
            if (I[11] > 1.5 && !s.clkHi) { s.clkHi = true; if (s.last >= 0) { const d = s.t - s.last; if (d > 0.02 * sr && d < 4 * sr) s.per = d; } s.last = s.t; } else if (I[11] < 1) s.clkHi = false;
            const il = I[0] / 9.4, ir = (m.pat[1] ? I[1] : I[0]) / 9.4;   // IN R normalled to IN L
            s.r.tick(cl(il, -1, 1), cl(ir, -1, 1));
            O[0] = s.r.ol * 8.9; O[1] = s.r.or * 8.9;
            break;
          }
          case 'sim': { // sequencer / keyboard, speakers, scope
            let cv, gate;
            if (this.key !== null) { cv = (this.key - 60) / 12; gate = 5; s.lastCv = cv; }
            else if (k.on) {
              s.seqPh += 1 / sr; if (s.seqPh >= k.step) { s.seqPh -= k.step; s.step = (s.step + 1) % SEQ.length; }
              cv = -1 + SEQ[s.step] / 12; gate = s.seqPh < k.step * 0.5 ? 5 : 0; s.lastCv = cv;
            } else { cv = s.lastCv; gate = 0; }
            O[0] = cv; O[1] = gate;
            spk += I[0] * 0.25 * (2 * k.v) * (2 * k.v);
            s.scope[this.cnt] = I[1];
            break;
          }
        }
      }
      const out = tanh(spk); L[i] = out; if (R) R[i] = out;
      if (++this.cnt >= 2048) {
        this.cnt = 0;
        if (this.report) {
          const r = { scopes: {}, leds: {} };
          for (const m of list) {
            if (m.type === 'sim') r.scopes[m.id] = m.s.scope.slice(0);
            else if (m.type === 'ad') { r.leds[m.id] = m.s.ledMax / 9.3; m.s.ledMax = 0; }
            else if (m.type === 'adsr') { r.leds[m.id] = m.s.ledMax / 10; m.s.ledMax = 0; }
            else if (m.type === 'att') { for (let c = 0; c < 4; c++) { r.leds[m.id + '.l' + (c + 1)] = m.s.led[c]; m.s.led[c] = 0; } }
            else if (m.type === 'nt') { r.leds[m.id + '.lp'] = m.s.lp / 10.5; r.leds[m.id + '.ls'] = m.s.lsh / 5; r.leds[m.id + '.ll'] = m.s.lsl / 5; m.s.lp = m.s.lsh = m.s.lsl = 0; }
            else if (m.type === 'shl') { r.leds[m.id + '.lc'] = m.s.lc / 11; r.leds[m.id + '.ll'] = m.s.ll / 5; m.s.lc = m.s.ll = 0; }
            else if (m.type === 'ring') { r.leds[m.id + '.led'] = m.s.led; m.s.led = 0; }
            else if (m.type === 'rev') { r.leds[m.id + '.led'] = m.s.pk; m.s.pk = 0; }
            else if (m.type === 'prl') { const cb = m.s.per > 0 && m.s.t - m.s.last < 0.03 * this.sr; r.leds[m.id + '.fled'] = m.s.fz || cb ? 1 : 0; }
            else if (m.type === 'lfo') { for (let c = 0; c < 4; c++) r.leds[m.id + '.l' + (c + 1)] = m.s.led[c]; r.leds[m.id + '.lc'] = m.s.t < m.s.ledc ? 1 : 0; }
            else if (m.type === 'stg') { r.stg = r.stg || {}; r.stg[m.id] = { stage: m.s.stage, run: m.s.run }; }
          }
          this.report(r);
        }
      }
    }
  }
}

class OctavioSim extends AudioWorkletProcessor {
  constructor() { super(); this.e = new OctavioEngine(sampleRate); this.e.report = r => this.port.postMessage(r); this.port.onmessage = ev => this.e.msg(ev.data); }
  process(inputs, outputs) { const o = outputs[0]; this.e.render(o[0], o[1], o[0].length); return true; }
}
registerProcessor('octavio-sim', OctavioSim);

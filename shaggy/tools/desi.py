# desi.py: renderer v4 (New Year special: tv, js, slam, 16 new sounds) for "Agar GTA 6 India mein hoti" (from the Mummy episode, 31 Dec 2026)
# python3 desi.py SPEC.json OUT [audio]     TEST=1 = quick 540p preview, STILL="t1,t2" = PNG frames only
# New vs dub.py v2: per-shot source files, native 1440p overlays, sprites from art.py, talking Mummy portrait,
# phone call, flying chappal, falling cylinder, scoreboard, whip cuts, tabla + tumbi music, shehnai, gunshots.
import cv2, numpy as np, subprocess, sys, math, json, os, soundfile as sfl, cairocffi as C, scipy.signal as ss
E = json.load(open(sys.argv[1])); OUT = sys.argv[2]
TEST = bool(os.environ.get('TEST')); STILL = [float(x) for x in os.environ.get('STILL', '').split(',') if x]
FPS = 30 if TEST else 60
K = .5 if TEST else 4 / 3                      # canvas scale; every coordinate below is in 1080x1920 units
W, H, WY, WH_ = 1080, 1920, 300, 1380
PW, PH = int(round(W * K)), int(round(H * K)); GY, GH = int(round(WY * K)), int(round(WH_ * K))
PINK = (1, .24, .62); YEL = (1, .85, .2); RED = (1, .22, .27); GRN = (.2, .93, .47); WHT = (1, 1, 1); INK = (.07, .02, .13)
S = E['shots']; T = np.cumsum([0] + [s['d'] for s in S]); D = float(T[-1]); HERE = os.path.dirname(os.path.abspath(__file__))
clamp = lambda x, a=0., b=1.: max(a, min(b, x))
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def back(x, s=1.9): x = clamp(x) - 1; return x * x * ((s + 1) * x + s) + 1

# ------------------------------------------------------------------ audio
SR = 48000
def q(d): return np.arange(int(d * SR)) / SR
def nz(n, s=0): return np.random.RandomState(s).randn(n)
def filt(x, f, k, o=2): return ss.sosfilt(ss.butter(o, f, k, fs=SR, output='sos'), x)
def bp(x, a, b, o=2): return filt(x, [a, b], 'bandpass', o)
def sweep(f): return np.sin(2 * np.pi * np.cumsum(f) / SR)
mid = lambda m: 440 * 2 ** ((m - 69) / 12)
def pluck(m, d=.5, br=.5, dk=.994, s=1):       # Karplus-Strong string (tumbi / sitar feel)
    N = int(SR / mid(m)); n = int(d * SR); x = np.zeros(n); e = nz(N, s); e = br * e + (1 - br) * np.convolve(e, np.ones(4) / 4, 'same'); x[:N] = e
    a = np.zeros(N + 2); a[0] = 1; a[N] = -.5 * dk; a[N + 1] = -.5 * dk; y = ss.lfilter([1], a, x)
    y = np.tanh(y * 1.4) + .35 * bp(y, 1800, 5200); return y * np.exp(-q(d)[:n] * 3.2) * np.minimum(1, np.arange(n) / 60)
def na(g=1, f=392): t = q(.28); return g * (sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * dc) for k, a, dc in ((1, .55, 17), (2.01, .4, 24), (3.0, .26, 33), (4.02, .12, 44))) + .30 * bp(nz(len(t), 4), 1500, 6000) * np.exp(-t * 160))
def ge(g=1, up=1): t = q(.42); return g * (sweep(78 + 46 * np.exp(-t * 26) + up * 26 * np.clip(t / .16, 0, 1)) * np.exp(-t * 8.5) + .18 * filt(nz(len(t), 6), 900, 'low') * np.exp(-t * 90))
def dha(g=1): a, b = ge(g), na(g * .8); a[:len(b)] += b; return a
def shehnai(notes):                              # [(midi, seconds)...], with glides and vibrato
    f = np.concatenate([np.full(int(d * SR), mid(m)) for m, d in notes]); f = np.convolve(np.pad(f, 1200, 'edge'), np.ones(2400) / 2400, 'same')[1200:-1200]
    t = np.arange(len(f)) / SR; ph = 2 * np.pi * np.cumsum(f * (1 + .012 * np.sin(2 * np.pi * 5.6 * t) * np.clip(t * 3, 0, 1))) / SR
    y = sum(np.sin(k * ph) * (1 / k ** .55) * (1 + 1.6 * np.exp(-((k * 520 - 1500) / 700.) ** 2)) for k in range(1, 13)); return np.tanh(y * .22) * np.minimum(1, t * 14) * np.minimum(1, (t[-1] - t) * 9)
def sfx(k, s=0):
    if k == 'boom': t = q(1.1); return .60 * sweep(38 + 120 * np.exp(-t * 12)) * np.exp(-t * 3.8)
    if k == 'thud':
        t = q(1.0); y = .75 * sweep(46 + 95 * np.exp(-t * 20)) * np.exp(-t * 6.5) + .5 * filt(nz(len(t), 2), 700, 'low') * np.exp(-t * 45)
        return y + sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * dc) for f, a, dc in ((431, .13, 5), (683, .10, 6), (1127, .07, 8), (1741, .05, 11), (2513, .03, 15)))
    if k == 'slap': t = q(.32); return 1.0 * bp(nz(len(t), 9), 700, 4200) * np.exp(-t * 55) + .55 * sweep(95 + 170 * np.exp(-t * 40)) * np.exp(-t * 16)
    if k == 'whoosh': t = q(.34); return .55 * bp(nz(len(t), 3 + s), 450, 3800) * np.sin(np.pi * t / .34) ** 2
    if k == 'spin': t = q(.62); return .42 * bp(nz(len(t), 5), 500, 3000) * (.35 + .65 * np.abs(np.sin(2 * np.pi * 5.2 * t))) * np.minimum(1, t * 4)
    if k == 'scratch': t = q(.34); return .8 * bp(nz(len(t), 5), 700, 7000) * np.sin(np.pi * t / .34) * np.sin(2 * np.pi * np.cumsum(900 - 1900 * t) / SR)
    if k == 'door': t = q(.30); return .7 * sweep(70 + 90 * np.exp(-t * 35)) * np.exp(-t * 17) + .16 * bp(nz(len(t), 12), 300, 2500) * np.exp(-t * 40)
    if k == 'whistle': t = q(.85); e = np.minimum(1, t * 14) * np.minimum(1, (.85 - t) * 5); return e * (.16 * sweep(2850 + 90 * np.sin(2 * np.pi * 17 * t) + 220 * np.minimum(1, t * 6)) + .30 * bp(nz(len(t), 8), 2300, 5200))
    if k == 'ring':
        o = np.zeros(int(.62 * SR))
        for i, m in enumerate((76, 80, 83, 88, 83, 80)): t = q(.26); y = (.30 * np.sin(2 * np.pi * mid(m) * t) + .10 * np.sin(2 * np.pi * 4 * mid(m) * t) * np.exp(-t * 22)) * np.exp(-t * 11); a = int(i * .085 * SR); L = min(len(y), len(o) - a); o[a:a + L] += y[:L]
        t = q(.62); return o + .10 * np.sign(np.sin(2 * np.pi * 158 * t)) * (np.sin(2 * np.pi * 8 * t) > 0) * .5
    if k == 'pick': t = q(.12); return .25 * np.sin(2 * np.pi * np.where(t < .05, 880, 1320) * t) * np.minimum(1, (.12 - t) * 40)
    if k == 'gun': t = q(.55); n = nz(len(t), 20 + s); return (.95 * filt(n, 5200, 'low') * np.exp(-t * 48) + .42 * filt(n, 1100, 'low') * np.exp(-t * 11) + .55 * sweep(60 + 150 * np.exp(-t * 60)) * np.exp(-t * 22))
    if k == 'ric': t = q(.42); return .13 * sweep(2900 * np.exp(-t * 2.9) + 60 * np.sin(2 * np.pi * 31 * t)) * np.exp(-t * 7) * np.minimum(1, t * 90)
    if k == 'pop': t = q(.14); return .5 * sweep(260 + 900 * t / .14) * np.exp(-t * 16)
    if k == 'tick': t = q(.05); return .30 * np.sin(2 * np.pi * 1900 * t) * np.exp(-t * 90)
    if k == 'ding': t = q(1.0); return sum(g * np.sin(2 * np.pi * f * t) * np.exp(-t * 5) for f, g in ((1568, .16), (3136, .07), (4704, .03)))
    if k == 'buzz': t = q(.42); return .22 * np.tanh(3 * (np.sin(2 * np.pi * 116 * t) + np.sin(2 * np.pi * 123 * t))) * np.minimum(1, (.42 - t) * 20)
    if k == 'clank': t = q(.5); return sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * dc) for f, a, dc in ((892, .12, 12), (1513, .10, 14), (2307, .08, 18), (3391, .05, 24)))
    if k == 'cricket': t = q(1.2); return .05 * np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 28 * t) > 0) * ((t % .6) < .28)
    if k == 'dha': return 1.1 * dha(1)
    if k == 'shehnai': return .20 * shehnai([(75, .34), (74, .20), (72, .30), (71, .22), (68, .95)])
    if k == 'club':                                  # 128 bpm party loop, 1.9 s
        n = int(1.9 * SR); o = np.zeros(n); b = 60 / 128
        def ad(y, t, g=1):
            a = int(t * SR); L = min(len(y), n - a)
            if L > 0: o[a:a + L] += y[:L] * g
        for i in range(5):
            t = q(.30); ad(sweep(47 + 150 * np.exp(-t * 34)) * np.exp(-t * 9) + .25 * bp(nz(len(t), i), 1500, 6000) * np.exp(-t * 220), i * b, .78)
            t = q(.10); ad(filt(nz(len(t), 40 + i), 7500, 'high') * np.exp(-t * 34), (i + .5) * b, .20)
            for z, m in ((.25, 33), (.5, 33), (.75, 36 if i % 2 else 33)): t = q(.11); ad(np.tanh(2.2 * filt(ss.sawtooth(2 * np.pi * mid(m) * t), 420, 'low')) * np.minimum(1, (.11 - t) * 40), (i + z) * b, .34)
            t = q(.16); ad(filt(sum(ss.sawtooth(2 * np.pi * mid(m) * (1 + d_) * t) for m in ((69, 72, 76) if i % 4 < 2 else (65, 69, 72)) for d_ in (-.004, .004)), [500, 5200], 'bandpass') * np.exp(-t * 15), (i + .5) * b, .085)
        return o
    if k == 'engine': t = q(4.2); f = 84 + 15 * t + 2.5 * np.sin(2 * np.pi * 3.1 * t); y = filt(ss.sawtooth(2 * np.pi * np.cumsum(f) / SR) + .7 * ss.sawtooth(2 * np.pi * np.cumsum(f * 1.503) / SR) + .5 * nz(len(t), 3), 1000, 'low'); return .15 * y * np.minimum(1, t * 6)
    if k == 'skid': t = q(.46); return np.minimum(1, t * 30) * np.minimum(1, (.46 - t) * 14) * (.30 * bp(nz(len(t), 31), 1300, 3600) + .10 * ss.sawtooth(2 * np.pi * np.cumsum(1180 + 160 * np.sin(2 * np.pi * 7 * t)) / SR))
    if k == 'horn2': t = q(.5); return .16 * np.minimum(1, t * 40) * np.minimum(1, (.5 - t) * 18) * np.tanh(2 * (np.sin(2 * np.pi * 311 * t) + np.sin(2 * np.pi * 392 * t) + .5 * np.sin(2 * np.pi * 622 * t)))
    if k == 'crash':
        t = q(1.5); y = .95 * filt(nz(len(t), 61), 5600, 'low') * np.exp(-t * 11) + .45 * bp(nz(len(t), 62), 500, 2600) * np.exp(-t * 4.2) + .75 * sweep(42 + 130 * np.exp(-t * 26)) * np.exp(-t * 6)
        y += sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * dc) for f, a, dc in ((337, .16, 5), (521, .14, 6), (866, .12, 7), (1343, .09, 9), (2087, .07, 11))); R_ = np.random.RandomState(7)
        for _ in range(34): a = int((.03 + .9 * R_.rand() ** 1.6) * SR); tt = q(.07); L = min(len(tt), len(y) - a); y[a:a + L] += (.10 * R_.rand() * np.sin(2 * np.pi * (3200 + 5200 * R_.rand()) * tt) * np.exp(-tt * 70))[:L]
        return y
    if k == 'creak': t = q(1.25); y = ss.sawtooth(2 * np.pi * np.cumsum(23 + 20 * np.abs(np.sin(2 * np.pi * 1.05 * t))) / SR); return 1.5 * bp(y, 620, 1900) * np.abs(np.sin(2 * np.pi * 1.05 * t)) * .5
    if k == 'fall': t = q(1.25); return .15 * sweep(1650 * np.exp(-t * 1.25) + 26 * np.sin(2 * np.pi * 7 * t)) * np.minimum(1, t * 18) * np.minimum(1, (1.25 - t) * 12)
    if k == 'splash':
        t = q(1.5); y = np.minimum(1, t * 70) * (.85 * bp(nz(len(t), 71), 260, 5200) * np.exp(-t * 4.2) + .5 * filt(nz(len(t), 72), 480, 'low') * np.exp(-t * 7)) + .55 * sweep(52 + 80 * np.exp(-t * 18)) * np.exp(-t * 7); R_ = np.random.RandomState(3)
        for _ in range(26): a = int((.18 + 1.1 * R_.rand()) * SR); tt = q(.06); f0 = 700 + 1500 * R_.rand(); L = min(len(tt), len(y) - a); y[a:a + L] += (.10 * R_.rand() * sweep(f0 * (1 + 5 * tt)) * np.exp(-tt * 60))[:L]
        return y
    if k == 'glub':
        n = int(1.3 * SR); o = np.zeros(n); R_ = np.random.RandomState(12)
        for i in range(13): tt = q(.05 + .06 * R_.rand()); a = int((i * .085 + .03 * R_.rand()) * SR); f0 = 190 + 260 * R_.rand(); y = .34 * sweep(f0 * (1 + 9 * tt)) * np.sin(np.pi * np.linspace(0, 1, len(tt))) ** .7; L = min(len(y), n - a); o[a:a + L] += y[:L]
        return o
    if k in ('beep', 'beepH'): d_ = .13 if k == 'beep' else .55; t = q(d_); f = 880 if k == 'beep' else 1320; return .26 * np.tanh(1.6 * np.sin(2 * np.pi * f * t)) * np.minimum(1, t * 200) * np.minimum(1, (d_ - t) * 60)
    if k == 'fw':
        n = int(1.5 * SR); o = np.zeros(n); R_ = np.random.RandomState(50 + s); t = q(.28); o[:len(t)] += .07 * sweep(900 + 5200 * t) * np.minimum(1, t * 10); a = int(.27 * SR); t = q(1.2); y = .85 * filt(nz(len(t), 80 + s), 1500, 'low') * np.exp(-t * 13) + .5 * sweep(60 + 90 * np.exp(-t * 20)) * np.exp(-t * 9); L = min(len(y), n - a); o[a:a + L] += y[:L]
        for _ in range(46): a = int((.36 + .95 * R_.rand()) * SR); tt = q(.012); L = min(len(tt), n - a); o[a:a + L] += (.34 * R_.rand() * R_.randn(len(tt)) * np.exp(-tt * 260))[:L]
        return bp(o, 170, 4200)
    if k == 'crowd':
        t = q(2.6); R_ = np.random.RandomState(9); y = np.zeros(len(t))
        for i in range(16): f = (190 + 260 * R_.rand()) * (1 + .10 * np.sin(2 * np.pi * (.5 + .6 * R_.rand()) * t + 6 * R_.rand())) * (1 + .010 * np.sin(2 * np.pi * 6 * t + i)); y += ss.sawtooth(2 * np.pi * np.cumsum(f) / SR + 6 * R_.rand())
        y = bp(y, 650, 1250) + .5 * bp(y, 2300, 3100); y = .10 * y / np.abs(y).max() * 4 + .06 * bp(nz(len(t), 90), 900, 4000); return y * np.minimum(1, t * 7) * np.minimum(1, (2.6 - t) * 1.1)
    if k == 'blower': t = q(.75); f = 392 + 120 * np.minimum(1, t * 7) - 60 * np.clip((t - .5) * 4, 0, 1); return .20 * np.tanh(2.4 * ss.sawtooth(2 * np.pi * np.cumsum(f) / SR)) * (.62 + .38 * np.sign(np.sin(2 * np.pi * 31 * t))) * np.minimum(1, t * 20) * np.minimum(1, (.75 - t) * 10)
    if k == 'tvoff': t = q(.26); return .20 * sweep(300 + 8500 * np.exp(-t * 24)) * np.exp(-t * 13) + .5 * bp(nz(len(t), 8), 900, 5000) * np.exp(-t * 170)
    raise KeyError(k)
def load(f, end=None, af=''):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, *(['-t', str(end)] if end else []), '-ac', '1', '-ar', str(SR), '-af', 'highpass=f=95' + (',' + af if af else ''), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).astype(np.float64).copy()
MOUTH = np.zeros(int(D * 60) + 90); JAS = MOUTH.copy()
def voices(n):
    v = np.zeros(n)
    for j, s in enumerate(S):
        for w in s.get('vo', []):
            af = 'highpass=f=320,lowpass=f=4300,acompressor=threshold=-20dB:ratio=3:attack=4:release=80' if w.get('phone') else 'acompressor=threshold=-21dB:ratio=2.6:attack=5:release=90'
            y = load(w['f'], w.get('end'), af); y *= .13 / np.sqrt((y[np.abs(y) > .012] ** 2).mean()); k = int(.03 * SR); y[-k:] *= np.linspace(1, 0, k)
            r = np.zeros(len(y) + int(.16 * SR)); r[:len(y)] = y
            if not w.get('phone'):
                for ms, g in ((23, .12), (41, .08), (67, .05), (97, .03)): a = int(ms * SR / 1000); r[a:a + len(y)] += y * g
            a = int((T[j] + w['at']) * SR); L = min(len(r), n - a); v[a:a + L] += r[:L] * w.get('g', 1)
            e = np.sqrt(np.convolve(y ** 2, np.ones(1600) / 1600, 'same'))[::800]; b = int((T[j] + w['at']) * 60); tgt = MOUTH if w.get('who', 'mum') == 'mum' else JAS
            L = min(len(e), len(tgt) - b); tgt[b:b + L] = np.maximum(tgt[b:b + L], e[:L])
    return v
def sound(out):
    n = int(D * SR); v = voices(n); m = np.zeros(n); x = np.zeros(n)
    def add(b, y, t, g=1.):
        a = int(t * SR)
        if a < 0: y = y[-a:]; a = 0
        L = min(len(y), n - a)
        if L > 0: b[a:a + L] += y[:L] * g
    for j, s in enumerate(S):
        for k, at, *g in s.get('sfx', []):
            y = sfx(k, int(at * 100) % 17)
            if len(g) > 1 and len(y) > g[1] * SR: y = y[:int(g[1] * SR)].copy(); kf = min(len(y), int(.02 * SR)); y[-kf:] *= np.linspace(1, 0, kf)
            if len(g) > 2: y = bp(y, 380, 3300)                                      # g[2] = 1: played by the TV speaker
            add(x, y, T[j] + at, g[0] if g else 1)
        if s.get('amb'): a = s['amb']; y = load(a['f'], None, f"atrim=start={a['ss']}:duration={s['d']},asetpts=N/SR/TB"); k = int(.02 * SR); y[:k] *= np.linspace(0, 1, k); y[-k:] *= np.linspace(1, 0, k); add(x, y, T[j], a.get('g', 1))
    st = 60 / E.get('bpm', 116) / 4; R = np.random.RandomState(E.get('seed', 3)); sc = E.get('scale', [60, 61, 64, 65, 67, 68, 70, 72])
    riff = E.get('riff', [7, 7, 6, 7, None, 7, 5, None, 7, 7, 6, 4, None, 5, 4, None]); mut = E.get('mute', []); i = 0
    bol = {0: dha(1), 3: na(.75), 4: na(.9), 6: ge(.7), 7: na(.6), 8: dha(.85), 10: na(.8), 11: na(.5), 12: na(.95), 14: ge(.8, 2), 15: na(.55, 440)}
    pk = {}
    while i * st < D - .08:
        t = i * st; b = i % 16
        if not any(a <= t < z for a, z in mut):
            if b in bol: add(m, bol[b], t, .42)
            r = riff[(b + (3 if (i // 32) % 2 else 0)) % 16]
            if r is not None:
                nn = sc[r] + 12; pk.setdefault(nn, pluck(nn, .34, .75, .990, nn)); add(m, pk[nn], t, .20)
            if b % 8 == 0: pk.setdefault(sc[0] - 24, pluck(sc[0] - 24, .7, .25, .997, 2)); add(m, pk[sc[0] - 24], t, .34)
        i += 1
    env = np.sqrt(np.convolve(v ** 2, np.ones(2400) / 2400, 'same')); duck = 1 - .66 * np.clip(env / .05, 0, 1); m *= duck; x *= 1 - .35 * np.clip(env / .06, 0, 1)
    y = np.tanh((v * 2.15 + m * .82 + x * 1.0) * 1.05); y[-int(.03 * SR):] *= np.linspace(1, 0, int(.03 * SR)); sfl.write(out + '.r.wav', np.stack([y, y], 1), SR)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', out + '.r.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9', '-ar', '48000', out], check=True); os.remove(out + '.r.wav')
    if os.environ.get('STEMS'): sfl.write(out[:-4] + '_voice.wav', v * 2, SR); sfl.write(out[:-4] + '_mus.wav', m, SR); sfl.write(out[:-4] + '_fx.wav', x, SR)

# ------------------------------------------------------------------ drawing helpers
def src(c, col, a=1): c.set_source_rgba(*col[:3], a)
def rr(c, x, y, w, h, r): c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2); c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()
def text(c, s, x, y, size, col=WHT, stroke=None, f='Anton', sc=1, rot=0, a=1, maxw=None, shadow=0, grad=None, left=False):
    c.select_font_face(f, C.FONT_SLANT_NORMAL, C.FONT_WEIGHT_NORMAL if f == 'Anton' else C.FONT_WEIGHT_BOLD); c.set_font_size(size); e = c.text_extents(s)
    if maxw and e[2] > maxw: size *= maxw / e[2]; c.set_font_size(size); e = c.text_extents(s)
    if sc <= .01: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc); cp = size * (.73 if f == 'Anton' else .7); st = size * .17 if stroke is None else stroke; c.set_line_join(C.LINE_JOIN_ROUND); ox = -e[0] if left else -e[2] / 2 - e[0]
    if shadow: c.move_to(ox, cp / 2 + shadow); c.text_path(s); src(c, INK, .9 * a); c.set_line_width(st); c.stroke_preserve(); c.fill()
    c.move_to(ox, cp / 2); c.text_path(s)
    if st: src(c, INK, a); c.set_line_width(st); c.stroke_preserve()
    if grad: g = C.LinearGradient(0, -cp / 2, 0, cp / 2); g.add_color_stop_rgb(0, *grad[0]); g.add_color_stop_rgb(1, *grad[1]); c.set_source(g)
    else: src(c, col, a)
    c.fill(); c.restore()
SPR = {}
def sprite(c, n, x, y, h, rot=0, sx=1, sy=1, a=1):
    """draw art/n.png centred at x,y with height h (1080 units)"""
    key = (n, int(round(h * K / 40)) * 40 or 40)
    if key not in SPR:
        i = cv2.imread(f'{HERE}/art/{n}.png', -1); s = min(1, key[1] * 1.12 / i.shape[0]); i = cv2.resize(i, None, fx=s, fy=s, interpolation=cv2.INTER_AREA) if s < 1 else i
        p = i.astype(np.float32); p[:, :, :3] *= p[:, :, 3:] / 255; p = np.clip(p + .5, 0, 255).astype(np.uint8); st = C.ImageSurface.format_stride_for_width(C.FORMAT_ARGB32, p.shape[1]); SPR[key] = (C.ImageSurface.create_for_data(bytearray(p.tobytes()), C.FORMAT_ARGB32, p.shape[1], p.shape[0], st), p.shape[1], p.shape[0])
    sf, w0, h0 = SPR[key]; c.save(); c.translate(x, y); c.rotate(rot); c.scale(h / h0 * sx, h / h0 * sy); c.set_source_surface(sf, -w0 / 2, -h0 / 2); c.get_source().set_filter(C.FILTER_GOOD); c.paint_with_alpha(a); c.restore()
def lvl(t): i = int(t * 60); return max(.13 if t < .10 else 0., float(MOUTH[max(0, i - 1):i + 2].max()) if i < len(MOUTH) else 0.)
def talk(t): return lvl(t) > .045 and (int(t * 60) // 5) % 3 != 2          # mouth flaps, never open longer than 10 frames
def face(c, t, x, y, h, mood, ap=1, tag=True):
    e = min(1, lvl(t) / .16); s = back(ap) * (1 + .07 * e)
    if s <= .02: return
    jx, jy = (math.sin(t * 71) * 5 * e, math.cos(t * 63) * 4 * e) if mood == 'angry' else (0, 0)
    if e > .15:
        for k in range(3):
            r = h * .56 + 17 + k * 23; al = clamp(e * 1.5 - k * .28) * (.95 - k * .2); c.set_line_cap(C.LINE_CAP_ROUND)
            for col, w in ((INK, 17), (YEL if mood == 'angry' else WHT, 9)): src(c, col, al); c.set_line_width(w); c.arc(x + jx, y + jy, r + 5 * math.sin(t * 40 + k), *((math.pi * .80, math.pi * 1.14) if x > 540 else (-math.pi * .14, math.pi * .20))); c.stroke()
    sprite(c, f'mum_{mood}_{int(talk(t))}', x + jx, y + jy, h * s, rot=.05 * math.sin(t * 9) * e)
    if tag: c.save(); c.translate(x, y + h * .53); c.scale(s, s); rr(c, -86, -25, 172, 50, 25); src(c, INK); c.set_line_width(11); c.stroke_preserve(); src(c, PINK); c.fill(); text(c, 'MUMMY', 0, 0, 35, WHT, 0); c.restore()
def burst(c, x, y, r, a, n=11):
    c.save(); c.translate(x, y); c.rotate(a * .5); c.move_to(r, 0)
    for k in range(1, n * 2): q_ = r if k % 2 == 0 else r * .52; c.line_to(q_ * math.cos(k * math.pi / n), q_ * math.sin(k * math.pi / n))
    c.close_path(); src(c, YEL); c.fill_preserve(); src(c, INK); c.set_line_width(12); c.set_line_join(C.LINE_JOIN_ROUND); c.stroke(); c.restore()
def overlay(c, j, s, u, t):
    """window-space drawing: 0,0 = top-left of the game window"""
    if s.get('cyl'):
        y = s['cyl']; a = u - y['at']; fall = .20
        if a > -fall:
            p = clamp((a + fall) / fall); gy = y.get('y', 1120); yy = gy - (1 - p * p) * 1150; k = max(0, 1 - max(0, a) * 6) if a >= 0 else 0; sq = .16 * k * math.cos(max(0, a) * 34)
            c.save(); src(c, INK, .38 * p); c.translate(y['x'], gy + 222); c.scale(1, .16); c.arc(0, 0, 150, 0, 7); c.fill(); c.restore()
            sprite(c, 'cyl', y['x'], yy + 200 * sq, 460, rot=.10 * (1 - p) + .03 * math.sin(max(0, a) * 24) * k, sx=1 + sq, sy=1 - sq)
            if 0 <= a < .35:
                for i in range(12): r_ = np.random.RandomState(i).rand(3); src(c, (.86, .78, .66), .8 * (1 - a / .35)); c.arc(y['x'] + (r_[0] - .5) * 700 * (a / .35) ** .6 + (r_[0] - .5) * 120, gy + 215 - r_[1] * 150 * (a / .35), 26 * r_[2] + 12, 0, 7); c.fill()
    if s.get('chappal'):
        y = s['chappal']; a = (u - y['at']) / y['fly']; hx, hy = y['hit']
        if 0 <= a < 1: sprite(c, 'chappal', y['from'][0] + (hx - y['from'][0]) * a, y['from'][1] + (hy - y['from'][1]) * a - 230 * math.sin(math.pi * a), 150 + 40 * (1 - a), rot=-a * 13)
        b = u - y['at'] - y['fly']
        if 0 <= b < 1.2:
            if b < .22: burst(c, hx, hy, 150 * back(b * 9), b * 6); text(c, 'THAAD!', hx, hy, 74, RED, rot=-.14, sc=back(b * 9))
            sprite(c, 'chappal', hx + 330 * b, hy - 520 * b + 1500 * b * b, 150, rot=9 * b)
    if s.get('score'):
        y = s['score']; e = back((u - y['at']) * 3.6, 1.2)
        if e > .02:
            x0, y0, w, h = 70, 880 + (1 - e) * 560, 940, 400; c.save(); c.translate(540, y0 + h / 2); c.rotate(-.022); c.translate(-540, -(y0 + h / 2))
            rr(c, x0 + 8, y0 + 16, w, h, 38); src(c, INK, .7); c.fill(); rr(c, x0, y0, w, h, 38); src(c, (.60, .36, .16)); c.fill_preserve(); src(c, INK); c.set_line_width(12); c.stroke(); rr(c, x0 + 24, y0 + 24, w - 48, h - 48, 20); src(c, (.05, .27, .20)); c.fill()
            text(c, y.get('head', 'AAJ KA SCORE'), 540, y0 + 76, 62, (1, .93, .55), 0)
            for i, (at, l, r, col) in enumerate(y['rows']):
                k = clamp((u - at) * 9)
                if k > 0:
                    yy = y0 + 178 + i * 118; src(c, col, .16); rr(c, x0 + 44, yy - 50, w - 88, 100, 20); c.fill(); text(c, l, x0 + 72, yy, 60, WHT, 0, left=True, maxw=560); text(c, r, x0 + w - 190, yy, 74 * (1 + .5 * (1 - k)), col, 0, maxw=300)
            c.restore()
    if s.get('call'):
        y = s['call']; st = y['st']; a = u - y.get('at', 0); e = back(a * 4.5) if y.get('pop') else 1
        if e > .02:
            x, yy, h, ro = y.get('x', 868), y.get('y', 345), y.get('h', 600), y.get('rot', .07)
            if y.get('to'): p = eo((u - y['to'][4]) / .34); x, yy, h, ro = [p0 + (p1 - p0) * p for p0, p1 in zip((x, yy, h, ro), y['to'][:4])]
            ring = st == 'ring' and u < y.get('ans', 9)
            if ring: ro += .055 * math.sin(u * 62); x += 6 * math.sin(u * 81)
            z = h / 760 * e; c.save(); c.translate(x, yy); c.rotate(ro); c.scale(z, z)
            if ring:
                for k in range(3): p = (u * 1.7 + k / 3) % 1; src(c, WHT, .5 * (1 - p)); c.set_line_width(10); rr(c, -210 - 90 * p, -380 - 90 * p, 420 + 180 * p, 760 + 180 * p, 62 + 60 * p); c.stroke()
            sprite(c, 'ph_ring' if ring else 'ph_talk', 0, 0, 760)
            if not ring: sec = int(y.get('t0', 0) + (u - y.get('ans', 0))); text(c, '00:%02d' % sec, 0, -268, 34, (.75, 1, .8), 0, f='Poppins')
            fy = -40 if ring else -50; lv = min(1, lvl(t) / .16); mood = 'angry' if s.get('call2') and u >= s['call2'] else y.get('mood', 'sweet'); sprite(c, f'mum_{mood}_{int(talk(t))}', 0, fy, 250 * (1 + .06 * lv))
            if not ring:
                for k in range(15): hh = 7 + 62 * lv * abs(math.sin(t * 23 + k * 1.9)) * (1 - abs(k - 7) / 10); src(c, WHT, .92); rr(c, -133 + k * 18.2, 142 - hh / 2, 10, hh, 5); c.fill()
            c.restore()
    if s.get('slam'):
        y = s['slam']; a = u - y['at']
        if a > 0:
            X, Y = y.get('x', 540), y.get('y', 640); p = eo(a / .12); e = min(1, lvl(t) / .16); src(c, y.get('bg', (.42, .0, .08)), .55 * p); c.rectangle(0, 0, W, WH_); c.fill(); c.save(); c.translate(X, Y)
            for k in range(16): a0 = k * math.pi / 8 + u * .7; src(c, YEL, .26 * p); c.move_to(0, 0); c.line_to(math.cos(a0) * 1700, math.sin(a0) * 1700); c.line_to(math.cos(a0 + .19) * 1700, math.sin(a0 + .19) * 1700); c.close_path(); c.fill()
            c.restore(); st = 1.
            for at_, v_ in y.get('steps', []): st = st + (v_ - st) * back((u - at_) * 7, 1.9) if u >= at_ else st
            f0 = y.get('from', [868, 295, 210]); z = back(a / .20, 1.5); x1, y1_, h1 = [q0 + (q1 - q0) * z for q0, q1 in zip(f0, (X, Y, y.get('h', 960)))]
            sprite(c, f'mum_angry_{int(talk(t))}', x1 + 9 * math.sin(t * 71) * e, y1_ + 8 * math.cos(t * 63) * e, h1 * st * (1 + .06 * e), rot=.05 * math.sin(t * 9) * e)
    if s.get('dh'):
        y = s['dh']; e = back((u - y['at']) * 4.2)
        if e > .02 and u < y.get('off', 99): sprite(c, 'dhaniya', y['x'], y['y'] + 7 * math.sin(u * 7), y.get('h', 330) * e, rot=y.get('rot', -.2) + .05 * math.sin(u * 5)); (text(c, y['q'], y['x'] + y.get('qx', 150), y['y'] - 40, 210, YEL, sc=e, rot=.12, shadow=12) if y.get('q') else None)
    if s.get('end'):
        y = s['end']; p = eo(u / .20); src(c, (.10, .01, .06), .62 * p); c.rectangle(0, 0, W, WH_); c.fill(); X, Y = 730 + (540 - 730) * p, 1040 + (560 - 1040) * p; e = min(1, lvl(t) / .16)
        c.save(); c.translate(X, Y)
        for k in range(14): a0 = k * math.pi / 7 + u * .5; src(c, YEL, .17 * p); c.move_to(0, 0); c.line_to(math.cos(a0) * 1500, math.sin(a0) * 1500); c.line_to(math.cos(a0 + .21) * 1500, math.sin(a0 + .21) * 1500); c.close_path(); c.fill()
        c.restore(); h = 184 + (770 - 184) * back(u / .30, 1.1)
        if e > .15 and p > .9:
            for sg in (-1, 1):
                for k in range(3):
                    r = h * .55 + 14 + k * 34; c.set_line_cap(C.LINE_CAP_ROUND); a1, a2 = (math.pi * .86, math.pi * 1.14) if sg < 0 else (-math.pi * .14, math.pi * .14)
                    for col, w in ((INK, 24), (YEL, 13)): src(c, col, clamp(e * 1.5 - k * .28)); c.set_line_width(w); c.arc(X, Y, r + 6 * math.sin(t * 40 + k), a1, a2); c.stroke()
        done = u - y['btn'] > y['press']; sprite(c, 'mum_sweet_1' if done else f'mum_angry_{int(talk(t))}', X + math.sin(t * 71) * 7 * e, Y + math.cos(t * 63) * 6 * e, h * (1 + .05 * e), rot=.04 * math.sin(t * 9) * e)
        b = u - y['btn']
        if b > 0:
            z = back(b * 5) * (1 - .10 * max(0, 1 - abs(b - y['press']) * 14)); on = b > y['press']; c.save(); c.translate(540, 1170); c.scale(z, z); rr(c, -400, -88 + 14, 800, 176, 88); src(c, INK, .85); c.fill(); rr(c, -400, -88, 800, 176, 88); src(c, INK); c.set_line_width(24); c.stroke_preserve(); src(c, tuple(y['col']) if not on else (.13, .72, .36)); c.fill(); text(c, 'SHABAASH!' if on else y['text'], 0, 0, 104, WHT, 0, maxw=700); c.restore()
            if on and b - y['press'] < .5: q_ = (b - y['press']) / .5; src(c, WHT, .8 * (1 - q_)); c.set_line_width(12 * (1 - q_) + 1); rr(c, 140 - 90 * q_, 1082 - 60 * q_, 800 + 180 * q_, 176 + 120 * q_, 88 + 60 * q_); c.stroke()
    if s.get('face'):
        y = s['face']; face(c, t, y.get('x', 930), y.get('y', 158), y.get('h', 226), 'angry' if y.get('turn') and u >= y['turn'] else y.get('mood', 'angry'), 1 if y.get('on') else (u - y.get('at', 0)) * 6)
# ---- our own picture on the TV set in Jason's living room (Part 3, 0-240 s: the camera never moves)
TVW, TVH = 1024, 576; TVQ = np.float32([[640, 606], [1189, 611], [1189, 931], [640, 903]]); _tv = {}
def tvpic(v, y):
    """v = seconds since the TV scene began. y: n3 (time of '3'), step, hny, off"""
    sf = C.ImageSurface(C.FORMAT_RGB24, TVW, TVH); c = C.Context(sf); g = C.LinearGradient(0, 0, 0, TVH); g.add_color_stop_rgb(0, .05, .03, .24); g.add_color_stop_rgb(.65, .30, .06, .42); g.add_color_stop_rgb(1, .75, .22, .36); c.set_source(g); c.paint(); R = np.random.RandomState(4)
    h_ = y['hny']; w = v - h_
    for _ in range(60): a, b, r = R.rand(3); src(c, WHT, .25 + .6 * r * abs(math.sin(v * 3 + a * 40))); c.arc(a * TVW, b * TVH * .6, 1 + 1.8 * r, 0, 7); c.fill()
    if w >= 0:                                          # fireworks behind the text
        for k in range(16):
            r0 = np.random.RandomState(100 + k); at = k * .20 - .06; a = w - at
            if not 0 <= a < 1.5: continue
            X, Y = 90 + r0.rand() * (TVW - 180), 60 + r0.rand() * 270; col = ((1, .85, .3), (1, .35, .6), (.35, .9, 1), (.5, 1, .5), (1, .6, .2))[k % 5]; rad = (150 + 110 * r0.rand()) * (1 - math.exp(-a * 4.2)); al = clamp(1.5 - a) ** 1.3
            c.set_line_cap(C.LINE_CAP_ROUND)
            for i in range(30):
                an = i * math.pi / 15 + r0.rand() * .1; rr_ = rad * (.72 + .28 * r0.rand()); dx, dy = math.cos(an), math.sin(an); g_ = 60 * a * a; src(c, col, .95 * al); c.set_line_width(5.5); c.move_to(X + dx * rr_ * .62, Y + dy * rr_ * .62 + g_ * .8); c.line_to(X + dx * rr_, Y + dy * rr_ + g_); c.stroke(); src(c, WHT, al); c.arc(X + dx * rr_, Y + dy * rr_ + g_, 4.2, 0, 7); c.fill()
    x_ = -10; R = np.random.RandomState(8)
    while x_ < TVW:                                     # skyline
        bw, bh = 46 + R.rand() * 62, 60 + R.rand() * 150; src(c, (.045, .02, .12)); c.rectangle(x_, TVH - bh, bw + 1, bh); c.fill()
        for i in range(int(bw // 15)):
            for k in range(int(bh // 19)):
                if R.rand() < .5: src(c, (1, .82, .42), .85); c.rectangle(x_ + 6 + i * 15, TVH - bh + 9 + k * 19, 7, 9); c.fill()
        x_ += bw
    if w < 0:
        k = int(clamp((v - y['n3']) // y['step'], 0, 2)); a = (v - y['n3']) - k * y['step']; p = clamp(a / y['step']); src(c, (.04, .01, .12), .55); c.arc(TVW / 2, 300, 205, 0, 7); c.fill(); c.set_line_width(22); src(c, WHT, .22); c.arc(TVW / 2, 300, 205, 0, 7); c.stroke(); src(c, YEL); c.arc(TVW / 2, 300, 205, -math.pi / 2, -math.pi / 2 + 2 * math.pi * (1 - p)); c.stroke()
        text(c, str(3 - k), TVW / 2, 300, 330, YEL, 26, sc=1 + .55 * max(0, 1 - a * 7), grad=((1, .98, .66), (1, .62, .08))); text(c, 'NEW YEAR COUNTDOWN', TVW / 2, 50, 58, WHT, 10)
    else:
        z = back(w * 4.5, 2.4); text(c, 'HAPPY NEW YEAR', TVW / 2, 140, 122, WHT, 22, sc=z, shadow=8, maxw=940); text(c, '2027', TVW / 2, 376, 288, YEL, 30, sc=back((w - .10) * 4.5, 2.4) * (1 + .03 * math.sin(w * 13)), shadow=12, grad=((1, .98, .66), (1, .60, .06)))
        for i in range(70): r0 = np.random.RandomState(300 + i).rand(5); yy = (r0[1] * 700 - 640 + w * (170 + 190 * r0[2])); c.save(); c.translate(r0[0] * TVW + 22 * math.sin(w * 4 + i), yy); c.rotate(w * 5 * (r0[3] - .5) + i); src(c, ((1, .85, .2), (1, .25, .6), (.3, .9, 1), (.4, 1, .5))[i % 4]); c.rectangle(-7, -4, 14, 8); c.fill(); c.restore()
        if w < .16: src(c, WHT, .9 * (1 - w / .16)); c.paint()
    rr(c, 26, 24, 122, 48, 10); src(c, (.92, .08, .12)); c.fill(); text(c, 'LIVE', 87, 48, 40, WHT, 0); sf.flush()
    return np.frombuffer(bytes(sf.get_data()), np.uint8).reshape(TVH, TVW, 4)[:, :, 2::-1].copy()
def tvmask():
    if 'm' not in _tv:
        sd = np.load(f'{HERE}/tmp/sd.npy'); p = np.zeros((1080, 1920), np.uint8); cv2.fillConvexPoly(p, np.int32(np.round(TVQ + [[-1, -1], [1, -1], [1, 2], [-1, 2]])), 255); on = ((sd > 9) * 255).astype(np.uint8); on = cv2.morphologyEx(on, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); _tv['m'] = cv2.GaussianBlur((np.minimum(p, on) / 255).astype(np.float32), (0, 0), .8)
        j = np.zeros((1080, 1920), np.float32); cv2.fillPoly(j, [np.int32([[0, 262], [70, 262], [150, 276], [215, 306], [280, 352], [335, 408], [380, 478], [408, 545], [430, 610], [430, 668], [402, 690], [386, 716], [384, 770], [366, 806], [366, 872], [352, 940], [326, 992], [290, 1012], [298, 1080], [0, 1080]])], 1.); _tv['j'] = cv2.GaussianBlur(j, (0, 0), 7)
    return _tv['m'], _tv['j']
def jshift(x, dx):                                     # slide Jason closer to the TV so both fit a phone screen
    _, j = tvmask(); a = np.zeros_like(j); a[:, dx:] = j[:, :-dx]; y = np.zeros_like(x); y[:, dx:] = x[:, :-dx]; a = a[:, :, None]; return (x * (1 - a) + y * a + .5).astype(np.uint8)
def props(g, M, y, v):                                 # Jason's party hat and paper blower, drawn in source pixels
    xr = min(PW, max(8, int(860 * M[0, 0] + M[0, 2]))); sf = C.ImageSurface(C.FORMAT_ARGB32, xr, GH); c = C.Context(sf); c.translate(M[0, 2], M[1, 2]); c.scale(M[0, 0], M[1, 1]); c.set_line_join(C.LINE_JOIN_ROUND); c.set_line_cap(C.LINE_CAP_ROUND)
    ex = 0.
    for a0, ln in y.get('blow', []):
        a = v - a0
        if a >= 0: ex = max(ex, min(eo(a / .13), clamp((ln - a) / .16)))
    # hat
    bx, by, tx, ty = 352, 300, 392, 84; c.save(); c.translate(bx, by); c.rotate(-.035 * ex + .012 * math.sin(v * 5)); c.translate(-bx, -by)
    L_, R_ = (264, 268), (446, 326); path = lambda: (c.move_to(*L_), c.line_to(tx, ty), c.line_to(*R_), c.curve_to(R_[0] - 30, R_[1] + 34, L_[0] + 40, L_[1] + 36, *L_), c.close_path())
    path(); src(c, INK); c.set_line_width(15); c.stroke_preserve(); src(c, (.93, .16, .50)); c.fill(); c.save(); path(); c.clip()
    for k in range(7):
        yy = 96 + k * 46; src(c, (YEL, (.25, .82, .95))[k % 2]); c.set_line_width(17); c.move_to(180, yy - 40); c.line_to(540, yy + 60); c.stroke()
    lg = C.LinearGradient(264, 0, 446, 0); lg.add_color_stop_rgba(0, 0, 0, 0, .10); lg.add_color_stop_rgba(.45, 1, 1, 1, .12); lg.add_color_stop_rgba(1, .05, 0, .1, .52); c.set_source(lg); c.paint(); c.restore()
    for k in range(11): q_ = k / 10; X = L_[0] + (R_[0] - L_[0]) * q_; Y = L_[1] + (R_[1] - L_[1]) * q_ + 27 * math.sin(math.pi * q_); src(c, INK); c.arc(X, Y, 15.5, 0, 7); c.fill()
    for k in range(11): q_ = k / 10; X = L_[0] + (R_[0] - L_[0]) * q_; Y = L_[1] + (R_[1] - L_[1]) * q_ + 27 * math.sin(math.pi * q_); src(c, (.97 - .25 * q_, .95 - .27 * q_, 1 - .22 * q_)); c.arc(X, Y, 11.5, 0, 7); c.fill()
    src(c, INK); c.arc(tx, ty, 32, 0, 7); c.fill(); src(c, YEL); c.arc(tx, ty, 26, 0, 7); c.fill(); src(c, WHT, .55); c.arc(tx - 8, ty - 9, 8, 0, 7); c.fill(); c.restore()
    # blower, behind his cheek
    c.push_group(); mx, my = 556, 846; an = -.13 - .05 * ex; c.save(); c.translate(mx, my); c.rotate(an); Ln = 26 + 158 * ex; w_ = 19
    rr_ = 17 * (1 - ex) + 7; src(c, INK); c.set_line_width(w_ + 9); c.move_to(20, 0); c.line_to(Ln, 0); c.stroke(); c.arc(Ln, -rr_, rr_ + w_ / 2 + 4, 0, 7); c.fill()
    n_ = int(Ln // 13) + 1
    for k in range(n_): src(c, ((1, .25, .55), WHT, (.25, .82, .95), YEL)[k % 4]); c.rectangle(20 + k * 13 - 1, -w_ / 2, min(14, max(0, Ln - 19 - k * 13)), w_); c.fill()
    for k in range(5): src(c, ((1, .25, .55), WHT, (.25, .82, .95), YEL, (1, .25, .55))[k]); c.arc(Ln, -rr_, (rr_ + w_ / 2) * (1 - k * .2), 0, 7); c.fill()
    src(c, INK); c.set_line_width(19); c.move_to(-8, 0); c.line_to(20, 0); c.stroke(); src(c, YEL); c.set_line_width(11); c.move_to(-8, 0); c.line_to(20, 0); c.stroke(); c.restore(); c.pop_group_to_source()
    if 'jm' not in _tv: j_ = np.zeros_like(_tv['j']); j_[:, 205:] = _tv['j'][:, :-205]; _tv['jm'] = j_
    j_ = (255 * (1 - cv2.warpAffine(_tv['jm'], M, (xr, GH), flags=cv2.INTER_LINEAR)) + .5).astype(np.uint8); st_ = C.ImageSurface.format_stride_for_width(C.FORMAT_A8, xr); b_ = np.zeros((GH, st_), np.uint8); b_[:, :xr] = j_; ms = C.ImageSurface.create_for_data(bytearray(b_.tobytes()), C.FORMAT_A8, xr, GH, st_); c.identity_matrix(); c.mask_surface(ms, 0, 0); sf.flush()
    p = np.frombuffer(bytes(sf.get_data()), np.uint8).reshape(GH, -1, 4)[:, :xr].astype(np.float32); dk = y.get('dark'); dm = .80 if not dk or v < dk else .34; o = g.copy(); o[:, :xr] = np.clip(g[:, :xr].astype(np.float32) * (1 - p[:, :, 3:] / 255) + p[:, :, 2::-1] * dm + .5, 0, 255).astype(np.uint8); return o
def tvcomp(g, M, y, u):
    v = u + y.get('u0', 0); m, _ = tvmask(); off = y.get('off'); m = cv2.warpAffine(m, M, (PW, GH), flags=cv2.INTER_LINEAR)[:, :, None]; pic = tvpic(min(v, off) if off is not None else v, y)
    if off is not None and v >= off:
        a = (v - off) / .16; q_ = np.full_like(pic, 7)
        if a < 1: hh = max(3, int(TVH * (1 - eo(a * 1.5)))); ww = TVW if a < .6 else max(6, int(TVW * (1 - (a - .6) / .4))); z = cv2.resize(pic, (ww, hh), interpolation=cv2.INTER_AREA); z = np.clip(z.astype(np.int16) + int(190 * min(1, a * 2)), 0, 255).astype(np.uint8); y0, x0 = (TVH - hh) // 2, (TVW - ww) // 2; q_[y0:y0 + hh, x0:x0 + ww] = z
        pic = q_
    H_ = np.vstack([M, [0, 0, 1]]).astype(np.float64) @ cv2.getPerspectiveTransform(np.float32([[0, 0], [TVW, 0], [TVW, TVH], [0, TVH]]), TVQ).astype(np.float64); t_ = cv2.warpPerspective(pic, H_, (PW, GH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    sm = cv2.resize((t_ * m).astype(np.uint8), (PW // 12, GH // 12), interpolation=cv2.INTER_AREA); gl = cv2.resize(cv2.GaussianBlur(sm, (0, 0), 11 * K), (PW, GH), interpolation=cv2.INTER_LINEAR); dk = y.get('dark')
    b = g.astype(np.float32) * (1 if not dk or v < dk else max(.30, 1 - .70 * (v - dk) / .05)); b = 255 - (255 - b) * (1 - .55 * gl.astype(np.float32) / 255); o = np.clip(b * (1 - m) + t_ * m, 0, 255).astype(np.uint8); return props(o, M, y, v) if y.get('hat') else o
def decode(s, n, off=0):
    sp = s.get('spd', 1); base = float(s['f'].rsplit('_', 1)[1].split('.')[0]); fr = s.get('freeze'); a = s['t'] + off - base
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{max(0, a):.4f}', '-i', f"{HERE}/{s['f']}", '-vf', f'setpts=(PTS-STARTPTS)/{sp},fps={FPS},scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=1 << 24); x = None; hold = int((fr or 0) * FPS)
    for i in range(n):
        if i == 0 or i > hold:
            b = p.stdout.read(1920 * 1080 * 3)
            if len(b) == 1920 * 1080 * 3: x = np.frombuffer(b, np.uint8).reshape(1080, 1920, 3)
        yield x
    p.kill()
def grade(s):
    x = np.arange(256) / 255; g = x ** (1 / s.get('gamma', E.get('gamma', 1.18))); k = g + s.get('con', .045) * np.sin(2 * np.pi * (g - .5)); b = s.get('blk', .035)
    return np.clip(255 * np.clip((k - b) / (1 - b), 0, 1) + .5, 0, 255).astype(np.uint8)
_l = np.array([.2126, .7152, .0722])
def frames():
    sf = C.ImageSurface(C.FORMAT_RGB24, PW, PH); c = C.Context(sf); c.scale(K, K); g = C.LinearGradient(0, 0, 0, H)
    for p, col in ((0, (1, .42, .10)), (.16, (.93, .16, .42)), (.5, (.2, .04, .3)), (.86, (.2, .04, .3)), (1, (.05, .35, .25))): g.add_color_stop_rgb(p, *col)
    c.set_source(g); c.paint(); text(c, E['title'][0], 540, 113, 86, WHT, shadow=8, maxw=940); text(c, E['title'][1], 540, 222, 112, YEL, shadow=9, maxw=960, grad=((1, .97, .6), (1, .65, .1)))
    src(c, PINK); c.rectangle(0, WY - 8, W, 8); c.rectangle(0, WY + WH_, W, 8); c.fill(); sf.flush(); base = np.frombuffer(bytes(sf.get_data()), np.uint8).reshape(PH, PW, 4).copy()
    for j, s in enumerate(S):
        n = int(round(T[j + 1] * FPS)) - int(round(T[j] * FPS)); want = [i for i in range(n) if any(abs((int(round(T[j] * FPS)) + i) / FPS - q_) < .5 / FPS for q_ in STILL)] if STILL else None
        if STILL and not want: continue
        z0, z1 = s.get('z', [1, 1.05]); cx = s['cx'] if isinstance(s['cx'], list) else [s['cx']] * 2; cy = s.get('cy', .5); yt_ = s.get('y0', 0.) * 1080; y1 = s.get('y1', 1.) * 1080 - yt_; LUT = grade(s)
        sa = s.get('sat', E.get('sat', 1.16)); SM = np.float32(np.eye(3) * sa + (1 - sa) * np.tile(_l, (3, 1)))
        for i, x in enumerate(decode(s, n)):
            if want is not None and i not in want: continue
            if s.get('js'): x = jshift(x, s['js'])
            u = i / FPS; t = T[j] + u; a = i / max(1, n - 1); z = z0 + (z1 - z0) * (eo(a) if s.get('ease') else a)
            for h in s.get('hit', []):
                if u >= h: z *= 1 + .20 * max(0, 1 - (u - h) * 3.4)
            h0 = y1 / z; w0 = h0 * W / WH_; x0 = float(np.clip((cx[0] + (cx[1] - cx[0]) * a) * 1920 - w0 / 2, 0, 1920 - w0)); y0 = yt_ + (y1 - h0) * cy; bl = 0
            for h in s.get('hit', []) + s.get('shake', []):
                if 0 <= u - h < .38: f_ = 1 - (u - h) / .38; x0 += math.sin((u - h) * 95) * w0 * .022 * f_; y0 += math.cos((u - h) * 83) * h0 * .014 * f_
            for k, dr in ((s.get('in'), 1), (s.get('out'), -1)):
                if k:
                    p = u / .11 if dr > 0 else (s['d'] - u) / .09
                    if p < 1: x0 += k * dr * w0 * .55 * (1 - p) ** 2; bl = max(bl, int(150 * K * (1 - p)))
            M = np.float32([[PW / w0, 0, -x0 * PW / w0], [0, GH / h0, -y0 * GH / h0]])
            g = cv2.warpAffine(x, M, (PW, GH), flags=cv2.INTER_LANCZOS4 if h0 < GH else cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT_101)
            if s.get('tv'): g = tvcomp(g, M, s['tv'], u)
            if s.get('blur') and u < s['blur']: g = cv2.GaussianBlur(g, (0, 0), max(.4, 26 * K * (1 - u / s['blur']) ** 1.5))
            if s.get('soft'): g = cv2.GaussianBlur(g, (0, 0), s['soft'] * K)
            if bl > 1: g = cv2.blur(g, (bl | 1, 1))
            g = cv2.transform(cv2.LUT(g, LUT), SM); b = cv2.GaussianBlur(g, (0, 0), 1.5 * K); g = cv2.addWeighted(g, 1.38, b, -.38, 0)
            for h in s.get('flash', []):
                if 0 <= u - h < .09: g = cv2.addWeighted(g, 1 - .38 * (1 - (u - h) / .09), np.full_like(g, 255), .38 * (1 - (u - h) / .09), 0)
            f = base.copy(); f[GY:GY + GH, :, 0] = g[:, :, 2]; f[GY:GY + GH, :, 1] = g[:, :, 1]; f[GY:GY + GH, :, 2] = g[:, :, 0]
            buf = bytearray(f.tobytes()); sf = C.ImageSurface.create_for_data(buf, C.FORMAT_RGB24, PW, PH); c = C.Context(sf); c.scale(K, K)
            c.save(); c.rectangle(0, WY, W, WH_); c.clip(); c.translate(0, WY); overlay(c, j, s, u, t); c.restore()
            for L in s.get('labels', []):
                if L[0] <= u < (L[3] if len(L) > 3 and L[3] else 99): lu = u - L[0]; o = L[4] if len(L) > 4 else {}; text(c, L[1], o.get('x', 540), o.get('y', 1530), o.get('s', 138), tuple(L[2]), shadow=13, maxw=o.get('w', 960), sc=back((lu + (.12 if o.get('now') else .02)) * 6.5) * (1 + .012 * math.sin(lu * 17)), rot=o.get('r', -.025))
            sf.flush(); yield t, np.frombuffer(bytes(buf), np.uint8).reshape(PH, PW, 4)
def render():
    if STILL:
        voices(int(D * SR))
        for t, f in frames(): cv2.imwrite(f'{OUT}_{t:05.2f}.png', f[:, :, :3])
        return
    col = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709']; inp = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr0', '-s', f'{PW}x{PH}', '-r', str(FPS), '-i', '-', '-i', OUT + '.wav']
    if TEST: p = subprocess.Popen(inp + ['-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '21', '-c:a', 'aac', '-shortest', OUT + '_TEST.mp4'], stdin=subprocess.PIPE)
    else:
        wh = os.environ.get('OUTS', 'both'); fc = '[0:v]scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p'; Yo = [*col, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-maxrate', '40M', '-bufsize', '80M', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', OUT + '_YT1440.mp4']; Go = [*col, '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-maxrate', '14M', '-bufsize', '28M', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT + '_IG30.mp4']
        if wh == 'yt': a_ = ['-filter_complex', fc + '[y]', '-map', '[y]', '-map', '1:a', *Yo]
        elif wh == 'ig': a_ = ['-filter_complex', fc + ',fps=30,scale=1080:1920:flags=lanczos[g]', '-map', '[g]', '-map', '1:a', *Go]
        else: a_ = ['-filter_complex', fc + ',split[y][b];[b]fps=30,scale=1080:1920:flags=lanczos[g]', '-map', '[y]', '-map', '1:a', *Yo, '-map', '[g]', '-map', '1:a', *Go]
        p = subprocess.Popen(inp + a_, stdin=subprocess.PIPE)
    for t, f in frames(): p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()
if __name__ == '__main__':
    if not STILL: sound(OUT + '.wav')
    if len(sys.argv) < 4: render()
    print('dur %.2f' % D)

import numpy as np, sys, wave
SR = 44100; DUR = 10.0; N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(7)

def sm(x):
    c = np.clip(x, 0, 1); return c * c * (3 - 2 * c)

def lp(x, a):  # one-pole lowpass, a in (0,1)
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)):
        acc += a * (x[i] - acc); y[i] = acc
    return y

def env(start, attack, decay):
    e = np.zeros(N); i0 = int(start * SR)
    n = int((attack + decay * 6) * SR); tt = np.arange(n) / SR
    seg = np.where(tt < attack, tt / max(attack, 1e-4), np.exp(-(tt - attack) / decay))
    e[i0:i0 + n] = seg[:max(0, min(n, N - i0))]
    return e

# ---------------- music bed: 124 bpm electronic groove
def beat():
    bpm = 124; b = 60 / bpm; out = np.zeros(N)
    for k in range(int(DUR / b) + 1):
        s = k * b; i0 = int(s * SR); n = int(0.35 * SR); tt = np.arange(n) / SR
        kick = np.sin(2 * np.pi * (50 * tt + 90 * (1 - np.exp(-tt * 30)) / 30)) * np.exp(-tt * 9)
        seg = slice(i0, min(N, i0 + n)); out[seg] += 0.9 * kick[:seg.stop - seg.start]
        hs = s + b / 2; j0 = int(hs * SR); m = int(0.06 * SR)
        hat = rng.standard_normal(m) * np.exp(-np.arange(m) / SR * 70)
        hat = hat - lp(hat, 0.3)
        sg = slice(j0, min(N, j0 + m)); out[sg] += 0.25 * hat[:sg.stop - sg.start]
        if k % 4 == 2:
            m2 = int(0.18 * SR); cl = rng.standard_normal(m2) * np.exp(-np.arange(m2) / SR * 22)
            cl = cl - lp(cl, 0.15); sg = slice(i0, min(N, i0 + m2)); out[sg] += 0.3 * cl[:sg.stop - sg.start]
    # bass line (A minor) on 8ths
    notes = [55, 55, 65.4, 55, 73.4, 55, 65.4, 49]
    bass = np.zeros(N)
    for k in range(int(DUR / (b / 2)) + 1):
        s = k * b / 2; i0 = int(s * SR); n = int(b / 2 * SR); tt = np.arange(n) / SR
        f = notes[k % 8]; w = np.sign(np.sin(2 * np.pi * f * tt)) * 0.5 + np.sin(2 * np.pi * f * tt)
        sg = slice(i0, min(N, i0 + n)); bass[sg] += (w * np.exp(-tt * 6))[:sg.stop - sg.start]
    out += 0.28 * lp(bass, 0.08)
    # pad
    pad = sum(np.sin(2 * np.pi * f * t + 0.3 * np.sin(2 * np.pi * 0.3 * t)) for f in [220, 261.6, 329.6])
    out += 0.05 * pad * sm(t / 1.5)
    return out

def clunk(s, amt=1.0):
    e = env(s, 0.002, 0.05)
    n = rng.standard_normal(N)
    thump = np.sin(2 * np.pi * 70 * t) * env(s, 0.002, 0.08)
    return amt * (0.5 * lp(n, 0.25) * e + 0.7 * thump)

def whoosh(s, d=0.4):
    n = rng.standard_normal(N); e = env(s, d * 0.6, d * 0.25)
    return 0.35 * lp(n, 0.06) * e

def integrate_w(fn):
    w = np.array([fn(x) for x in t]); return w, np.cumsum(w) / SR

# --------------- per-video SFX
def brakes():
    def prof(wins):
        def f(x):
            v = sm(x / 1.0)
            for s, d in wins:
                if s <= x < s + d: v *= 1 - sm((x - s) / d)
                elif s + d <= x < s + d + 0.35: v *= 0
                elif x >= s + d + 0.35: v *= sm((x - s - d - 0.35) / 0.9)
            return 16 * v
        return f
    out = np.zeros(N)
    for wins, sq in [([(2.2, 0.55), (6.0, 0.55)], 2900), ([(2.2, 1.15), (6.0, 1.15)], 1900)]:
        w, _ = integrate_w(prof(wins))
        whir = lp(rng.standard_normal(N), 0.05) * (w / 16) ** 1.5
        hum = np.sin(2 * np.pi * np.cumsum(20 + 9 * w) / SR) * (w / 16)
        out += 0.25 * whir + 0.12 * hum
        for s, d in wins:
            e = np.clip((t - s) / 0.05, 0, 1) * np.clip((s + d - t) / 0.1, 0, 1)
            vib = np.sin(2 * np.pi * np.cumsum(sq + 40 * np.sin(2 * np.pi * 7 * t)) / SR)
            out += 0.11 * vib * e
            out += clunk(s, 0.8) + clunk(s + d + 0.3, 0.4)
    return out

def engines():
    def engW(x):
        return 7 + 6 * np.exp(-((x - 2.2) ** 2) / 0.18) + 8 * np.exp(-((x - 4.4) ** 2) / 0.18) + 20 * sm((x - 5.8) / 3.2)
    w, _ = integrate_w(engW)
    f0 = 28 + 7.5 * w
    ph = 2 * np.pi * np.cumsum(f0) / SR
    inline = sum(np.sin(k * ph) / k for k in range(1, 9))
    boxer = sum(np.sin(k * ph * 0.5) / k for k in range(1, 10)) * (1 + 0.6 * np.sign(np.sin(ph * 0.25)))
    noise = lp(rng.standard_normal(N), 0.12)
    out = 0.16 * lp(inline, 0.3) + 0.14 * lp(boxer, 0.2) + 0.08 * noise * (w / 41)
    out *= 0.6 + 0.4 * (w / 41)
    for s in [2.0, 4.2, 5.8]: out += whoosh(s - 0.2, 0.5)
    out += clunk(0.05, 0.6)
    return out

def gears():
    def gearW(x):
        if x < 4.6: return 3.2 * sm(x / 1.2) * (1 + 0.6 * sm((x - 2.3) / 1.0)) * (1 - sm((x - 3.9) / 0.7))
        if x < 5.0: return 0
        return -5.5 * sm((x - 5.0) / 1.0) * (1 + 0.5 * sm((x - 7.2) / 1.2))
    w, ang = integrate_w(gearW)
    aw = np.abs(w)
    whine = np.sin(2 * np.pi * np.cumsum(180 + 90 * aw) / SR) + 0.4 * np.sin(2 * np.pi * np.cumsum(2 * (180 + 90 * aw)) / SR)
    out = 0.12 * whine * np.clip(aw / 4, 0, 1)
    # tooth clicks: one per tooth pass of gear A (24 teeth) slowed for clarity
    teeth = np.floor(np.abs(ang) * 24 / (2 * np.pi) / 2)
    idx = np.where(np.diff(teeth) != 0)[0]
    tick = np.zeros(N)
    for i in idx:
        n = int(0.012 * SR); seg = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 400)
        tick[i:i + n] += seg[:max(0, min(n, N - i))]
    out += 0.08 * (tick - lp(tick, 0.2))
    out += clunk(4.6, 0.9) + clunk(5.0, 0.7) + whoosh(4.8, 0.4)
    return out

if __name__ == '__main__':
    which = sys.argv[1]
    sfx = {'brakes': brakes, 'engines': engines, 'gears': gears}[which]()
    mix = 0.55 * beat() + 1.0 * sfx
    fade = np.clip((DUR - t) / 0.5, 0, 1) * np.clip(t / 0.05, 0, 1)
    mix *= fade
    mix /= np.max(np.abs(mix)) * 1.12
    st = np.stack([mix, mix], 1)
    with wave.open(f'out/{which}.wav', 'wb') as f:
        f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR)
        f.writeframes((st * 32767).astype(np.int16).tobytes())
    print('ok', which)

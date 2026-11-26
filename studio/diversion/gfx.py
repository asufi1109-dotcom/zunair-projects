"""Animated graphics rendered with PIL frames -> mp4 (diagram, route map, stat counters, LUT)."""
import os, re, math, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = '/workspace/projects/ef183650-e56e-4a03-b707-47a1dd883163/studio'
NAST = R + '/fonts/NastaliqVar.ttf'; NASK = R + '/fonts/NaskhVar.ttf'
GOLD = (245, 197, 66); W, H = 1920, 1080
EU = '۰۱۲۳۴۵۶۷۸۹'
def ur(d, xy, s, f, fill, stroke=0, anchor='ra'):
    d.text(xy, s, font=f, fill=fill, anchor=anchor, direction='rtl', language='ur', stroke_width=stroke, stroke_fill=(0, 0, 0))
def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def enc(frames_dir, out, fps=30):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(fps), '-i', f'{frames_dir}/%04d.png', '-c:v', 'libx264', '-preset', 'veryfast',
                    '-crf', '18', '-pix_fmt', 'yuv420p', out], check=True)
    subprocess.run(['rm', '-rf', frames_dir])

def bg_paper():
    im = Image.new('RGB', (W, H), (18, 28, 38)); d = ImageDraw.Draw(im)
    for y in range(0, H, 6): d.line([(0, y), (W, y)], fill=(20, 31, 42))
    return im

def diagram(out, D):
    """Top-down: river, tunnel bypass draws, cofferdams drop, middle dries, water flows via tunnel."""
    fd = out + '_f'; os.makedirs(fd, exist_ok=True)
    fL = ImageFont.truetype(NAST, 50); N = int(D * 30)
    base = bg_paper()
    # mountains (both banks)
    bd = ImageDraw.Draw(base)
    bd.rectangle([0, 0, W, 330], fill=(92, 72, 52)); bd.rectangle([0, 750, W, H], fill=(92, 72, 52))
    for k in range(0, W, 90):
        bd.polygon([(k, 330), (k + 45, 250 + (k * 37) % 60), (k + 90, 330)], fill=(108, 86, 62))
        bd.polygon([(k, 750), (k + 45, 820 + (k * 53) % 60), (k + 90, 750)], fill=(108, 86, 62))
    riv = [330, 750]; x1, x2 = 760, 1160
    tun = [(560, 540), (560, 300), (620, 170), (960, 120), (1300, 170), (1360, 300), (1360, 540)]
    for i in range(N):
        t = i / 30; im = base.copy(); d = ImageDraw.Draw(im)
        dry = ease((t - 3.2) / 1.0)
        # river body
        d.rectangle([0, 360, W, 720], fill=(40, 110, 160))
        if dry > 0:
            c = tuple(int(a + (b - a) * dry) for a, b in zip((40, 110, 160), (196, 168, 120)))
            d.rectangle([x1, 360, x2, 720], fill=c)
        # tunnel draw
        tp = ease((t - 0.6) / 1.6)
        pts = []
        L = len(tun) - 1
        for k in range(L):
            for s in range(20):
                u = (k + s / 20) / L
                if u > tp: break
                a, b = tun[k], tun[k + 1]; pts.append((a[0] + (b[0] - a[0]) * s / 20, a[1] + (b[1] - a[1]) * s / 20))
        if len(pts) > 1:
            d.line(pts, fill=(30, 30, 30), width=64, joint='curve'); d.line(pts, fill=(40, 110, 160) if t > 3.4 else (70, 70, 70), width=46, joint='curve')
        # cofferdams
        cd = ease((t - 2.2) / 0.6)
        if cd > 0:
            for x in (x1 - 40, x2):
                h = int(360 * cd); d.rectangle([x, 360, x + 40, 360 + h], fill=(150, 150, 150), outline=(60, 60, 60), width=4)
        # flowing dashes
        for k in range(14):
            px = (k * 150 + t * 260) % (W + 150) - 75
            if dry > 0.5 and x1 - 40 <= px <= x2 + 40: continue
            d.line([(px, 540), (px + 60, 540)], fill=(220, 240, 255), width=8)
        if t > 3.4:
            for k in range(6):
                u = ((k / 6) + t * 0.25) % 1; seg = u * L; kk = int(seg); fr = seg - kk
                a, b = tun[kk], tun[min(kk + 1, L)]; p = (a[0] + (b[0] - a[0]) * fr, a[1] + (b[1] - a[1]) * fr)
                d.ellipse([p[0] - 9, p[1] - 9, p[0] + 9, p[1] + 9], fill=(220, 240, 255))
        # labels
        if t > 0.3: ur(d, (1880, 560), 'دریائے سندھ', fL, (255, 255, 255), 3)
        if tp > 0.9: ur(d, (1080, 30), 'ڈائیورژن سرنگ', fL, GOLD, 3)
        if cd > 0.9: ur(d, (x1 - 10, 760), 'کوفر ڈیم', fL, (255, 255, 255), 3); ur(d, (x2 + 160, 760), 'کوفر ڈیم', fL, (255, 255, 255), 3)
        if dry > 0.8: ur(d, (x2 - 20, 490), 'خشک جگہ', fL, (60, 30, 0), 0)
        im.save(f'{fd}/{i:04d}.png')
    enc(fd, out)

def route(out, D):
    """Schematic route along the Indus: Chilas -> Diamer Bhasha -> Dasu -> Tarbela (line grows, dots pop)."""
    fd = out + '_f'; os.makedirs(fd, exist_ok=True)
    fL = ImageFont.truetype(NAST, 54); fS = ImageFont.truetype(NAST, 40); N = int(D * 30)
    base = bg_paper(); bd = ImageDraw.Draw(base)
    for k in range(0, W, 120): bd.line([(k, 0), (k, H)], fill=(28, 40, 52), width=2)
    for k in range(0, H, 120): bd.line([(0, k), (W, k)], fill=(28, 40, 52), width=2)
    P = [(1050, 120), (1010, 260), (1080, 400), (980, 560), (1040, 720), (960, 880), (1000, 1000)]
    stops = [(0.05, 'چلاس', None), (0.22, 'دیامر بھاشا ڈیم', GOLD), (0.55, 'داسو ڈیم', GOLD), (0.98, 'تربیلا ڈیم', (255, 255, 255))]
    def at(u):
        seg = u * (len(P) - 1); k = min(int(seg), len(P) - 2); fr = seg - k
        return (P[k][0] + (P[k + 1][0] - P[k][0]) * fr, P[k][1] + (P[k + 1][1] - P[k][1]) * fr)
    for i in range(N):
        t = i / 30; im = base.copy(); d = ImageDraw.Draw(im); g = ease(t / 3.0)
        pts = [at(u / 200) for u in range(int(200 * g) + 1)]
        if len(pts) > 1: d.line(pts, fill=(60, 150, 220), width=18, joint='curve')
        for u, name, col in stops:
            if g >= u:
                p = at(u); s = ease((t - u * 3.0) / 0.3)
                r = 10 + 12 * s if col else 10
                d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=col or (200, 200, 200), outline=(0, 0, 0), width=3)
                ur(d, (p[0] - 50, p[1] - 40), name, fL if col else fS, col or (220, 220, 220), 3)
        if g > 0.56:
            a, b = at(0.22), at(0.55); m = ((a[0] + b[0]) / 2 + 80, (a[1] + b[1]) / 2)
            ur(d, (m[0] + 230, m[1] - 30), '۷۴ کلومیٹر', fS, (255, 255, 255), 3)
        ur(d, (1860, 60), 'دریائے سندھ', fL, (60, 150, 220), 3)
        ur(d, (1860, 140), 'شمال', fS, (200, 200, 200), 2)
        im.save(f'{fd}/{i:04d}.png')
    enc(fd, out)

def to_eu(s): return ''.join(EU[int(c)] if c.isdigit() else c for c in s)
def counter(prefix, num, label, frames=24):
    """Stat card PNG frames (transparent) top-right; number counts up if numeric. Returns pattern path."""
    os.makedirs(prefix, exist_ok=True)
    m = re.match(r'^([\d,\.]+)(.*)$', num.strip()); fN = ImageFont.truetype(NAST, 100); fL = ImageFont.truetype(NAST, 50)
    for i in range(frames + 1):
        p = ease(i / frames)
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        dx = int((1 - p) * 500)
        d.rectangle([1100 + dx, 60, W + dx, 360], fill=(8, 20, 30, 190)); d.rectangle([1905 + dx, 60, W + dx, 360], fill=GOLD + (255,))
        if m:
            raw = m.group(1).replace(',', ''); val = float(raw)
            cur = val * p; txt = (f'{cur:.{len(raw.split(".")[1])}f}' if '.' in raw else str(int(round(cur))))
            s = to_eu(txt) + m.group(2)
        else: s = to_eu(num)
        ur(d, (1860 + dx, 60), s, fN, GOLD + (255,), 3); ur(d, (1860 + dx, 235), label, fL, (255, 255, 255, 255), 2)
        im.save(f'{prefix}/{i:02d}.png')
    return f'{prefix}/%02d.png'

def caption_png(path, text):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = ImageFont.truetype(NAST, 50)
    w = d.textlength(text, font=f, direction='rtl', language='ur')
    d.rounded_rectangle([W / 2 - w / 2 - 36, 935, W / 2 + w / 2 + 36, 1050], 18, fill=(0, 0, 0, 150))
    ur(d, (W / 2, 940), text, f, (255, 255, 255, 255), 2, anchor='ma'); im.save(path); return path

def make_lut(path):
    """Teal-orange documentary LUT (.cube, 17^3)."""
    n = 17; L = ['TITLE "teal_orange"', f'LUT_3D_SIZE {n}']
    for b in range(n):
        for g in range(n):
            for r in range(n):
                R_, G_, B_ = r / (n - 1), g / (n - 1), b / (n - 1)
                lum = 0.3 * R_ + 0.59 * G_ + 0.11 * B_
                sh = (1 - lum) ** 2; hi = lum ** 2
                R2 = R_ + 0.05 * hi - 0.03 * sh; G2 = G_ + 0.01 * hi + 0.01 * sh; B2 = B_ - 0.05 * hi + 0.05 * sh
                c = lambda x: 0.5 + (x - 0.5) * 1.06
                L.append(' '.join(f'{max(0, min(1, c(v))):.4f}' for v in (R2, G2, B2)))
    open(path, 'w').write('\n'.join(L) + '\n')

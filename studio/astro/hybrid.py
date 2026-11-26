"""Hybrid chapter builder: ffmpeg for clip shots (+PIL Urdu text), Remotion only for graphic shots.
usage: python3 hybrid.py c02 [--graphics-only|--clips-only|--assemble]
Each segment is cached in work/cXX/; delete a segment file to rebuild only that piece."""
import json, os, sys, math, subprocess, copy
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from concurrent.futures import ThreadPoolExecutor
FPS = 30; LEAD = 0.25
ROOT = os.path.dirname(os.path.abspath(__file__)); PUB = f'{ROOT}/rem/public'
NAST = f'{PUB}/NastaliqVar.ttf'
COL = {'gold': (245, 197, 66), 'red': (229, 57, 45), 'copper': (217, 130, 75), 'blue': (127, 209, 255), 'white': (255, 255, 255)}
GRAPH = {'map', 'counter', 'progress', 'news', 'compare', 'timeline', 'quote', 'title'}
ENC = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', '30', '-video_track_timescale', '15360']

def F(t): return int(math.floor((t + LEAD) * FPS + 0.5))
def font(sz): return ImageFont.truetype(NAST, sz, layout_engine=ImageFont.Layout.RAQM)

def text_layer(txt, sz, fill, W=1920, H=1080, pos='center', box=None, shadow=True, under=None, lower=False):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); f = font(sz); d = ImageDraw.Draw(im)
    maxw = 1700
    while d.textlength(txt, font=f, direction='rtl') > maxw and sz > 50:
        sz -= 6; f = font(sz)
    bb = d.textbbox((0, 0), txt, font=f, direction='rtl')
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    if lower:
        x = W - tw - 100; y = H - 90 - th - 40
    else:
        x = (W - tw) // 2; y = (H - th) // 2 if pos == 'center' else H - 130 - th
    if box is not None:
        pad = 40
        d.rounded_rectangle([x - pad, y - 24 + bb[1], x + tw + pad, y + th + 34 + bb[1]], 18, fill=box)
    if lower:
        d.rectangle([x - 40, y - 16 + bb[1], W, y + th + 28 + bb[1]], fill=(14, 22, 32, 235))
        d.rectangle([W - 14, y - 16 + bb[1], W, y + th + 28 + bb[1]], fill=COL['gold'] + (255,))
    if shadow and box is None and not lower:
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((x - bb[0], y - bb[1] + 6), txt, font=f, fill=(0, 0, 0, 230), direction='rtl')
        im = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)), im); d = ImageDraw.Draw(im)
    d.text((x - bb[0], y - bb[1]), txt, font=f, fill=fill, direction='rtl')
    if under:
        uy = y + th + 22
        d.rounded_rectangle([x + tw * 0.1, uy, x + tw * 0.9, uy + 12], 6, fill=under)
    return im

def tag_layer():
    p = '/tmp/tag.png'
    if not os.path.exists(p):
        im = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0)); f = font(30); d = ImageDraw.Draw(im)
        t = 'علامتی تصویر'; w = d.textlength(t, font=f, direction='rtl')
        d.text((1920 - 36 - w + 2, 1080 - 78 + 2), t, font=f, fill=(0, 0, 0, 200), direction='rtl')
        d.text((1920 - 36 - w, 1080 - 78), t, font=f, fill=(255, 255, 255, 215), direction='rtl')
        im.save(p)
    return p

def overlay_png(s, path):
    txt = s.get('text'); m = s.get('mode') or 'under'; c = COL.get(s.get('color') or 'gold', COL['gold'])
    if not txt: return None
    if m == 'big': im = text_layer(txt, 150, c + (255,))
    elif m == 'box': im = text_layer(txt, 120, (14, 22, 32, 255), box=c + (245,))
    elif m == 'typer': im = text_layer(txt, 84, (255, 255, 255, 255), pos='bottom')
    elif m == 'lower': im = text_layer(txt, 54, (255, 255, 255, 255), lower=True, shadow=False)
    else: im = text_layer(txt, 112 if len(txt) <= 28 else 92, (255, 255, 255, 255), under=c + (255,))
    im.save(path); return path

def clip_seg(s, a, b, out, k):
    if os.path.exists(out) and os.path.getsize(out) > 1000: return
    n = b - a; src = f"{PUB}/{s['src']}"; fr = (s.get('from') or 0) / FPS
    ov = overlay_png(s, out.replace('.mp4', '.png'))
    at = max(0.0, (F(s.get('at', s['t'])) - a) / FPS)
    dark = 0.7 if ov else 0.88
    dx, dy = (64, 36) if k % 2 == 0 else (-64, -36)
    x0 = 64 if dx < 0 else 0; y0 = 36 if dy < 0 else 0
    vf = (f"[0:v]scale=1984:1116:flags=bicubic,crop=1920:1080:x='{x0}+{dx}*n/{n}':y='{y0}+{dy}*n/{n}',"
          f"colorchannelmixer=rr={dark}:gg={dark}:bb={dark},eq=contrast=1.06:saturation=1.1,setsar=1[v0];[v0][1:v]overlay=0:0[v1]")
    ins = ['-stream_loop', '-1', '-ss', f'{fr:.3f}', '-i', src, '-loop', '1', '-i', f'{PUB}/vignette.png']
    last = 'v1'; idx = 2
    if ov:
        ins += ['-loop', '1', '-i', ov]
        vf += f";[{idx}:v]format=rgba,fade=in:st={at:.3f}:d=0.2:alpha=1[t];[{last}][t]overlay=0:0[v{idx}]"; last = f'v{idx}'; idx += 1
    if s.get('tag'):
        ins += ['-loop', '1', '-i', tag_layer()]
        vf += f";[{last}][{idx}:v]overlay=0:0[v{idx}]"; last = f'v{idx}'; idx += 1
    cmd = ['ffmpeg', '-v', 'error', '-y', '-threads', '2'] + ins + ['-filter_complex', vf, '-map', f'[{last}]', '-frames:v', str(n), '-an'] + ENC + [out]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print('clip fail', out, r.stderr[-400:], flush=True)

def shift(o, dt):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ('t', 'at', 'ut') and isinstance(v, (int, float)): o[k] = round(v + dt, 4)
            elif k == 'cam' and isinstance(v, list):
                for c in v:
                    if isinstance(c, list) and c and isinstance(c[0], (int, float)): c[0] = round(c[0] + dt, 4)
            else: shift(v, dt)
    elif isinstance(o, list):
        for v in o: shift(v, dt)

def layout(cid):
    P = json.load(open(f'{ROOT}/props/{cid}.json'))
    shots = P['shots']; dur = P['dur']
    total = math.ceil((LEAD + dur + 0.5) * FPS)
    st = [0] + [max(0, F(s['t'])) for s in shots[1:]]
    segs = []
    for i, s in enumerate(shots):
        a = st[i]; b = st[i + 1] if i + 1 < len(shots) else total
        if b > a: segs.append((i, s, a, b))
    return P, segs, total

def graphics(cid, P, segs):
    W = f'{ROOT}/work/{cid}'; out = f'{W}/graphics.mp4'
    G = [x for x in segs if x[1].get('type') in GRAPH]
    if not G or (os.path.exists(out) and os.path.getsize(out) > 1000): return G
    gs = []; cur = 0
    for i, s, a, b in G:
        s2 = copy.deepcopy(s); s2.pop('src', None); s2.pop('tag', None)
        dt = (cur - a) / FPS
        shift(s2, dt)
        s2['t'] = cur / FPS - LEAD + 1e-4
        gs.append(s2); cur += b - a
    props = {'dur': cur / FPS, 'shots': gs, 'sfx': [], 'ticks': [], 'vo': None}
    pj = f'{W}/gprops.json'; json.dump(props, open(pj, 'w'), ensure_ascii=False)
    r = subprocess.run(['npx', 'remotion', 'render', '/tmp/nkf', 'Chapter', f'{W}/g_raw.mp4', f'--props={pj}', '--concurrency=2', '--crf=16', '--log=error', '--muted', f'--frames=0-{cur - 1}'], cwd=f'{ROOT}/rem', capture_output=True, text=True)
    if r.returncode: print('graphics fail', r.stderr[-800:], flush=True); return G
    os.replace(f'{W}/g_raw.mp4', out)
    return G

def assemble(cid, P, segs, total):
    W = f'{ROOT}/work/{cid}'; parts = []
    G = [x for x in segs if x[1].get('type') in GRAPH]
    goff = {}; cur = 0
    for i, s, a, b in G: goff[i] = cur; cur += b - a
    for i, s, a, b in segs:
        p = f'{W}/s{i:03d}.mp4'
        if s.get('type') in GRAPH and not (os.path.exists(p) and os.path.getsize(p) > 1000):
            o = goff[i]
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{W}/graphics.mp4', '-vf', f'trim=start_frame={o}:end_frame={o + b - a},setpts=PTS-STARTPTS,fps=30', '-frames:v', str(b - a), '-an'] + ENC + [p])
        parts.append(p)
    lst = f'{W}/list.txt'; open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', f'{W}/video.mp4'])
    # audio: VO + SFX + key ticks, mixed in numpy at 48k
    SR = 48000; N = int(total / FPS * SR) + SR
    mix = np.zeros((N, 2), np.float32)
    def load(p):
        x, sr = sf.read(p, dtype='float32', always_2d=True)
        if sr != SR:
            x2 = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
            x = np.frombuffer(x2, np.float32).reshape(-1, 2)
        if x.shape[1] == 1: x = np.repeat(x, 2, 1)
        return x[:, :2]
    cache = {}
    def add(name, frame, vol):
        if name not in cache: cache[name] = load(f'{PUB}/{name}')
        x = cache[name]; o = int(frame / FPS * SR); e = min(N, o + len(x))
        if o < N: mix[o:e] += x[:e - o] * vol
    add(P['vo'], F(0), 1.0)
    for n, t, v in P.get('sfx', []): add(f'{n}.wav', max(0, F(t) - 2), v)
    for t in P.get('ticks', []): add('key.wav', max(0, t), 0.28)
    mix = mix[:int(total / FPS * SR)]
    pk = np.abs(mix).max()
    if pk > 0.98: mix *= 0.98 / pk
    sf.write(f'{W}/audio.wav', mix, SR)
    out = f'{ROOT}/chapters/{cid}.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{W}/video.mp4', '-i', f'{W}/audio.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out])
    return out

if __name__ == '__main__':
    cid = sys.argv[1]; mode = sys.argv[2] if len(sys.argv) > 2 else 'all'
    os.makedirs(f'{ROOT}/work/{cid}', exist_ok=True); os.makedirs(f'{ROOT}/chapters', exist_ok=True)
    P, segs, total = layout(cid)
    if mode in ('all', '--graphics-only'): graphics(cid, P, segs)
    if mode in ('all', '--clips-only'):
        C = [x for x in segs if x[1].get('type') not in GRAPH]
        with ThreadPoolExecutor(int(os.environ.get('CJ', '1'))) as ex:
            list(ex.map(lambda x: clip_seg(x[1], x[2], x[3], f'{ROOT}/work/{cid}/s{x[0]:03d}.mp4', x[0]), C))
    if mode in ('all', '--assemble'): print(assemble(cid, P, segs, total), flush=True)

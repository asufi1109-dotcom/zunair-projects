"""Gwadar-style build (clip per sentence, pan, 0.25 s fades, chapter cards, gold stats, subscribe). usage: build.py [fetch|render|final]"""
import json, os, re, subprocess, sys, urllib.parse
from PIL import Image, ImageDraw, ImageFont
from concurrent.futures import ThreadPoolExecutor
R = '/workspace/projects/ef183650-e56e-4a03-b707-47a1dd883163/studio'
A = R + '/astro'; PUB = A + '/rem/public'
NAST = R + '/fonts/NastaliqVar.ttf'; NASK = R + '/fonts/NaskhVar.ttf'
os.chdir(A)
C = json.load(open('script_chapters.json')); SE = json.load(open('sents.json'))
if os.path.exists('shots_auto.json'):
    _A = {x['i']: x for x in json.load(open('shots_auto.json'))}
    S = {i: (_A.get(i, {}).get('v') or ['q:earth from space']) for i in range(len(SE))}
    STAT = {i: tuple(x['stat'][:2]) for i, x in _A.items() if x.get('stat') and len(x['stat']) >= 2 and str(x['stat'][0]).strip()}
    LOW = {i: x['low'] for i, x in _A.items() if x.get('low')}
    TAG = {i for i, x in _A.items() if x.get('tag')}
    n = len(SE); SUB = {max(1, n // 12), int(n * 0.4), int(n * 0.7), n - 1}
else:
    from shots import S, STAT, LOW, TAG, SUB
def dur(f): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout or 0)
GAP = 0.35
off = {}; t = 0
for c in C: off[c['id']] = t; t += dur(f"tts/{c['id']}.wav") + GAP
TOTAL = t
for x in SE: x['T'] = off[x['c']] + x['t']
times = [x['T'] for x in SE] + [TOTAL]; times[0] = 0

QF = 'qmap.json'; QM = json.load(open(QF)) if os.path.exists(QF) else {}
used = set(open(R + '/work/used_clips.txt').read().split()) if os.path.exists(R + '/work/used_clips.txt') else set()
def fetch(q):
    name = 'p_a_' + re.sub(r'[^a-z0-9]+', '_', q.lower())[:40] + '.mp4'
    if os.path.exists(f'{PUB}/{name}') and os.path.getsize(f'{PUB}/{name}') > 50000: return q, name
    try:
        d = json.loads(subprocess.run(['curl', '-s', '--max-time', '40', '-H', 'Authorization: x', 'https://api.pexels.com/videos/search?' + urllib.parse.urlencode({'query': q, 'per_page': 15, 'orientation': 'landscape'})], capture_output=True, text=True).stdout)
    except Exception: return q, None
    for v in d.get('videos', []):
        if str(v['id']) in used or v['duration'] < 5: continue
        fs = [f for f in v['video_files'] if f.get('width') and 1900 <= f['width'] <= 2600]
        if not fs: continue
        used.add(str(v['id'])); QM[q] = v['id']
        tmp = f'/workspace/work/dl_{v["id"]}.mp4'
        subprocess.run(['curl', '-sL', '--max-time', '150', '-o', tmp, min(fs, key=lambda f: f['width'])['link']])
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '0.3', '-t', '8', '-i', tmp, '-an', '-vf', 'scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30', '-threads', '1', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', f'{PUB}/{name}'])
        try: os.remove(tmp)
        except Exception: pass
        return q, name if os.path.exists(f'{PUB}/{name}') else None
    return q, None

def ur(d, xy, s, f, fill, stroke=0, anchor='ra'):
    d.text(xy, s, font=f, fill=fill, anchor=anchor, direction='rtl', language='ur', stroke_width=stroke, stroke_fill=(0, 0, 0, 220))
def chapter_png(i, num, title):
    im = Image.new('RGBA', (1920, 1080), (0, 0, 0, 150)); d = ImageDraw.Draw(im)
    ur(d, (1780, 330), num, ImageFont.truetype(NAST, 64), (245, 197, 66, 255))
    d.rectangle([1780 - 420, 470, 1780, 478], fill=(245, 197, 66, 255))
    ur(d, (1780, 520), title, ImageFont.truetype(NAST, 96), (255, 255, 255, 255), stroke=2)
    p = f'ov/{i:03d}c.png'; im.save(p); return p
def stat_png(i, n, l):
    im = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    num_is_urdu = bool(re.search(r'[\u0600-\u06FF]', n))
    fN = ImageFont.truetype(NAST if num_is_urdu else NASK, 104 if num_is_urdu else 120); fL = ImageFont.truetype(NAST, 54)
    d.rectangle([1040, 690, 1920, 1010], fill=(8, 20, 30, 180)); d.rectangle([1905, 690, 1920, 1010], fill=(245, 197, 66, 255))
    if num_is_urdu: ur(d, (1860, 700), n, fN, (245, 197, 66, 255), stroke=3)
    else: d.text((1860, 712), n, font=fN, fill=(245, 197, 66, 255), anchor='ra', stroke_width=3, stroke_fill=(0, 0, 0, 255))
    ur(d, (1860, 880), l, fL, (255, 255, 255, 255), stroke=2)
    p = f'ov/{i:03d}s.png'; im.save(p); return p
def low_png(i, txt):
    im = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = ImageFont.truetype(NAST, 58)
    w = d.textlength(txt, font=f, direction='rtl')
    d.rectangle([1920 - w - 160, 860, 1920, 990], fill=(10, 22, 34, 225)); d.rectangle([1905, 860, 1920, 990], fill=(245, 197, 66, 255))
    ur(d, (1860, 870), txt, f, (255, 255, 255, 255))
    p = f'ov/{i:03d}l.png'; im.save(p); return p
def tag_png():
    p = 'ov/tag.png'
    if not os.path.exists(p):
        im = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = ImageFont.truetype(NAST, 32)
        ur(d, (1884, 1000), 'علامتی تصویر', f, (255, 255, 255, 220), stroke=2); im.save(p)
    return p
BAB = ['باب ' + ''.join('۰۱۲۳۴۵۶۷۸۹'[int(d)] for d in str(k)) for k in range(1, 21)]
ENC = ['-c:v', 'libx264', '-preset', 'veryfast', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-crf', '18', '-r', '30', '-an']

def jobs(Q):
    J = []
    for i, x in enumerate(SE):
        a, b = times[i], times[i + 1]; srcs = S[i]
        n = len(srcs) if b - a > 4.5 else 1
        cuts = [a + (b - a) * k / n for k in range(n)] + [b]
        for k in range(n):
            s = srcs[k]; fr = 0.0
            ai = s.startswith('ai:')
            if ':' in s and not s.startswith('q:') and not ai: s, fr = s.split(':'); fr = float(fr)
            stock = s.startswith('q:') or ai
            f = ('AI:' + s[3:]) if ai else (Q.get(s[2:]) if stock else s + '.mp4')
            ovs = []
            if k == 0 and x['k'] == 0 and x['c'] != 'c01': ovs.append(chapter_png(i, BAB[int(x['c'][1:]) - 1], C[int(x['c'][1:]) - 1]['title']))
            elif k == 0 and i in STAT: ovs.append(stat_png(i, *STAT[i]))
            if k == 0 and i in LOW: ovs.append(low_png(i, LOW[i]))
            if (stock and i in TAG) or (f or '').startswith('AI:'): ovs.append(tag_png())
            J.append(dict(id=f'{i:03d}{k}', src=f, fr=fr, a=cuts[k], b=cuts[k + 1], ovs=ovs, sub=(i in SUB and k == n - 1), dirn=1 if (i + k) % 2 else -1, n=len(J)))
    return J

def render(j):
    out = f"seg/{j['id']}.mp4"
    if os.path.exists(out + '.ok'): return
    D = j['b'] - j['a']; ph = (j['n'] * 1.37) % 6.28; dr = j['dirn']
    fin = f"fade=in:st=0:d=0.2,fade=out:st={max(0, D - 0.2):.3f}:d=0.2"
    if j['src'] and j['src'].startswith('AI:'):
        img = f"{A}/ai/{j['src'][3:]}.png"; N = int(D * 30) + 2
        inp = ['-loop', '1', '-framerate', '30', '-t', f'{D:.3f}', '-i', img]
        z0, z1 = (1.0, 1.12) if dr > 0 else (1.12, 1.0)
        fc = (f"[0:v]scale=3840:2160:flags=lanczos,zoompan=z='{z0}+({z1}-{z0})*on/{N}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps=30,"
              f"eq=saturation=1.05,trim=0:{D:.3f},setpts=PTS-STARTPTS,{fin}[v0]")
    else:
        src = f"{PUB}/{j['src']}" if j['src'] else f'{PUB}/r_a_earth.mp4'
        cd = max(1, dur(src) - j['fr']); sp = min(1.5, max(1.0, D / cd))
        inp = ['-stream_loop', '-1', '-ss', f"{j['fr']:.2f}", '-i', src]
        if os.path.basename(src).startswith('r_a_'):
            # low-quality / logo clip -> small floating screen, slides in from top or right
            if (j['n'] // 2) % 2: ex = f"(W-w)/2+(W)*pow(max(0,1-t/0.5),2)"; ey = "(H-h)/2"
            else: ex = "(W-w)/2"; ey = f"(H-h)/2-(H)*pow(max(0,1-t/0.5),2)"
            fx = f"{ex}+10*sin(2*PI*t/6+{ph:.2f})"; fy = f"{ey}+12*sin(2*PI*t/4.5+{ph:.2f})"
            fc = (f"[0:v]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,setpts={sp}*PTS,fps=30,trim=0:{D:.3f},setpts=PTS-STARTPTS,split[b0][f0];"
                  f"[b0]scale=384:216,boxblur=12:2,scale=1920:1080,eq=brightness=-0.2:saturation=0.7[bg];"
                  f"[f0]scale=1360:765:flags=lanczos,eq=saturation=1.08:contrast=1.04,format=rgba,pad=1372:777:6:6:color=white@0.9,"
                  f"pad=1452:857:40:40:color=black@0,split[fg][sh0];"
                  f"[sh0]colorchannelmixer=rr=0:gg=0:bb=0:aa=0.55,boxblur=18:2[sh];"
                  f"[fg]rotate=a='0.006*sin(2*PI*t/5.5+{ph:.2f})':c=none:ow=iw:oh=ih[fr];"
                  f"[bg][sh]overlay=x='{fx}+14':y='{fy}+18'[bs];[bs][fr]overlay=x='{fx}':y='{fy}',format=yuv420p,{fin}[v0]")
        else:
            z = (f"scale=2016:1134:force_original_aspect_ratio=increase,crop=2016:1134,setpts={sp}*PTS,fps=30,"
                 f"crop=1920:1080:x='48+{dr}*48*t/{D:.3f}':y='27',eq=saturation=1.08:contrast=1.04")
            fc = f"[0:v]{z},trim=0:{D:.3f},setpts=PTS-STARTPTS,{fin}[v0]"
    last = 'v0'; n = 1
    for o in j['ovs']:
        inp += ['-loop', '1', '-t', f'{D:.3f}', '-i', o]
        fc += f";[{n}:v]format=rgba,fade=in:st=0.05:d=0.3:alpha=1[o{n}];[{last}][o{n}]overlay=0:0[v{n}]"; last = f'v{n}'; n += 1
    if j['sub']:
        inp += ['-i', R + '/overlays/subscribe.mov']; st = max(0, D - 4.2)
        fc += f";[{n}:v]setpts=PTS+{st:.3f}/TB[s];[{last}][s]overlay=0:0:eof_action=pass[v{n}]"; last = f'v{n}'; n += 1
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '2', *inp, '-filter_complex', fc, '-map', f'[{last}]', '-t', f'{D:.3f}', *ENC, out + '.tmp.mp4'], capture_output=True, text=True)
    if r.returncode: print('ERR', j['id'], r.stderr[-300:], flush=True); return
    os.rename(out + '.tmp.mp4', out); open(out + '.ok', 'w').close()

if __name__ == '__main__':
    os.makedirs('ov', exist_ok=True); os.makedirs('seg', exist_ok=True); os.makedirs('final', exist_ok=True)
    mode = sys.argv[1] if len(sys.argv) > 1 else 'all'
    qs = sorted({s[2:] for v in S.values() for s in v if s.startswith('q:')})
    with ThreadPoolExecutor(4) as ex: Q = dict(ex.map(fetch, qs))
    json.dump(QM, open(QF, 'w'))
    with open(R + '/work/used_clips.txt', 'a') as f: f.write(''.join(f'{v}\n' for v in QM.values()))
    print('missing stock:', [q for q, v in Q.items() if not v], flush=True)
    if mode == 'fetch': sys.exit()
    J = jobs(Q)
    with ThreadPoolExecutor(2) as ex: list(ex.map(render, J))
    print('segments', sum(os.path.exists(f"seg/{j['id']}.mp4.ok") for j in J), '/', len(J), flush=True)
    open('seg_list.txt', 'w').write(''.join(f"file 'seg/{j['id']}.mp4'\n" for j in J))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'seg_list.txt', '-c', 'copy', '/tmp/astro_v.mp4'], check=True)
    # voice: chapters with gaps
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-t', str(GAP), '-i', 'anullsrc=r=48000:cl=mono', 'final/gap.wav'])
    open('vo_list.txt', 'w').write(''.join(f"file 'tts/{c['id']}.wav'\nfile 'final/gap.wav'\n" for c in C))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'vo_list.txt', '-af', 'loudnorm=I=-15:TP=-1.5', '-ar', '48000', '-ac', '1', 'final/voice.wav'], check=True)
    ch = [off[c['id']] for c in C[1:]]
    inp = ['-i', '/tmp/astro_v.mp4', '-i', 'final/voice.wav']; sx = []
    for k, t in enumerate(ch):
        inp += ['-i', R + '/sfx/whoosh.wav']; ms = int(max(0, t - 0.2) * 1000); sx.append(f'[{2 + k}:a]adelay={ms}|{ms},volume=0.5[x{k}]')
    fc = ';'.join(sx) + ';[1:a]aformat=channel_layouts=stereo[v];[v]' + ''.join(f'[x{k}]' for k in range(len(ch))) + f'amix=inputs={1 + len(ch)}:normalize=0:duration=first,alimiter=limit=0.95[a]'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *inp, '-filter_complex', fc, '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', f'{TOTAL:.3f}', '/tmp/astro_full.mp4'], check=True)
    import shutil; shutil.copy('/tmp/astro_full.mp4', 'final/Pakistani-Astronaut-Full.mp4')
    print('done', TOTAL, flush=True)

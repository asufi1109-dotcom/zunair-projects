"""River-diversion build: every editing technique.
usage: build_div.py fetch | render [maxT] | final [maxT] | all
shots.json: [{"i":0,"v":["q:...","ai:name","y:VID:sec","g:diagram","g:route","split:q:a|q:b","v:query"],"stat":["4500","میگاواٹ"],"hit":true,"tag":false}]
"""
import json, os, re, subprocess, sys, urllib.parse, math
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
R = '/workspace/projects/ef183650-e56e-4a03-b707-47a1dd883163/studio'
A = R + '/diversion'; os.chdir(A); sys.path.insert(0, A)
import gfx
NAST = R + '/fonts/NastaliqVar.ttf'
C = json.load(open('script_chapters.json')); SE = json.load(open('sents.json'))
SH = {x['i']: x for x in json.load(open('shots.json'))}
for d in ('clips', 'seg', 'ov', 'gfx', 'final'): os.makedirs(d, exist_ok=True)
if not os.path.exists('teal_orange.cube'): gfx.make_lut('teal_orange.cube')
def dur(f): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout or 0)
GAP = 0.45
off = {}; t = 0
for c in C: off[c['id']] = t; t += dur(f"tts/{c['id']}.wav") + GAP
TOTAL = t
for x in SE: x['T'] = off[x['c']] + x['t']
times = [x['T'] for x in SE] + [TOTAL]; times[0] = 0
n = len(SE); SUB = {max(2, n // 14), int(n * 0.45), int(n * 0.72), n - 1}

# ---------- stock fetch (Pexels) ----------
QF = 'qmap.json'; QM = json.load(open(QF)) if os.path.exists(QF) else {}
UF = R + '/work/used_clips.txt'
used = set(open(UF).read().split()) if os.path.exists(UF) else set()
def fetch(q, vertical=False):
    name = ('v_' if vertical else 'p_') + re.sub(r'[^a-z0-9]+', '_', q.lower())[:40] + '.mp4'
    if os.path.exists(f'clips/{name}') and os.path.getsize(f'clips/{name}') > 50000: return q, name
    try:
        d = json.loads(subprocess.run(['curl', '-s', '--max-time', '40', '-H', 'Authorization: x', 'https://api.pexels.com/videos/search?' + urllib.parse.urlencode(
            {'query': q, 'per_page': 15, 'orientation': 'portrait' if vertical else 'landscape'})], capture_output=True, text=True).stdout)
    except Exception: return q, None
    for v in d.get('videos', []):
        if str(v['id']) in used or v['duration'] < 5: continue
        fs = [f for f in v['video_files'] if f.get('width') and ((1000 <= f['width'] <= 1600) if vertical else (1900 <= f['width'] <= 2600))]
        if not fs: continue
        used.add(str(v['id'])); QM[q] = v['id']
        tmp = f'/workspace/work/dl_{v["id"]}.mp4'
        subprocess.run(['curl', '-sL', '--max-time', '150', '-o', tmp, min(fs, key=lambda f: f['width'])['link']])
        vf = 'scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30' if vertical else 'scale=2112:1188:force_original_aspect_ratio=increase,crop=2112:1188,fps=30'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '0.3', '-t', '9', '-i', tmp, '-an', '-vf', vf, '-threads', '1', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', f'clips/{name}'])
        try: os.remove(tmp)
        except Exception: pass
        return q, name if os.path.exists(f'clips/{name}') else None
    return q, None

# ---------- captions: ~6-word chunks timed by characters ----------
def chunks(s, k=6):
    w = s.split(); return [' '.join(w[i:i + k]) for i in range(0, len(w), k)]
CAPS = []  # (start, end, png)
def build_caps():
    for i, x in enumerate(SE):
        a, b = times[i], times[i + 1] - (GAP if i + 1 < n and SE[i + 1]['c'] != x['c'] else 0)
        ch = chunks(x['s']); L = [len(c) for c in ch]; tot = sum(L); cum = 0
        for j, c in enumerate(ch):
            s0 = a + (b - a) * cum / tot; cum += L[j]; s1 = a + (b - a) * cum / tot
            p = f'ov/cap_{i:03d}_{j}.png'
            if not os.path.exists(p): gfx.caption_png(p, c)
            CAPS.append((s0, s1, p))

BAB = ['باب ' + gfx.to_eu(str(k)) for k in range(1, 21)]
def chapter_png(i, num, title):
    p = f'ov/{i:03d}c.png'
    if os.path.exists(p): return p
    im = Image.new('RGBA', (1920, 1080), (0, 0, 0, 150)); d = ImageDraw.Draw(im)
    gfx.ur(d, (1780, 330), num, ImageFont.truetype(NAST, 64), (245, 197, 66, 255))
    d.rectangle([1780 - 420, 470, 1780, 478], fill=(245, 197, 66, 255))
    gfx.ur(d, (1780, 520), title, ImageFont.truetype(NAST, 96), (255, 255, 255, 255), stroke=2)
    im.save(p); return p
def tag_png():
    p = 'ov/tag.png'
    if not os.path.exists(p):
        im = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        gfx.ur(d, (36, 30), 'علامتی تصویر', ImageFont.truetype(NAST, 32), (255, 255, 255, 220), stroke=2, anchor='la'); im.save(p)
    return p

ENC = ['-c:v', 'libx264', '-preset', 'veryfast', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-crf', '19', '-r', '30', '-an']
GRADE = f"lut3d=file={A}/teal_orange.cube,vignette=angle=PI/5,noise=alls=5:allf=t"
TRANS = ['punch', 'whip', 'fade', 'glitch', 'zoomout', 'flash', 'slide']

def jobs(Q):
    J = []
    for i, x in enumerate(SE):
        a, b = times[i], times[i + 1]; sh = SH.get(i, {}); srcs = sh.get('v') or ['q:mountain river']
        D = b - a
        hook = x['c'] == 'c01'
        k_n = max(1, min(len(srcs), math.ceil(D / (1.6 if hook else 4.5))))
        if hook and k_n > len(srcs): k_n = len(srcs)
        cuts = [a + D * k / k_n for k in range(k_n)] + [b]
        for k in range(k_n):
            s = srcs[k]; first = (k == 0)
            chap = first and x['k'] == 0 and x['c'] != 'c01'
            ovs = []
            if chap: ovs.append(('png', chapter_png(i, BAB[int(x['c'][1:]) - 1], C[int(x['c'][1:]) - 1]['title'])))
            elif first and sh.get('stat'):
                ovs.append(('seq', gfx.counter(f'ov/st{i:03d}', str(sh['stat'][0]), sh['stat'][1])))
            if s.startswith('ai:') or (sh.get('tag') and s.startswith('q:')): ovs.append(('png', tag_png()))
            tr = 'flash' if chap else TRANS[len(J) % len(TRANS)]
            J.append(dict(id=f'{i:03d}{k}', src=s, a=cuts[k], b=cuts[k + 1], ovs=ovs, tr=tr, hit=bool(sh.get('hit')) and first,
                          sub=(i in SUB and k == k_n - 1), n=len(J), Q=Q, ramp=(len(J) % 6 == 3)))
    return J

def src_filter(j, D):
    """returns (inputs, filter producing [v0] 1920x1080)"""
    s = j['src']; nn = j['n']; dr = 1 if nn % 2 else -1; ph = (nn * 1.37) % 6.28
    if s.startswith('g:'):
        f = f"gfx/{s[2:]}_{j['id']}.mp4"
        if not os.path.exists(f): getattr(gfx, s[2:])(f, D + 0.1)
        return ['-i', f], f"[0:v]fps=30,trim=0:{D:.3f},setpts=PTS-STARTPTS[v0]", False
    if s.startswith('ai:'):
        img = f"{A}/ai/{s[3:]}.png"; N = int(D * 30) + 2
        mode = nn % 3
        if mode == 0: zx, zy, z = "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)", f"1+0.14*on/{N}"           # push in
        elif mode == 1: zx, zy, z = f"(iw-iw/zoom)*on/{N}", "ih/2-(ih/zoom/2)", "1.18"                # pan L->R
        else: zx, zy, z = f"(iw-iw/zoom)*(1-on/{N})", f"(ih-ih/zoom)*0.3", "1.22"                     # pan R->L, detail
        return ['-loop', '1', '-framerate', '30', '-t', f'{D:.3f}', '-i', img], (
            f"[0:v]scale=3840:2160:flags=lanczos,zoompan=z='{z}':x='{zx}':y='{zy}':d=1:s=1920x1080:fps=30,trim=0:{D:.3f},setpts=PTS-STARTPTS[v0]"), False
    if s.startswith('split:'):
        L_, R_ = s[6:].split('|'); fl = clip_path(L_, j['Q']); fr = clip_path(R_, j['Q'])
        return ['-stream_loop', '-1', '-i', fl, '-stream_loop', '-1', '-i', fr], (
            f"[0:v]scale=1920:1080:force_original_aspect_ratio=increase,crop=950:1080,setpts=PTS-STARTPTS[l];"
            f"[1:v]scale=1920:1080:force_original_aspect_ratio=increase,crop=950:1080,setpts=PTS-STARTPTS[r];"
            f"color=white:s=1920x1080:r=30:d={D:.3f}[bgw];[bgw][l]overlay=0:0[t1];[t1][r]overlay=970:0,trim=0:{D:.3f},setpts=PTS-STARTPTS[v0]"), True
    if s.startswith('v:'):
        f = clip_path(s, j['Q'])
        return ['-stream_loop', '-1', '-i', f], (
            f"[0:v]fps=30,trim=0:{D:.3f},setpts=PTS-STARTPTS,split[a][b];[a]scale=1920:1080,boxblur=30:3,eq=brightness=-0.15[bg];"
            f"[b]scale=608:1080[fg];[bg][fg]overlay=(W-w)/2:0[v0]"), True
    if s.startswith('y:'):
        parts = s.split(':'); vid, st = parts[1], parts[2]; cm = parts[3] if len(parts) > 3 else 'c'; f = f"news/{vid}.mp4"
        CROP = {'c': 'crop=iw*0.86:ih*0.86', 'tl': 'crop=iw*0.8:ih*0.8:0:0', 'top': 'crop=iw*0.7:ih*0.7:iw*0.15:0', 'left': 'crop=iw*0.8:ih*0.8:0:ih*0.1'}[cm]
        ex = "(W-w)/2+(W)*pow(max(0,1-t/0.5),2)" if (nn // 2) % 2 else "(W-w)/2"
        ey = "(H-h)/2" if (nn // 2) % 2 else "(H-h)/2-(H)*pow(max(0,1-t/0.5),2)"
        fx = f"{ex}+10*sin(2*PI*t/6+{ph:.2f})"; fy = f"{ey}+12*sin(2*PI*t/4.5+{ph:.2f})"
        return ['-ss', st, '-i', f], (
            f"[0:v]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30,trim=0:{D:.3f},setpts=PTS-STARTPTS,split[b0][f0];"
            f"[b0]scale=384:216,boxblur=12:2,scale=1920:1080,eq=brightness=-0.2:saturation=0.7[bg];"
            f"[f0]{CROP},scale=1360:765:flags=lanczos,eq=saturation=1.08:contrast=1.04,format=rgba,pad=1372:777:6:6:color=white@0.9,"
            f"pad=1452:857:40:40:color=black@0,split[fg][sh0];[sh0]colorchannelmixer=rr=0:gg=0:bb=0:aa=0.55,boxblur=18:2[sh];"
            f"[fg]rotate=a='0.006*sin(2*PI*t/5.5+{ph:.2f})':c=none:ow=iw:oh=ih[fr];"
            f"[bg][sh]overlay=x='{fx}+14':y='{fy}+18'[bs];[bs][fr]overlay=x='{fx}':y='{fy}',format=yuv420p[v0]"), False
    # stock (q:) full screen: Ken Burns pan / zoom, speed ramp or slow-mo
    f = clip_path(s, j['Q']); cd = max(1, dur(f))
    if j['ramp'] and cd > D * 0.6 + 1.5:
        spd = "setpts='if(lt(T,1.5),PTS/3,PTS-1.0/TB)'"           # fast 3x for 1.5 s, then real time = speed ramp
    else:
        spd = f"setpts={min(1.6, max(1.0, D / cd)):.3f}*PTS"      # slow motion when clip short
    if nn % 3 == 2:
        mv = f"scale=w='2112*(1+0.08*t/{D:.3f})':h='1188*(1+0.08*t/{D:.3f})':eval=frame,crop=1920:1080"   # slow zoom in
    else:
        mv = f"crop=1920:1080:x='96+{dr}*90*t/{D:.3f}':y='54'"                                         # slow pan
    return ['-stream_loop', '-1', '-i', f], f"[0:v]{spd},fps=30,{mv},trim=0:{D:.3f},setpts=PTS-STARTPTS[v0]", False

def clip_path(s, Q):
    if s.startswith('q:'): nm = Q.get(s[2:])
    elif s.startswith('v:'): nm = Q.get('V:' + s[2:])
    else: nm = None
    return f'clips/{nm}' if nm else f'clips/{Q.get("__fallback__")}'

def trans_filter(tr, D):
    if tr == 'punch':   return "scale=w='1920*(1+0.18*max(0,1-t/0.35))':h='1080*(1+0.18*max(0,1-t/0.35))':eval=frame,crop=1920:1080"
    if tr == 'zoomout': return "scale=w='1920*(1+0.12*max(0,1-t/0.5))':h='1080*(1+0.12*max(0,1-t/0.5))':eval=frame,crop=1920:1080"
    if tr == 'whip':    return "pad=2400:1080:240:0,crop=1920:1080:x='240+240*pow(max(0,1-t/0.3),2)':y=0,boxblur=20:1:enable='lt(t,0.22)'"
    if tr == 'slide':   return "pad=1920:1600:0:260,crop=1920:1080:x=0:y='260-260*pow(max(0,1-t/0.35),2)',boxblur=14:1:enable='lt(t,0.2)'"
    if tr == 'glitch':  return "rgbashift=rh=16:bh=-16:gv=6:enable='lt(t,0.22)',noise=alls=40:allf=t:enable='lt(t,0.18)'"
    if tr == 'flash':   return "fade=in:st=0:d=0.3:color=white"
    return "fade=in:st=0:d=0.25"

def render(j):
    out = f"seg/{j['id']}.mp4"
    if os.path.exists(out + '.ok'): return
    D = j['b'] - j['a']
    inp, fc, _ = src_filter(j, D)
    post = [trans_filter(j['tr'], D), f"fade=out:st={max(0, D - 0.12):.3f}:d=0.12"]
    if j['hit']: post.append("crop=1840:1035:x='40+28*sin(2*PI*t*9)*max(0,1-t/0.7)':y='22+18*cos(2*PI*t*11)*max(0,1-t/0.7)',scale=1920:1080")  # camera shake
    post.append(GRADE)
    fc += f";[v0]{','.join(post)},format=yuv420p[g0]"; last = 'g0'; k = len([x for x in inp if x == '-i'])
    for typ, o in j['ovs']:
        if typ == 'png':
            inp += ['-loop', '1', '-t', f'{D:.3f}', '-i', o]
            fc += f";[{k}:v]format=rgba,fade=in:st=0.05:d=0.3:alpha=1[o{k}];[{last}][o{k}]overlay=0:0[w{k}]"
        else:
            inp += ['-framerate', '30', '-i', o]
            fc += f";[{k}:v]format=rgba,tpad=stop_mode=clone:stop_duration={D:.3f}[o{k}];[{last}][o{k}]overlay=0:0:shortest=0[w{k}]"
        last = f'w{k}'; k += 1
    for (s0, s1, p) in CAPS:
        if s1 <= j['a'] or s0 >= j['b']: continue
        r0 = max(0, s0 - j['a']); r1 = min(D, s1 - j['a'])
        inp += ['-loop', '1', '-t', f'{D:.3f}', '-i', p]
        fc += f";[{last}][{k}:v]overlay=0:0:enable='between(t,{r0:.3f},{r1:.3f})'[w{k}]"; last = f'w{k}'; k += 1
    if j['sub']:
        inp += ['-i', R + '/overlays/subscribe.mov']; st = max(0, D - 4.2)
        fc += f";[{k}:v]setpts=PTS+{st:.3f}/TB[s];[{last}][s]overlay=0:0:eof_action=pass[w{k}]"; last = f'w{k}'; k += 1
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '2', *inp, '-filter_complex', fc, '-map', f'[{last}]', '-t', f'{D:.3f}', *ENC, out + '.tmp.mp4'],
                       capture_output=True, text=True)
    if r.returncode: print('ERR', j['id'], j['src'], r.stderr[-400:], flush=True); return
    os.rename(out + '.tmp.mp4', out); open(out + '.ok', 'w').close()

def get_Q():
    qs = sorted({s[2:] for v in SH.values() for s in v.get('v', []) if s.startswith('q:')} |
                {p[2:] for v in SH.values() for s in v.get('v', []) if s.startswith('split:') for p in s[6:].split('|') if p.startswith('q:')})
    vs = sorted({s[2:] for v in SH.values() for s in v.get('v', []) if s.startswith('v:')})
    with ThreadPoolExecutor(4) as ex: Q = dict(ex.map(fetch, qs))
    for v in vs: Q['V:' + v] = fetch(v, True)[1]
    json.dump(QM, open(QF, 'w'))
    Q['__fallback__'] = next((x for x in Q.values() if x and x.startswith('p_')), None)
    print('missing stock:', [q for q, v in Q.items() if not v], flush=True)
    return Q

def mix(maxT):
    """voice + music bed (ducked by voice) + SFX, normalised to -14 LUFS."""
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-t', str(GAP), '-i', 'anullsrc=r=48000:cl=mono', 'final/gap.wav'])
    open('vo_list.txt', 'w').write(''.join(f"file 'tts/{c['id']}.wav'\nfile 'final/gap.wav'\n" for c in C))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'vo_list.txt', '-ar', '48000', '-ac', '1', 'final/voice.wav'], check=True)
    if not os.path.exists('final/music.wav'):
        subprocess.run(['python3', R + '/tools/music/make_music.py', str(int(TOTAL) + 3), 'final/music.wav'], check=True)
    sfx = []  # (time, file, vol)
    for c in C[1:]: sfx.append((off[c['id']] - 0.25, 'whoosh', 0.55))
    for i, sh in SH.items():
        if i < n and sh.get('stat'): sfx.append((times[i] + 0.05, 'pop', 0.5))
        if i < n and sh.get('hit'): sfx.append((times[i], 'boom', 0.45))
    c2 = off['c02']; sfx.append((max(0, c2 - 3.0), 'riser', 0.35))
    sfx = [s for s in sfx if s[0] < maxT]
    inp = ['-i', 'final/voice.wav', '-i', 'final/music.wav']; parts = []
    for k, (t, f, v) in enumerate(sfx):
        inp += ['-i', f'{R}/sfx/{f}.wav']; ms = int(max(0, t) * 1000)
        parts.append(f'[{2 + k}:a]aformat=channel_layouts=stereo,adelay={ms}|{ms},volume={v}[x{k}]')
    fc = (';'.join(parts) + (';' if parts else '') +
          '[0:a]aformat=channel_layouts=stereo,asplit[vo][key];'
          '[1:a]aformat=channel_layouts=stereo,volume=0.32[mu];[mu][key]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[duck];'
          '[vo][duck]' + ''.join(f'[x{k}]' for k in range(len(sfx))) +
          f'amix=inputs={2 + len(sfx)}:normalize=0:duration=first,atrim=0:{maxT:.3f},loudnorm=I=-14:TP=-1.5:LRA=11[a]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *inp, '-filter_complex', fc, '-map', '[a]', '-ar', '48000', 'final/mix.wav'], check=True)

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'all'
    maxT = float(sys.argv[2]) if len(sys.argv) > 2 else TOTAL
    Q = get_Q()
    with open(UF, 'a') as f: f.write(''.join(f'{v}\n' for v in QM.values()))
    if mode == 'fetch': sys.exit()
    build_caps()
    J = [j for j in jobs(Q) if j['a'] < maxT]
    with ThreadPoolExecutor(2) as ex: list(ex.map(render, J))
    ok = sum(os.path.exists(f"seg/{j['id']}.mp4.ok") for j in J); print('segments', ok, '/', len(J), flush=True)
    if mode == 'render' or ok < len(J): sys.exit()
    endT = min(maxT, J[-1]['b'])
    open('seg_list.txt', 'w').write(''.join(f"file 'seg/{j['id']}.mp4'\n" for j in J))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'seg_list.txt', '-c', 'copy', '/tmp/div_v.mp4'], check=True)
    mix(endT)
    out = '/tmp/div_sample.mp4' if maxT < TOTAL else '/tmp/div_full.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/div_v.mp4', '-i', 'final/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast',
                    '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-b:v', '6500k', '-maxrate', '8000k', '-bufsize', '12000k', '-c:a', 'aac', '-b:a', '192k',
                    '-movflags', '+faststart', '-t', f'{endT:.3f}', out], check=True)
    print('done', out, endT, flush=True)

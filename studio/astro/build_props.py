import json, os, sys, subprocess, urllib.parse, re, hashlib
from concurrent.futures import ThreadPoolExecutor
PUB = 'rem/public'
os.makedirs('props', exist_ok=True)
qmap_f = 'qmap.json'
QMAP = json.load(open(qmap_f)) if os.path.exists(qmap_f) else {}
used_ids = set(str(v.get('id')) for v in QMAP.values() if v)
for p in ['../../gwadar-full/pick.json']:
    try:
        for c in json.load(open(p)).values(): used_ids.add(str(c[1]))
    except Exception: pass
for k, i in json.load(open('../clips/ids.json')).items(): used_ids.add(str(i))

def curl(a): return subprocess.run(['curl', '-s', '--max-time', '40'] + a, capture_output=True, text=True).stdout

def search(q):
    try: d = json.loads(curl(['-H', 'Authorization: x', 'https://api.pexels.com/videos/search?' + urllib.parse.urlencode({'query': q, 'per_page': 15, 'orientation': 'landscape'})]))
    except Exception: return None
    for v in d.get('videos', []):
        if str(v['id']) in used_ids or v['duration'] < 5: continue
        fs = [f for f in v['video_files'] if f.get('width') and 1600 <= f['width'] <= 2560]
        if not fs: continue
        used_ids.add(str(v['id']))
        return {'id': v['id'], 'url': min(fs, key=lambda f: f['width'])['link']}
    return None

def fetch(q):
    name = 'p_' + re.sub(r'[^a-z0-9]+', '_', q.lower())[:40] + '.mp4'
    if os.path.exists(f'{PUB}/{name}') and os.path.getsize(f'{PUB}/{name}') > 50000: return q, name
    r = QMAP.get(q) or search(q)
    if not r: return q, None
    QMAP[q] = r
    tmp = f'/tmp/dl_{r["id"]}.mp4'
    subprocess.run(['curl', '-sL', '--max-time', '150', '-o', tmp, r['url']])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '0.3', '-t', '8', '-i', tmp, '-an', '-vf', 'scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30', '-threads', '1', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', f'{PUB}/{name}'])
    try: os.remove(tmp)
    except Exception: pass
    return q, name if os.path.exists(f'{PUB}/{name}') else None

LOCAL = sorted(f for f in os.listdir(PUB) if f.endswith('.mp4'))
FALLBACK = ['hwy.mp4', 'mtn.mp4', 'trucks.mp4', 'port.mp4', 'rock.mp4', 'sea.mp4', 'ship.mp4', 'road0.mp4']

def norm_src(s):
    if not s: return None
    s = s if s.endswith('.mp4') else s + '.mp4'
    return s if os.path.exists(f'{PUB}/{s}') else None

def build(cid, Q):
    P = json.load(open(f'plans/{cid}.json'))
    dur = P['dur']; shots = [s for s in P['shots'] if isinstance(s.get('t'), (int, float))]
    shots = [s for s in shots if s['t'] < dur]
    shots.sort(key=lambda s: s['t'])
    if shots and shots[0]['t'] > 0: shots[0]['t'] = 0
    usage = {}; sfx = []; ticks = []; fb = 0
    for i, s in enumerate(shots):
        typ = s.get('type', 'clip')
        src = norm_src(s.get('src')) or (Q.get(s.get('q')) if s.get('q') else None)
        if typ in ('clip', 'real') and not src:
            src = FALLBACK[fb % len(FALLBACK)]; fb += 1
        if src:
            s['src'] = src
            if src.startswith('r_'): s['tag'] = src.startswith('r_mine')
            n = usage.get(src, 0); usage[src] = n + 1
            if not s.get('from'): s['from'] = (n * 75) % 150
        elif 'src' in s: s.pop('src')
        for k in ('prefix', 'suffix'):
            if k in s and s[k] not in ('$', 'Rs ', 'Rs', '%', ''): s[k] = ''
            if s.get(k) == 'Rs': s[k] = 'Rs '
        for x in (s.get('a'), s.get('b')):
            if isinstance(x, dict):
                for k in ('prefix', 'suffix'):
                    if x.get(k) not in (None, '$', 'Rs ', '%', ''): x[k] = ''
        for k in ('value',):
            if k in s:
                try: s[k] = float(str(s[k]).replace(',', '')); s[k] = int(s[k]) if s[k] == int(s[k]) else s[k]
                except Exception: s['type'] = 'clip'; s['src'] = s.get('src') or FALLBACK[0]
        t = s['t']
        sfx.append(['whoosh' if i % 3 else 'swipe', t, 0.42])
        at = s.get('at', t)
        if typ in ('counter', 'compare'): sfx += [['tick', at, 0.4], ['hit', at + 0.9, 0.5]]
        elif typ == 'progress': sfx += [['tick', at, 0.4], ['hit', at + 1.0, 0.45]]
        elif typ == 'map':
            for p in s.get('pins', []): sfx.append(['pop', p['t'], 0.5])
            for c in s.get('chips', []): sfx.append(['pop', c['t'], 0.45])
            if s.get('num'): sfx += [['tick', s['num']['t'], 0.4], ['hit', s['num']['t'] + 0.9, 0.5]]
        elif typ == 'title': sfx += [['boom', t + 0.1, 0.45], ['ding', t + 0.5, 0.25]]
        elif typ in ('news', 'quote'):
            txt = s.get('headline') or s.get('text') or ''
            st = round((at + 0.33 if typ == 'news' else at) * 30) + 8
            cps = 26 if typ == 'news' else 24
            ticks += [st + round(j * 30 / cps) for j, c in enumerate(txt) if c != ' ' and j % 2 == 0]
            sfx.append(['pop', t + 0.3, 0.5])
        elif s.get('text'):
            m = s.get('mode', 'under')
            if m == 'typer':
                st = round((at + 0.25) * 30)
                ticks += [st + round(j * 30 / 22) for j, c in enumerate(s['text']) if c != ' ' and j % 2 == 0]
            elif m in ('big', 'box'): sfx.append(['pop', at, 0.55])
            else: sfx.append(['hit', s.get('ut', at + 0.4), 0.35])
    sfx = [x for x in sfx if 0 <= x[1] < dur + 0.3]
    props = {'dur': dur, 'vo': f'vo_{cid}.wav', 'shots': shots, 'sfx': sfx, 'ticks': ticks[:400]}
    json.dump(props, open(f'props/{cid}.json', 'w'), ensure_ascii=False)
    subprocess.run(['cp', f'tts/{cid}.wav', f'{PUB}/vo_{cid}.wav'])
    return cid, len(shots), fb

if __name__ == '__main__':
    ids = sys.argv[1].split(',')
    qs = sorted({s['q'] for cid in ids for s in json.load(open(f'plans/{cid}.json'))['shots'] if s.get('q') and not s.get('src')})
    print('queries', len(qs), flush=True)
    with ThreadPoolExecutor(4) as ex: Q = dict(ex.map(fetch, qs))
    json.dump(QMAP, open(qmap_f, 'w'))
    print('missing', [q for q, v in Q.items() if not v], flush=True)
    for cid in ids: print(*build(cid, Q), flush=True)

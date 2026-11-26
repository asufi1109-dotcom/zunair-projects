import json,subprocess,urllib.parse,os
from concurrent.futures import ThreadPoolExecutor
P=json.load(open('plan.json')); plan={x['i']:x for x in P['plan']}
n=len(P['sents'])
def curl(args): return subprocess.run(['curl','-s','--max-time','40']+args,capture_output=True,text=True).stdout
def pexels(q):
    try: d=json.loads(curl(['-H','Authorization: x','https://api.pexels.com/videos/search?'+urllib.parse.urlencode({'query':q,'per_page':8,'orientation':'landscape'})]))
    except Exception: return []
    out=[]
    for v in d.get('videos',[]):
        fs=[f for f in v['video_files'] if f.get('width') and 1600<=f['width']<=2560] or [f for f in v['video_files'] if f.get('width') and f['width']>=1280]
        if not fs: continue
        f=min(fs,key=lambda f:f['width']); out.append(('px',v['id'],v['duration'],f['link']))
    return out
def pixabay(q):
    try: d=json.loads(curl(['https://pixabay.com/api/videos/?key=__SAVED_KEY__&'+urllib.parse.urlencode({'q':q,'per_page':8})]) or '{}')
    except Exception: return []
    out=[]
    for v in d.get('hits',[]):
        f=v['videos'].get('large') if v['videos'].get('large',{}).get('url') else v['videos']['medium']
        if f.get('width',0)>=1280: out.append(('pb',v['id'],v['duration'],f['url']))
    return out
def cands(i):
    qs=plan.get(i,{'q':['arabian sea coast aerial','cargo port ship']})['q']
    a=(pexels(qs[0]) if i%2==0 else pixabay(qs[0]))
    if len(a)<3: a+= pixabay(qs[1]) if i%2==0 else pexels(qs[1])
    if len(a)<2: a+= pixabay(qs[0])+pixabay(qs[1])
    return i,a
with ThreadPoolExecutor(8) as ex: C=dict(ex.map(cands,range(n)))
json.dump(C,open('cands.json','w'))
used=set(open('../work/used_clips.txt').read().split()) if os.path.exists('../work/used_clips.txt') else set()
pick={}
for i in range(n):
    for c in C[i]:
        k=f'{c[0]}{c[1]}'
        if k not in used: used.add(k); pick[i]=c; break
json.dump(pick,open('pick.json','w'))
os.makedirs('clips',exist_ok=True)
def dl(item):
    i,c=item; out=f'clips/{i:03d}.mp4'
    if os.path.exists(out) and os.path.getsize(out)>100000: return
    subprocess.run(['curl','-sL','--max-time','120','-o',out,c[3]])
with ThreadPoolExecutor(12) as ex: list(ex.map(dl,pick.items()))
bad=[i for i in range(n) if not (os.path.exists(f'clips/{i:03d}.mp4') and os.path.getsize(f'clips/{i:03d}.mp4')>100000)]
print('sents',n,'picked',len(pick),'bad',bad)

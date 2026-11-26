import json,os,subprocess
from concurrent.futures import ThreadPoolExecutor
exec(open('fetch_all.py').read().split('def cands')[0])
pick=json.load(open('pick.json'))
used={f'{v[0]}{v[1]}' for k,v in pick.items() if v[0]=='px'}
bad=[i for i in range(n) if not (os.path.exists(f'clips/{i:03d}.mp4') and os.path.getsize(f'clips/{i:03d}.mp4')>100000)]
def q(i):
    qs=plan.get(i,{'q':['arabian sea coast aerial','cargo port ship']})['q']
    a=pexels(qs[0]) or pexels(qs[1]); return i,a
with ThreadPoolExecutor(8) as ex: R=list(ex.map(q,bad))
for i,a in R:
    for c in a:
        k=f'{c[0]}{c[1]}'
        if k not in used: used.add(k); pick[str(i)]=c; break
json.dump(pick,open('pick.json','w'))
def dl(i):
    c=pick[str(i)]; out=f'clips/{i:03d}.mp4'
    if c[0]=='px': subprocess.run(['curl','-sL','--max-time','120','-o',out,c[3]])
with ThreadPoolExecutor(12) as ex: list(ex.map(dl,bad))
print('still bad',[i for i in range(n) if not (os.path.exists(f'clips/{i:03d}.mp4') and os.path.getsize(f'clips/{i:03d}.mp4')>100000)])

import json,subprocess,sys
exec(open('fetch_all.py').read().split('def cands')[0])
pick=json.load(open('pick.json')); used={f'{v[0]}{v[1]}' for v in pick.values()}
for i,q in [(183,'calm sea waves beach'),(184,'cinematic ocean sunset drone')]:
    for c in pexels(q):
        if f'{c[0]}{c[1]}' not in used:
            used.add(f'{c[0]}{c[1]}'); pick[str(i)]=c
            subprocess.run(['curl','-sL','--max-time','100','-o',f'clips/{i:03d}.mp4',c[3]]); print(i,c[1]); break
json.dump(pick,open('pick.json','w'))

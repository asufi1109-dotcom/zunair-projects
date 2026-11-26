import json,subprocess,os,concurrent.futures as cf
exec(open('picks.py').read())
c=json.load(open('cands_px.json'));os.makedirs('raw',exist_ok=True)
ids=[(k,i) for k in PK for i in PK[k]]
def go(a):
    k,i=a;out=f'clips/{k}.{i}.mp4'
    if os.path.exists(out) and os.path.getsize(out)>100000: return out,'have'
    r=f'raw/{k}.{i}.mp4';subprocess.run(['curl','-sL','--max-time','170','-o',r,c[k][i]['url']])
    s=os.path.getsize(r); os.rename(r,out); return out,s
with cf.ThreadPoolExecutor(8) as ex:
    for r in ex.map(go,ids): print(r,flush=True)

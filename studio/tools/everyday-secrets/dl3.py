import json,subprocess,os,concurrent.futures as cf
exec(open('picks.py').read()); c=json.load(open('cands.json'))
ids=[(s,i) for s in PX for i in PX[s]]
def go(a):
    s,i=a; out=f'clips/{s}.{i}.mp4'
    if os.path.exists(out) and os.path.getsize(out)>100000: return out,'have'
    x=c[s][i]; r=f'raw/{s}.{i}.mp4'
    subprocess.run(['curl','-sL','--max-time','170','-o',r,x['url']])
    # normalise: 1920x1080 30fps, fix colorspace
    subprocess.run(['ffmpeg','-v','error','-y','-i',r,'-t','14','-vf','scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30,format=yuv420p','-an','-c:v','libx264','-preset','veryfast','-crf','20','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',out])
    os.remove(r); return out,os.path.getsize(out) if os.path.exists(out) else 0
with cf.ThreadPoolExecutor(4) as ex:
    for r in ex.map(go,ids): print(r,flush=True)

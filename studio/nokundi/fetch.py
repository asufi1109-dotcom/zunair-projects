import json,subprocess,urllib.parse,os,sys
from concurrent.futures import ThreadPoolExecutor
Q={'mtn':'balochistan desert mountains aerial','rock':'dry rocky desert ground','gold':'gold nuggets','copper':'copper ore rock','bars':'gold bars','road0':'empty desert road','sea':'ocean waves aerial','train':'old freight train desert','build':'road construction asphalt','hwy':'desert highway aerial','port':'container port cranes aerial','trucks':'trucks highway sunset','ship':'cargo ship sea aerial','mine':'open pit mine aerial'}
def curl(a): return subprocess.run(['curl','-s','--max-time','40']+a,capture_output=True,text=True).stdout
used=set()
for p in ['../gwadar-full/pick.json']:
    try:
        for c in json.load(open(p)).values(): used.add(f'{c[0]}{c[1]}')
    except Exception as e: print(e)
def px(k):
    d=json.loads(curl(['-H','Authorization: x','https://api.pexels.com/videos/search?'+urllib.parse.urlencode({'query':Q[k],'per_page':10,'orientation':'landscape'})]))
    for v in d.get('videos',[]):
        if f'px{v["id"]}' in used or v['duration']<4: continue
        fs=[f for f in v['video_files'] if f.get('width') and 1600<=f['width']<=2560]
        if fs: return k,v['id'],min(fs,key=lambda f:f['width'])['link']
    return k,None,None
with ThreadPoolExecutor(6) as ex: R=list(ex.map(px,Q))
log={}
def dl(r):
    k,i,u=r
    if not u: return
    subprocess.run(['curl','-sL','--max-time','120','-o',f'/tmp/{k}.mp4',u])
    subprocess.run(['ffmpeg','-v','error','-y','-ss','0.5','-t','6','-i',f'/tmp/{k}.mp4','-an','-vf','scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',f'clips/{k}.mp4'])
with ThreadPoolExecutor(3) as ex: list(ex.map(dl,R))
json.dump({k:i for k,i,u in R},open('clips/ids.json','w'))
print(R and [(k,i) for k,i,u in R]); print(os.listdir('clips'))

import json,subprocess,urllib.parse,os,sys
import sys;OR=sys.argv[1];shots=json.load(open(sys.argv[2]));res={}
def pexels(q):
    u='https://api.pexels.com/videos/search?'+urllib.parse.urlencode({'query':q,'per_page':10,'orientation':OR})
    d=json.loads(subprocess.run(['curl','-s','-H','Authorization: x',u],capture_output=True,text=True).stdout)
    out=[]
    for v in d.get('videos',[]):
        K=(lambda f:f['height']) if OR=='portrait' else (lambda f:f['width']);fs=[f for f in v['video_files'] if f.get('width') and K(f)>=1920 and K(f)<=2560]
        if not fs: fs=[f for f in v['video_files'] if f.get('width') and K(f)>=1280]
        if not fs: continue
        f=min(fs,key=K)
        out.append({'src':'pexels','id':v['id'],'dur':v['duration'],'url':f['link'],'w':f['width'],'thumb':v['image'],'page':v['url']})
    return out
def pixabay(q):
    u='https://pixabay.com/api/videos/?key=__SAVED_KEY__&'+urllib.parse.urlencode({'q':q,'per_page':8})
    d=json.loads(subprocess.run(['curl','-s',u],capture_output=True,text=True).stdout or '{}')
    out=[]
    for v in d.get('hits',[]):
        f=v['videos'].get('large') if v['videos'].get('large',{}).get('url') else v['videos']['medium']
        out.append({'src':'pixabay','id':v['id'],'dur':v['duration'],'url':f['url'],'w':f['width'],'thumb':f.get('thumbnail',''),'page':v['pageURL'],'tags':v['tags']})
    return out
for sid,desc,qs in shots:
    c=[]
    for q in qs:
        c+= [dict(x,q=q) for x in pexels(q)[:5]]+([dict(x,q=q) for x in pixabay(q)[:3] if x['w']>=1920] if OR=='landscape' else [])
    res[sid]=c; print(sid,len(c),flush=True)
json.dump(res,open(sys.argv[3],'w'),indent=1)

import json,subprocess,urllib.parse,time,sys
c=json.load(open('cands_px.json'));s=json.load(open('shots_need.json'))
for sid,desc,qs in s:
    if c.get(sid): continue
    for t in range(6):
        u='https://api.pexels.com/videos/search?'+urllib.parse.urlencode({'query':qs[0],'per_page':10,'orientation':'landscape'})
        r=subprocess.run(['curl','-s','-w','\n%{http_code}',u],capture_output=True,text=True).stdout
        body,code=r.rsplit('\n',1)
        if code=='200': break
        print(sid,code,flush=True); time.sleep(20)
    d=json.loads(body) if code=='200' else {}
    out=[]
    for v in d.get('videos',[]):
        fs=[f for f in v['video_files'] if f.get('width') and 1920<=f['width']<=2560] or [f for f in v['video_files'] if f.get('width') and f['width']>=1280]
        if not fs: continue
        f=min(fs,key=lambda f:f['width'])
        out.append({'src':'pexels','id':v['id'],'dur':v['duration'],'url':f['link'],'w':f['width'],'thumb':v['image'],'page':v['url'],'q':qs[0]})
    c[sid]=out[:8]; print(sid,len(out),flush=True)
    json.dump(c,open('cands_px.json','w'),indent=1); time.sleep(4)

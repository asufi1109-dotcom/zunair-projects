import json,sys,urllib.request,time
H={"Content-Type":"application/json","Authorization":"Bearer x"}
def rq(u,d=None):
    return json.load(urllib.request.urlopen(urllib.request.Request(u,data=json.dumps(d).encode() if d else None,headers=H),timeout=120))
ids=sys.argv[1:]
body={"videos":[{"url":f"https://www.youtube.com/watch?v={i}"} for i in ids],"preferredQuality":"720p","preferredFormat":"mp4","storeInKVStore":True,"filenameTemplateParts":["title"]}
run=rq("https://api.apify.com/v2/acts/streamers~youtube-video-downloader/runs",body)['data']
rid=run['id'];ds=run['defaultDatasetId'];print('run',rid,flush=True)
while True:
    st=rq(f"https://api.apify.com/v2/actor-runs/{rid}")['data']['status']
    if st not in('READY','RUNNING'): break
    time.sleep(15)
print('status',st,flush=True)
items=rq(f"https://api.apify.com/v2/datasets/{ds}/items")
json.dump(items,open('news/items.json','w'))
for it in items:
    u=it.get('downloadedFileUrl') or it.get('downloadUrl') or it.get('kvStoreUrl')
    vid=it.get('id') or it.get('videoId') or (it.get('url','x')[-11:])
    print(vid, it.get('title','')[:60], bool(u),flush=True)
    if u:
        open(f'news/{vid}.mp4','wb').write(urllib.request.urlopen(urllib.request.Request(u,headers={"Authorization":"Bearer x"}),timeout=600).read())

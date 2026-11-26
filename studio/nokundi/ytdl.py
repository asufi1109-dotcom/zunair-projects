import json,sys,urllib.request,os
ids=sys.argv[1:]
body={"videos":[{"url":f"https://www.youtube.com/watch?v={i}"} for i in ids],"preferredQuality":"720p","preferredFormat":"mp4","storeInKVStore":True,"filenameTemplateParts":["title"]}
r=urllib.request.Request("https://api.apify.com/v2/acts/streamers~youtube-video-downloader/run-sync-get-dataset-items?timeout=900",data=json.dumps(body).encode(),headers={"Content-Type":"application/json","Authorization":"Bearer x"})
items=json.load(urllib.request.urlopen(r,timeout=1000))
json.dump(items,open('news/items.json','a'));print(json.dumps(items)[:1500])
for it in items:
    u=it.get('downloadUrl') or it.get('url_download') or it.get('kvStoreUrl')
    vid=it.get('id') or it.get('videoId') or 'x'
    if u:
        q=urllib.request.Request(u,headers={"Authorization":"Bearer x"})
        open(f'news/{vid}.mp4','wb').write(urllib.request.urlopen(q,timeout=600).read()); print('saved',vid)

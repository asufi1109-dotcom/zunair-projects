import json,os,subprocess,concurrent.futures as cf
from PIL import Image,ImageDraw,ImageFont
c=json.load(open('cands_all.json'))
# dedupe ids per shot
for k in c:
    seen=set();L=[]
    for x in c[k]:
        if x['src']!='pexels': continue
        if x['id'] in seen: continue
        seen.add(x['id']);L.append(x)
    c[k]=L
json.dump(c,open('cands_dd.json','w'))
jobs=[(k,i,x) for k in c for i,x in enumerate(c[k])]
def g(a):
    k,i,x=a;p=f'th/{k}.{i}.jpg'
    if not os.path.exists(p) or os.path.getsize(p)<1000:
        subprocess.run(['curl','-sL','--max-time','30','-o',p,x['thumb']])
with cf.ThreadPoolExecutor(6) as ex: list(ex.map(g,jobs))
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22)
keys=sorted(c)
for s in range(0,len(keys),5):
    ks=keys[s:s+5]; W=6; im=Image.new('RGB',(W*240,len(ks)*150),'black'); d=ImageDraw.Draw(im)
    for r,k in enumerate(ks):
        for i,x in enumerate(c[k][:W]):
            try: t=Image.open(f'th/{k}.{i}.jpg').convert('RGB').resize((236,133))
            except: continue
            im.paste(t,(i*240,r*150))
            d.text((i*240+4,r*150+2),f'{k}.{i} {x["src"][:2]}',fill='yellow',font=F,stroke_width=2,stroke_fill='black')
    im.save(f'sheets/s{s//5:02d}.jpg',quality=80)
print({k:len(c[k]) for k in c})

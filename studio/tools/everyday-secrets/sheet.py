import json,subprocess,os,concurrent.futures as cf
from PIL import Image,ImageDraw,ImageFont
c=json.load(open('cands.json')); F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22)
jobs=[(s,i,x) for s in c for i,x in enumerate(c[s]) if x['src']=='pexels']
def g(a):
    s,i,x=a; p=f'th/{s}.{i}.jpg'
    if not os.path.exists(p): subprocess.run(['curl','-sL','--max-time','30','-o',p,x['thumb']+('&w=320' if '?' in x['thumb'] else '?w=320')])
with cf.ThreadPoolExecutor(16) as ex: list(ex.map(g,jobs))
for s in c:
    J=[(i,x) for i,x in enumerate(c[s]) if x['src']=='pexels']
    W=6; H=(len(J)+W-1)//W; im=Image.new('RGB',(W*320,H*190),'black'); d=ImageDraw.Draw(im)
    for k,(i,x) in enumerate(J):
        try: t=Image.open(f'th/{s}.{i}.jpg').convert('RGB'); t.thumbnail((320,180)); im.paste(t,((k%W)*320,(k//W)*190))
        except Exception: pass
        d.text(((k%W)*320+5,(k//W)*190+5),f"{i} {x['q'][:14]} {x['dur']}s",font=F,fill='yellow',stroke_width=2,stroke_fill='black')
    im.save(f'sheets/{s}.jpg',quality=80)

# HD thumbnail composer: 2560x1440, text drawn at native res (ML1 formula)
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
S=2; W,H=1280*S,720*S; BAND=150*S
def font(sz):
    f=ImageFont.truetype('fonts/NastaliqVar.ttf',sz,layout_engine=ImageFont.Layout.RAQM); f.set_variation_by_name('Bold'); return f
def bb(f,t): return f.getbbox(t,direction='rtl',language='ur')
def build(src,segs,out,anchor=0.5,label=True):
    img=Image.new('RGB',(W,H),'black')
    b=Image.open(src).convert('RGB'); bh=H-BAND
    r=W/b.width; b=b.resize((W,int(b.height*r)),Image.LANCZOS)
    off=int((b.height-bh)*anchor); b=b.crop((0,off,W,off+bh))
    b=ImageEnhance.Color(b).enhance(1.08); b=ImageEnhance.Contrast(b).enhance(1.04)
    b=b.filter(ImageFilter.UnsharpMask(2,60,2))
    img.paste(b,(0,BAND))
    d=ImageDraw.Draw(img); sp=22*S; sz=240
    while True:
        f=font(sz); bs=[bb(f,t) for t,_ in segs]; ws=[x[2]-x[0] for x in bs]
        tot=sum(ws)+sp*(len(segs)-1); top=min(x[1] for x in bs); bot=max(x[3] for x in bs)
        if tot<=W-80 and bot-top<=BAND+20: break
        sz-=2
    x=(W+tot)//2; y=(BAND-(bot-top))//2-top
    for (t,c),w,bx in zip(segs,ws,bs):
        x-=w
        d.text((x-bx[0],y),t,font=f,fill=c,direction='rtl',language='ur',stroke_width=14,stroke_fill='black')
        d.text((x-bx[0],y),t,font=f,fill=c,direction='rtl',language='ur',stroke_width=3,stroke_fill=c)
        x-=sp
    if label:
        f=font(60); t='علامتی تصویر'; q=bb(f,t); w=q[2]-q[0]; h=q[3]-q[1]
        d.rectangle([24,H-h-60,24+w+40,H-24],fill=(0,0,0))
        d.text((44-q[0],H-h-44-q[1]),t,font=f,fill=(255,255,255),direction='rtl',language='ur')
    img.save(out,quality=92,subsampling=0); print(out,sz)

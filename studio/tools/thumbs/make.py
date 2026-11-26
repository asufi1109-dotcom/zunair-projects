from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import sys
W,H=1280,720
F='fonts/NastaliqVar.ttf'
Y=(255,222,0); Wh=(255,255,255)
def font(sz):
    f=ImageFont.truetype(F,sz,layout_engine=ImageFont.Layout.RAQM)
    try: f.set_variation_by_name('Bold')
    except Exception as e: print(e)
    return f
def seg_w(f,t): 
    b=f.getbbox(t,direction='rtl',language='ur'); return b[2]-b[0],b
def draw_line(img,segs,y0,y1,maxsz):
    d=ImageDraw.Draw(img); sp=18
    sz=maxsz
    while True:
        f=font(sz); ws=[seg_w(f,t)[0] for t,_ in segs]; tot=sum(ws)+sp*(len(segs)-1)
        hs=[seg_w(f,t)[1] for t,_ in segs]; top=min(b[1] for b in hs); bot=max(b[3] for b in hs)
        if tot<=W-50 and bot-top<=(y1-y0)-8: break
        sz-=2
    x=(W+tot)//2; y=y0+((y1-y0)-(bot-top))//2-top
    for (t,c),w in zip(segs,ws):
        x-=w; b=seg_w(f,t)[1]
        d.text((x-b[0],y),t,font=f,fill=c,direction='rtl',language='ur',stroke_width=3,stroke_fill=(0,0,0))
        x-=sp
def person(path,h,crop=None,flip=False):
    p=Image.open(path).convert('RGBA')
    if crop: p=p.crop(crop)
    if flip: p=p.transpose(Image.FLIP_LEFT_RIGHT)
    r=h/p.height; p=p.resize((int(p.width*r),h),Image.LANCZOS)
    rgb=p.convert('RGB'); a=p.getchannel('A')
    rgb=ImageEnhance.Contrast(rgb).enhance(1.08); rgb=ImageEnhance.Color(rgb).enhance(1.12)
    rgb=ImageEnhance.Brightness(rgb).enhance(1.03)
    rgb=rgb.filter(ImageFilter.UnsharpMask(radius=2,percent=120,threshold=2))
    p=rgb.convert('RGBA'); p.putalpha(a); return p
def build(bg,lines,pp,out,band=150,px=None,ph=600,crop=None,flip=False):
    img=Image.new('RGB',(W,H),'black')
    b=Image.open(bg).convert('RGB'); bh=H-band
    r=max(W/b.width,bh/b.height); b=b.resize((int(b.width*r)+1,int(b.height*r)+1),Image.LANCZOS)
    b=b.crop(((b.width-W)//2,(b.height-bh)//2,(b.width-W)//2+W,(b.height-bh)//2+bh))
    b=ImageEnhance.Color(b).enhance(1.15); b=ImageEnhance.Contrast(b).enhance(1.06)
    img.paste(b,(0,band))
    p=person(pp,ph,crop,flip)
    x=px if px is not None else W-p.width+10
    # glow
    a=p.getchannel('A').filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(8))
    glow=Image.new('RGBA',p.size,(255,255,255,0)); glow.putalpha(a.point(lambda v:int(v*0.85)))
    img.paste(glow,(x,H-p.height),glow); img.paste(p,(x,H-p.height),p)
    n=len(lines); lh=(band-6)//n
    for i,l in enumerate(lines): draw_line(img,l,4+i*lh,4+(i+1)*lh,110 if n==1 else 70)
    img.save(out,quality=95); print(out)

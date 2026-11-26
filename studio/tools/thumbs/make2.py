from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H=1280,720; BAND=150
def font(sz):
    f=ImageFont.truetype('fonts/NastaliqVar.ttf',sz,layout_engine=ImageFont.Layout.RAQM); f.set_variation_by_name('Bold'); return f
def bb(f,t): return f.getbbox(t,direction='rtl',language='ur')
def build(src,segs,out,anchor=1.0):
    img=Image.new('RGB',(W,H),'black')
    b=Image.open(src).convert('RGB'); bh=H-BAND
    r=W/b.width; b=b.resize((W,int(b.height*r)),Image.LANCZOS)
    off=int((b.height-bh)*anchor); b=b.crop((0,off,W,off+bh))
    b=ImageEnhance.Color(b).enhance(1.1); b=b.filter(ImageFilter.UnsharpMask(1.5,80,2))
    img.paste(b,(0,BAND))
    d=ImageDraw.Draw(img); sp=22; sz=120
    while True:
        f=font(sz); bs=[bb(f,t) for t,_ in segs]; ws=[x[2]-x[0] for x in bs]
        tot=sum(ws)+sp*(len(segs)-1); top=min(x[1] for x in bs); bot=max(x[3] for x in bs)
        if tot<=W-40 and bot-top<=BAND+10: break
        sz-=2
    x=(W+tot)//2; y=(BAND-(bot-top))//2-top
    for (t,c),w,bx in zip(segs,ws,bs):
        x-=w
        d.text((x-bx[0],y),t,font=f,fill=c,direction='rtl',language='ur',stroke_width=7,stroke_fill='black')
        d.text((x-bx[0],y),t,font=f,fill=c,direction='rtl',language='ur',stroke_width=2,stroke_fill=c)
        x-=sp
    img.save(out,quality=96); print(out,sz)

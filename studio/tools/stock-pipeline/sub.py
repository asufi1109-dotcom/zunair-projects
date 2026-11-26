from PIL import Image,ImageDraw,ImageFont,ImageFilter
import math
W,H=1920,1080;FPS=30;N=FPS*4
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',54)
def ease(t): return 1-(1-t)**3
def rr(d,box,r,fill): d.rounded_rectangle(box,r,fill=fill)
def bell(d,cx,cy,s,ang,col):
    pts=[]
    for a in range(0,181,10):
        x=math.cos(math.radians(a));y=math.sin(math.radians(a))
    im=Image.new('RGBA',(int(s*2.4),int(s*2.6)),(0,0,0,0));g=ImageDraw.Draw(im)
    w=im.width;h=im.height
    g.ellipse([w*0.27,h*0.1,w*0.73,h*0.55],fill=col)
    g.polygon([(w*0.27,h*0.33),(w*0.73,h*0.33),(w*0.85,h*0.75),(w*0.15,h*0.75)],fill=col)
    g.rounded_rectangle([w*0.08,h*0.7,w*0.92,h*0.8],8,fill=col)
    g.ellipse([w*0.4,h*0.78,w*0.6,h*0.95],fill=col)
    g.ellipse([w*0.45,h*0.02,w*0.55,h*0.12],fill=col)
    im=im.rotate(ang,resample=Image.BICUBIC,center=(w/2,h*0.07))
    return im
for i in range(N):
    t=i/FPS
    im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im)
    a=ease(min(1,t/0.4)) if t<3.5 else max(0,1-(t-3.5)/0.5)
    yo=int((1-ease(min(1,t/0.4)))*120)
    clicked=t>1.3
    bw,bh=560,120;x0=(W-bw)//2-70;y0=860+yo
    # shadow
    sh=Image.new('RGBA',(W,H),(0,0,0,0));ImageDraw.Draw(sh).rounded_rectangle([x0+6,y0+10,x0+bw+6+150,y0+bh+10],30,fill=(0,0,0,int(140*a)))
    im=Image.alpha_composite(im,sh.filter(ImageFilter.GaussianBlur(12)));d=ImageDraw.Draw(im)
    pulse=1+0.05*math.sin(t*12) if 0.5<t<1.3 else 1
    if 1.25<t<1.45: pulse=0.93
    cx=x0+bw/2;cy=y0+bh/2;bw2=bw*pulse;bh2=bh*pulse
    col=(110,110,110,int(255*a)) if clicked else (230,20,20,int(255*a))
    rr(d,[cx-bw2/2,cy-bh2/2,cx+bw2/2,cy+bh2/2],30,col)
    # play icon
    px=cx-bw2/2+40;py=cy
    rr(d,[px,py-28,px+80,py+28],14,(255,255,255,int(255*a)))
    d.polygon([(px+30,py-14),(px+30,py+14),(px+56,py)],fill=col)
    txt='SUBSCRIBED' if clicked else 'SUBSCRIBE'
    d.text((px+105,cy),txt,font=F,fill=(255,255,255,int(255*a)),anchor='lm')
    # bell button
    bx=x0+bw+30;rr(d,[bx,y0,bx+120,y0+bh],30,(255,255,255,int(255*a)))
    ang=0
    if t>2.0: ang=25*math.sin((t-2.0)*25)*max(0,1-(t-2.0)/1.0)
    b=bell(d,0,0,36,ang,(30,30,30,int(255*a)) if t<2.0 else (230,20,20,int(255*a)))
    im.alpha_composite(b,(int(bx+60-b.width/2),int(y0+bh/2-b.height/2+4)))
    # cursor hand: simple arrow
    if 0.6<t<2.6:
        tt=min(1,(t-0.6)/0.6) if t<2.0 else 1
        tx=cx+60;ty=cy+20
        if t>1.6: k=min(1,(t-1.6)/0.4);tx=tx+(bx+60-tx)*ease(k);ty=ty+(y0+bh/2+20-ty)*ease(k)
        sx=tx+300*(1-ease(tt));sy=ty+200*(1-ease(tt))
        ar=[(0,0),(0,52),(13,40),(24,64),(34,59),(23,36),(40,36)]
        d.polygon([(sx+x,sy+y) for x,y in ar],fill=(255,255,255,int(255*a)),outline=(0,0,0,int(255*a)),width=3)
    im.save(f'sub/fr/{i:03d}.png')

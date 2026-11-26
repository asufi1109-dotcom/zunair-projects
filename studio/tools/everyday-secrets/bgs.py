import numpy as np,subprocess,os,sys
W,H,N=1920,1080,120
os.makedirs('bg',exist_ok=True)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def col(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16) for i in (0,2,4)],np.float32)
def mix(a,b,t): t=np.clip(t,0,1)[...,None]; return a*(1-t)+b*t
def stripes(f):  # moving diagonal stripes, indigo
    p=((xx+yy*0.6+f*(160/N)*1)%160)/160
    t=(p<0.5).astype(np.float32)*0.6+0.2*(yy/H)
    return mix(col('1b1f5e'),col('3b2f9e'),t)
def halftone(f):  # coral dots on cream, sliding
    s=48; ox=f*(s/N)*2
    cx=((xx+ox)%s)-s/2; cy=((yy+ox*0.5)%s)-s/2
    r=6+10*(0.5+0.5*np.sin((xx+yy)/300+f/N*2*np.pi))
    t=(np.sqrt(cx*cx+cy*cy)<r).astype(np.float32)
    return mix(col('fff1e0'),col('ff7a59'),t*0.85)
def blobs(f):  # teal->purple gradient with moving soft blobs
    a=f/N*2*np.pi
    base=mix(col('0f766e'),col('6d28d9'),(xx/W*0.7+yy/H*0.3))
    for (px,py,rad,c,ph) in [(0.3,0.4,420,'22d3ee',0),(0.7,0.6,500,'f472b6',2),(0.5,0.2,350,'a3e635',4)]:
        cx=W*(px+0.08*np.cos(a+ph)); cy=H*(py+0.08*np.sin(a+ph))
        t=np.exp(-((xx-cx)**2+(yy-cy)**2)/(2*rad**2))*0.55
        base=mix(base,col(c),t)
    return base
def grid(f):  # chalkboard graph paper scrolling
    s=60; o=f*(s/N)
    gx=((xx+o)%s)<2; gy=((yy+o)%s)<2; g2=((xx+o)%(s*5)<4)|((yy+o)%(s*5)<4)
    base=mix(col('0b2e22'),col('134e3a'),yy/H)
    t=(gx|gy).astype(np.float32)*0.25+g2.astype(np.float32)*0.35
    return mix(base,col('d9f99d'),t)
def squares(f):  # concentric squares zooming, mustard/brown
    d=np.maximum(abs(xx-W/2)/W*16/9,abs(yy-H/2)/H)
    p=(d*12-f/N*2)%2
    t=(p<1).astype(np.float32)
    return mix(col('b45309'),col('fbbf24'),t*0.8+0.1)
def dots(f):  # dark starfield drifting
    rng=np.random.default_rng(3); n=260
    px=rng.uniform(0,W,n); py=rng.uniform(0,H,n); sz=rng.uniform(1.5,5,n); sp=rng.integers(1,4,n)
    img=mix(col('0a0f24'),col('1e1b4b'),yy/H)
    out=img.copy()
    for i in range(n):
        x=(px[i]+f*sp[i]*W/N/4)%W; y=py[i]
        x0,x1=int(max(0,x-12)),int(min(W,x+12)); y0,y1=int(max(0,y-12)),int(min(H,y+12))
        sub=np.exp(-((xx[y0:y1,x0:x1]-x)**2+(yy[y0:y1,x0:x1]-y)**2)/(2*sz[i]**2))
        out[y0:y1,x0:x1]=mix(out[y0:y1,x0:x1],col('c7d2fe'),sub)
    return out
FX={'stripes':stripes,'halftone':halftone,'blobs':blobs,'grid':grid,'squares':squares,'dots':dots}
for name in (sys.argv[1:] or FX):
    out=f'bg/{name}.mp4'
    if os.path.exists(out): continue
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',out+'.tmp.mp4'],stdin=subprocess.PIPE)
    for f in range(N): p.stdin.write(FX[name](f).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); os.rename(out+'.tmp.mp4',out); print(name,flush=True)

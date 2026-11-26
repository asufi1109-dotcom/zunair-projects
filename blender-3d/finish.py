# usage: python3 finish.py <name>  -> out/<name>.mp4 (1080x1920, 30fps, 10s, labels + SFX)
import sys,subprocess,os,math,numpy as np,wave
from PIL import Image,ImageDraw,ImageFont,ImageFilter
N=sys.argv[1]; D=os.path.dirname(os.path.abspath(__file__)); O=f'{D}/out'
LAB={ # (text, start, end, y, style)
 'diff':[('DIFFERENTIAL',0,10,150,'title'),('STRAIGHT = SAME SPEED',0.3,4.2,330,'tag'),('TURNING = OUTER WHEEL FASTER',4.6,10,330,'tagr')],
 'steer':[('RACK & PINION',0,10,150,'title'),('TURN LEFT',1.7,3.6,330,'tag'),('TURN RIGHT',4.4,6.6,330,'tagr'),('STRAIGHT',7.6,10,330,'tag')],
 'turbo':[('TURBOCHARGER',0,10,150,'title'),('EXHAUST SPINS TURBINE',0.3,3.0,330,'tagr'),('COMPRESSOR PUSHES AIR',3.0,5.4,330,'tag'),('BOOST!',5.6,10,330,'tagr')],
}[N]
def label(text,style,path):
    W=1080; im=Image.new('RGBA',(W,240),(0,0,0,0)); d=ImageDraw.Draw(im)
    size=96 if style=='title' else 64
    while True:
        f=ImageFont.truetype(f'{D}/Montserrat.ttf',size); f.set_variation_by_name('Black' if style=='title' else 'ExtraBold')
        bb=d.textbbox((0,0),text,font=f)
        if bb[2]-bb[0]<=930 or size<30: break
        size-=2
    tw,th=bb[2]-bb[0],bb[3]-bb[1]; x=(W-tw)//2; y=40
    if style=='title':
        sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).text((x+6,y+8-bb[1]),text,font=f,fill=(0,0,0,150)); im=Image.alpha_composite(im,sh.filter(ImageFilter.GaussianBlur(6))); d=ImageDraw.Draw(im)
        d.text((x,y-bb[1]),text,font=f,fill=(255,255,255,255),stroke_width=7,stroke_fill=(10,10,20,255))
    else:
        bg=(255,213,0,255) if style=='tag' else (255,40,90,255); fg=(15,15,20,255) if style=='tag' else (255,255,255,255)
        pad=26; d.rounded_rectangle((x-pad,y-16,x+tw+pad,y+th+22),radius=22,fill=bg,outline=(15,15,20,255),width=5)
        d.text((x,y-bb[1]),text,font=f,fill=fg)
    im.save(path)
inputs=[]; filt=[]
for i,(t,a,b,y,st) in enumerate(LAB):
    p=f'{O}/{N}_lab{i}.png'; label(t,st,p); inputs+=['-i',p]
# SFX (no music): mechanical hum/whine tied to the motion
sr=48000; T=10.0; t=np.arange(int(sr*T))/sr
def sm(x): x=np.clip(x,0,1); return x*x*(3-2*x)
rng=np.random.default_rng(1); noise=rng.standard_normal(len(t))
def lp(x,a): 
    y=np.zeros_like(x); acc=0.0
    import scipy.signal as ss; b,aa=ss.butter(2,a,fs=sr); return ss.lfilter(b,aa,x)
if N=='diff':
    sp=1+0.35*sm((t-4)/0.8)
    ph=np.cumsum(2*np.pi*90*sp/sr); y=0.25*np.sin(ph)+0.12*np.sin(3*ph)+0.08*np.sin(np.cumsum(2*np.pi*28*12*sp/sr/4))
    y+=0.10*lp(noise,600); y+=0.25*sm((t-4)/0.3)*np.exp(-np.clip(t-4.3,0,9)*3)*lp(noise,2500)
elif N=='steer':
    import importlib.util
    th=np.interp(t,[0,1.5,2.7,3.5,5.1,6.5,7.9,8.5,10],[0,0,2.4,2.4,-2.4,-2.4,0,0,0]); v=np.abs(np.gradient(th,1/sr)); v=np.convolve(v,np.ones(2400)/2400,'same')
    clk=np.zeros_like(t); ph=np.cumsum(v*6/sr); idx=np.where(np.diff(np.floor(ph))>0)[0]
    for k in idx: 
        n=min(900,len(t)-k); clk[k:k+n]+=np.exp(-np.arange(n)/120)*np.sin(np.arange(n)*2*np.pi*2400/sr)*0.35
    y=clk+0.18*np.clip(v,0,3)/3*lp(noise,900)+0.04*lp(noise,300)
else:
    r=0.35+1.6*sm((t-3)/2); f0=300+3200*sm((t-3)/2.2)
    y=0.18*np.sin(np.cumsum(2*np.pi*f0/sr))*(0.3+0.7*sm((t-3)/2))
    y+=0.2*lp(noise,900)*(0.4+0.6*r/1.95)+0.08*np.sin(np.cumsum(2*np.pi*55/sr))
    y+=0.3*np.exp(-np.clip(t-5.5,0,9)*4)*(t>5.5)*lp(noise,5000)
y*=np.clip(t/0.15,0,1)*np.clip((T-t)/0.4,0,1); y=y/np.max(np.abs(y))*0.7
w=wave.open(f'{O}/{N}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((y*32767).astype(np.int16).tobytes()); w.close()
# video
fc=f"[0:v]fps=15,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1,hqdn3d=3:2:4:4,scale=1080:1920:flags=lanczos,unsharp=5:5:0.6[v0]"
last='v0'
for i,(tx,a,b,yy,st) in enumerate(LAB):
    fade=f"[{i+1}:v]format=rgba,fade=t=in:st={a}:d=0.15:alpha=1,fade=t=out:st={max(a,b-0.15)}:d=0.15:alpha=1[l{i}]"
    fc+=f";{fade};[{last}][l{i}]overlay=0:{yy}:enable='between(t,{a},{b})'[o{i}]"; last=f'o{i}'
cmd=['ffmpeg','-y','-v','error','-framerate','15','-i',f'{O}/{N}/f_%04d.png']+[x for p in inputs for x in (['-loop','1','-t','10']+[p] if p!='-i' else [])]
# rebuild inputs properly
cmd=['ffmpeg','-y','-v','error','-framerate','15','-pattern_type','glob','-i',f'{O}/{N}/f_*.png']
for i in range(len(LAB)): cmd+=['-loop','1','-framerate','30','-t','10','-i',f'{O}/{N}_lab{i}.png']
cmd+=['-i',f'{O}/{N}.wav','-filter_complex',fc,'-map',f'[{last}]','-map',f'{len(LAB)+1}:a','-t','10','-c:v','libx264','-profile:v','high','-pix_fmt','yuv420p','-b:v','8M','-r','30','-c:a','aac','-b:a','192k',f'{O}/{N}.mp4']
subprocess.run(cmd,check=True); print('done',N)

#!/usr/bin/env python3
# Original cinematic documentary bed modeled on reference analysis:
# ~80 BPM, F# minor, heavy sub-bass swells, pulsing low ostinato, airy pads, soft percussion.
import numpy as np, soundfile as sf, sys
SR=44100; BPM=80; beat=60/BPM; bar=4*beat
DUR=float(sys.argv[1]) if len(sys.argv)>1 else 240
N=int(DUR*SR); L=np.zeros(N); R=np.zeros(N)
rng=np.random.default_rng(7)
def hz(m): return 440*2**((m-69)/12)
# F#m - D - A - C#(sus) , 2 bars each
prog=[(42,[54,57,61]),(38,[50,54,57]),(45,[52,57,61]),(37,[49,54,56])]
def add(sig,start,pan=0.0,gain=1.0):
    i=int(start*SR); j=min(N,i+len(sig))
    if j<=i: return
    s=sig[:j-i]*gain
    L[i:j]+=s*np.sqrt((1-pan)/2); R[i:j]+=s*np.sqrt((1+pan)/2)
def env(n,a,r):
    e=np.ones(n); a=int(a*SR); r=int(r*SR)
    if a: e[:a]=np.linspace(0,1,a)
    if r: e[-r:]*=np.linspace(1,0,r)
    return e
def saw(f,t,det=0):
    out=0
    for d in (-det,0,det):
        ph=(f*(1+d)*t)%1; out=out+(2*ph-1)
    return out/3
def lp(x,a):  # one-pole lowpass
    y=np.empty_like(x); s=0.0
    for k in range(0,len(x),4096):
        seg=x[k:k+4096]
        from scipy.signal import lfilter
        y[k:k+4096],zi=lfilter([a],[1,a-1],seg,zi=[s*(1-a)]) if False else (lfilter([a],[1,a-1],seg),None)
    return y
from scipy.signal import lfilter, butter
def filt(x,fc,kind='low'):
    b,a=butter(2,fc/(SR/2),kind); return lfilter(b,a,x)
t_bar=2*bar; nb=int(DUR/t_bar)+1
for k in range(nb):
    st=k*t_bar; root,ch=prog[k%4]
    n=int((t_bar+1.5)*SR); t=np.arange(n)/SR
    # sub drone swell
    sub=np.sin(2*np.pi*hz(root-12)*t)*0.5+np.sin(2*np.pi*hz(root)*t)*0.2
    sw=np.sin(np.pi*np.clip(t/(t_bar+1.5),0,1))**1.5
    add(sub*sw,st,0,0.55)
    # pad
    pad=sum(saw(hz(m),t,0.004) for m in ch)/3
    pad=filt(pad,1400)*env(n,1.2,1.5)
    add(pad,st,-0.3,0.10); add(pad,st+0.01,0.3,0.10)
    # high airy shimmer (2-2.5 kHz band)
    sh=sum(np.sin(2*np.pi*hz(m+24)*t)*(0.5+0.5*np.sin(2*np.pi*0.3*t+m)) for m in ch)/3
    add(sh*env(n,2,2),st,0.5,0.025)
    # bass ostinato 8ths (starts bar 4)
    if k>=2:
        for e in range(16):
            tn=st+e*beat/2; m=root-12+(7 if e%8 in (3,7) else 0)
            nn=int(beat/2*SR); tt=np.arange(nn)/SR
            s=filt(saw(hz(m),tt),500)*np.exp(-tt*6)
            add(s,tn,0,0.22)
    # percussion: low taiko-ish hit on 1 and 3, soft tick on 8ths
    for b_ in range(8):
        tb=st+b_*beat
        if b_%2==0:
            nn=int(0.8*SR); tt=np.arange(nn)/SR
            f=60+80*np.exp(-tt*25)
            hit=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*5)+filt(rng.normal(0,1,nn),900)*np.exp(-tt*30)*0.3
            add(hit,tb,0,0.35 if k>=1 else 0.15)
        if k>=4:
            nn=int(0.05*SR); tick=filt(rng.normal(0,1,nn),6000,'high')*np.exp(-np.arange(nn)/SR*80)
            add(tick,tb,0.4,0.05); add(tick,tb+beat/2,-0.4,0.03)
    # sparse bell/piano motif every other block
    if k%2==1 and k>=3:
        mel=[ch[2]+12,ch[1]+12,ch[0]+12,ch[1]+12]
        for i_,m in enumerate(mel):
            nn=int(2.5*SR); tt=np.arange(nn)/SR
            s=(np.sin(2*np.pi*hz(m)*tt)+0.3*np.sin(2*np.pi*hz(m)*2*tt))*np.exp(-tt*1.8)
            add(s,st+i_*beat*1.5,0.2*(-1)**i_,0.07)
    # riser into every 8-bar phrase
    if k%4==3:
        nn=int(bar*SR); tt=np.arange(nn)/SR
        r=filt(rng.normal(0,1,nn),3000)*(tt/bar)**2
        add(r,st+t_bar-bar,0,0.05)
# simple reverb: feedback delays
for d,g in ((0.031,0.35),(0.047,0.3),(0.071,0.25),(0.113,0.2)):
    k=int(d*SR); L[k:]+=g*R[:-k]*0.5; R[k:]+=g*L[:-k]*0.5
mix=np.stack([L,R],1)
fade=int(4*SR); mix[:int(2*SR)]*=np.linspace(0,1,int(2*SR))[:,None]; mix[-fade:]*=np.linspace(1,0,fade)[:,None]
mix=np.tanh(mix*1.2)
mix/=np.abs(mix).max()/0.89
sf.write(sys.argv[2] if len(sys.argv)>2 else 'cinematic_bed.wav',mix.astype(np.float32),SR,subtype='PCM_16')
print('ok',DUR)

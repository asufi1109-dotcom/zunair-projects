import numpy as np,wave,sys
SR=44100; BPM=116; beat=60/BPM; T=float(sys.argv[1]) if len(sys.argv)>1 else 520
n=int(T*SR); out=np.zeros(n,np.float32)
rng=np.random.default_rng(1)
def note(f,dur,amp,kind='pluck'):
    t=np.arange(int(dur*SR))/SR
    if kind=='pluck': env=np.exp(-t*9); w=np.sin(2*np.pi*f*t)+0.35*np.sin(4*np.pi*f*t)+0.12*np.sin(6*np.pi*f*t)
    elif kind=='marimba': env=np.exp(-t*14); w=np.sin(2*np.pi*f*t)+0.2*np.sin(2*np.pi*f*4*t)
    else: env=np.exp(-t*4); w=np.sin(2*np.pi*f*t)
    a=np.minimum(1,t*400)
    return (w*env*a*amp).astype(np.float32)
def add(x,t0):
    i=int(t0*SR)
    if i>=n: return
    e=min(n,i+len(x)); out[i:e]+=x[:e-i]
def hz(m): return 440*2**((m-69)/12)
prog=[[60,64,67],[57,60,64],[53,57,60],[55,59,62]]  # C Am F G
bass=[36,33,29,31]
mel=[0,2,1,2, 0,1,2,1]
bar=4*beat; t=0; k=0
while t<T:
    ch=prog[k%4]
    add(note(hz(bass[k%4]),beat*1.8,0.35,'bass'),t); add(note(hz(bass[k%4]),beat*1.5,0.3,'bass'),t+2*beat)
    for e in range(8):
        tt=t+e*beat/2
        add(note(hz(ch[mel[e]]+12),0.5,0.16,'pluck'),tt)
        if e%2==1: add(note(hz(ch[(e//2)%3]+24),0.35,0.07,'marimba'),tt+beat/4)
    for b in range(4):
        kt=np.arange(int(0.15*SR))/SR; add((np.sin(2*np.pi*(55+90*np.exp(-kt*30))*kt)*np.exp(-kt*25)*0.35).astype(np.float32),t+b*beat) if b in (0,2) else None
        if b in (1,3):
            cl=rng.standard_normal(int(0.12*SR)).astype(np.float32)*np.exp(-np.arange(int(0.12*SR))/SR*35).astype(np.float32)*0.12; add(cl,t+b*beat)
        hh=rng.standard_normal(int(0.04*SR)).astype(np.float32); hh=np.diff(hh,prepend=0)*np.exp(-np.arange(len(hh))/SR*90).astype(np.float32)*0.05; add(hh,t+b*beat+beat/2)
    t+=bar; k+=1
fade=int(3*SR); out[-fade:]*=np.linspace(1,0,fade); out[:SR]*=np.linspace(0,1,SR)
out/=np.abs(out).max()*1.1
with wave.open('music.wav','wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes())

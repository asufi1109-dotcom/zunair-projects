import json,re,subprocess,sys,os,difflib,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
exec(open('plan.py').read())
FONT='/workspace/projects/530c90f0-894a-4461-94a7-0200d21d08a7/work/export/data/workspace/work/production/fonts/NotoNastaliqUrdu.ttf'
LAT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
SFX='/workspace/projects/530c90f0-894a-4461-94a7-0200d21d08a7/work/murghi/sfx/'
VOICE=sys.argv[1] if len(sys.argv)>1 else 'voice.wav'
XF=0.4
INTRO=9.9
def run(c): subprocess.run(c,check=True)
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
norm=lambda w:re.sub(r'[^\w]','',w).replace('ي','ی').replace('ك','ک').replace('ہ','ه').replace('ھ','ه').replace('ۃ','ه')
# ---- ASR + align
if not os.path.exists('asr.json'):
    from faster_whisper import WhisperModel
    import numpy as np
    m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4)
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',VOICE,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout,np.int16).astype(np.float32)/32768
    segs,_=m.transcribe(a,language='ur',word_timestamps=True,beam_size=1,initial_prompt=open('script.txt').read()[:400])
    W=[(w.start,w.end,w.word) for s in segs for w in s.words]
    json.dump(W,open('asr.json','w'),ensure_ascii=False)
W=json.load(open('asr.json')); T=dur(VOICE)
sw=open('script.txt').read().split()
sm=difflib.SequenceMatcher(None,[norm(x) for x in sw],[norm(x[2]) for x in W],autojunk=False)
mp={}
for b in sm.get_matching_blocks():
    for k in range(b.size): mp[b.a+k]=b.b+k
def wt(i):
    # time of script word i (interpolate)
    if i in mp: return W[mp[i]][0]
    lo=max([k for k in mp if k<i],default=None); hi=min([k for k in mp if k>i],default=None)
    tl=W[mp[lo]][1] if lo is not None else 0; th=W[mp[hi]][0] if hi is not None else T
    il=lo if lo is not None else -1; ih=hi if hi is not None else len(sw)
    return tl+(th-tl)*(i-il)/(ih-il)
# anchor -> script word index, sequential
txt=' '.join(sw); pos=0; starts=[]
for a,c,o in P:
    k=txt.index(a,pos); pos=k+len(a); starts.append(len(txt[:k].split()))
times=[0.0]+[max(0,wt(i)-0.15) for i in starts[1:]]+[T+0.6]
BAB=[w[0] for w in W if 'باب' in w[2]]
k=0
for i,(a,c,o) in enumerate(P):
    if o and o[0]=='ch':
        if k<len(BAB) and abs(BAB[k]-times[i])<25: times[i]=max(times[i-1]+1,BAB[k]-0.2)
        k+=1
SUBT={}
for i,(a,c,o) in enumerate(P):
    if o and o[0]=='sub':
        t0,t1=times[i],times[i+1]
        hits=[w[0] for w in W if t0<=w[0]<=t1 and any(x in w[2] for x in ['سبسک','سپسک','سبسر','سپسڈ'])]
        SUBT[i]=min(t1-4.8,max(t0+0.5,(hits[0]-1.2) if hits else t1-5.0))
print('chapters',[round(x,1) for x in BAB],'subs',SUBT)
print('matched',len(mp),'/',len(sw),'asr',len(W))
# ---- overlays (competitor style)
def fnt(p,s): return ImageFont.truetype(p,s)
def txtimg(lines):
    im=Image.new('RGBA',(1920,1080),(0,0,0,0)); d=ImageDraw.Draw(im); return im,d
def chapter(n,title):
    im,d=txtimg(0); f1=fnt(FONT,46); f2=fnt(FONT,104)
    w=d.textlength(n,font=f1,direction='rtl',language='ur') if False else d.textbbox((0,0),n,font=f1)[2]
    d.text((960,560),n,font=f1,fill=(255,204,0),anchor='ms')
    d.rectangle((960-60,590,960+60,596),fill=(255,204,0))
    sh=Image.new('RGBA',im.size,(0,0,0,0)); ds=ImageDraw.Draw(sh); ds.text((963,760),title,font=f2,fill=(0,0,0,200),anchor='ms'); sh=sh.filter(ImageFilter.GaussianBlur(6))
    im=Image.alpha_composite(sh,im); d=ImageDraw.Draw(im)
    d.text((960,755),title,font=f2,fill='white',anchor='ms'); return im
def stat(big,label):
    im,d=txtimg(0)
    f1=fnt(FONT if re.search(r'[\u0600-\u06ff]',big) else LAT,112 if re.search(r'[\u0600-\u06ff]',big) else 120); f2=fnt(FONT,50)
    x=170
    d.text((x,560),big,font=f1,fill=(255,200,40),anchor='ls',stroke_width=6,stroke_fill=(20,15,5))
    bb=d.textbbox((x,560),big,font=f1,anchor='ls')
    d.text((x,665),label,font=f2,fill='white',anchor='ls',stroke_width=4,stroke_fill=(0,0,0))
    return im
os.makedirs('seg',exist_ok=True); os.makedirs('ov',exist_ok=True)
# ---- shots
shots=[]
for i,(a,c,o) in enumerate(P):
    t0,t1=times[i],times[i+1]; L=t1-t0; n=len(c)
    vc=[x for x in c if x.startswith('v')]; hc=[x for x in c if not x.startswith('v')] or c
    Lv=1.8*len(vc); Lh=L-Lv; m=max(len(hc),int(round(Lh/5.2)))
    seq=[dict(clip=hc[j%len(hc)],d=Lh/m) for j in range(m)]
    if i in SUBT:
        a1=SUBT[i]-t0; rest=L-a1-4.6
        seq=[dict(clip=hc[0],d=a1),dict(clip=hc[1%len(hc)],d=4.6,sub=1)]
        nr=max(1,int(round(rest/5.2))); seq+=[dict(clip=hc[(2+q)%len(hc)],d=rest/nr) for q in range(nr)]
    for q,x in enumerate(vc): seq.insert(min(len(seq),1+2*q),dict(clip=x,d=1.8))
    for j,sh in enumerate(seq):
        sh.update(ov=o if (j==0 and o and o[0]!='sub') else None,seg=i); shots.append(sh)
used={}
def render(k,s):
    out=f'seg/{k:03d}.mp4'; D=s['d']+XF
    if os.path.exists(out+'.ok'): return out
    src=f'clips/{s["clip"]}.mp4'; cd=dur(src); off=s['off']
    sp=min(1.0,cd/D) if cd<D else 1.0
    vf=(f"setpts={1/sp:.4f}*PTS," if sp<1 else '')+f"scale=2016:1134:force_original_aspect_ratio=increase,crop=2016:1134,crop=1920:1080:x='48*t/{D:.2f}':y='27*t/{D:.2f}',fps=30,format=yuv420p,eq=saturation=1.08:contrast=1.04"
    if s['clip'].startswith('v'):
        pre=(f"setpts={1/sp:.4f}*PTS," if sp<1 else '')
        vf=f"{pre}fps=30,split[bg][fg];[bg]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,boxblur=40:5,eq=brightness=-0.12[bgb];[fg]scale=-2:1080,eq=saturation=1.08:contrast=1.04[fgs];[bgb][fgs]overlay=(W-w)/2:0,format=yuv420p"
    inputs=['-ss',f'{off:.2f}','-i',src]; fc=f'[0:v]{vf}[v0]'; last='v0'
    o=s['ov']
    if o:
        p=f'ov/{k:03d}.png'; (chapter(o[1],o[2]) if o[0]=='ch' else stat(o[1],o[2])).save(p)
        inputs+=['-loop','1','-t',f'{D:.2f}','-i',p]
        a0,a1=0.25,min(D-0.3,3.2)
        if o[0]=='ch': fc+=f";[v0]eq=brightness=-0.18:enable='between(t,0,{a1+0.3:.2f})'[v0d]"; last='v0d'
        fc+=f";[1:v]format=rgba,fade=in:st={a0}:d=0.35:alpha=1,fade=out:st={a1}:d=0.3:alpha=1[o];[{last}][o]overlay=0:0:shortest=1[v1]"; last='v1'
    if s.get('sub'):
        n_=len([x for x in inputs if x=='-i'])
        inputs+=['-itsoffset','0.3','-i','sub/subscribe.mov']
        fc+=f";[{n_}:v]format=rgba[sb];[{last}][sb]overlay=0:0:eof_action=pass[vs]"; last='vs'
    run(['ffmpeg','-y','-v','error',*inputs,'-filter_complex',fc,'-map',f'[{last}]','-t',f'{D:.3f}','-an','-c:v','libx264','-pix_fmt','yuv420p','-preset','ultrafast','-crf','20','-threads','2',out])
    open(out+'.ok','w').close()
    return out
import concurrent.futures as cf
for k,s_ in enumerate(shots):
    cdur=dur(f'clips/{s_["clip"]}.mp4'); off=used.get(s_['clip'],0.0); D=s_['d']+XF
    if off+D>cdur: off=0.0
    s_['off']=off; used[s_['clip']]=off+D
with cf.ThreadPoolExecutor(2) as ex: segs=list(ex.map(lambda a: render(*a),enumerate(shots)))
print('shots',len(shots))
# ---- xfade chain in batches
def chain(files,out):
    ins=[];fc=[];off=0;prev='0:v'
    for i,f in enumerate(files): ins+=['-i',f]
    ds=[dur(f) for f in files]
    for i in range(1,len(files)):
        off+=ds[i-1]-XF; lab=f'x{i}'
        fc.append(f'[{prev}][{i}:v]xfade=transition=fade:duration={XF}:offset={off:.3f}[{lab}]'); prev=lab
    run(['ffmpeg','-y','-v','error',*ins,'-filter_complex',';'.join(fc),'-map',f'[{prev}]','-c:v','libx264','-pix_fmt','yuv420p','-preset','superfast','-crf','19','-threads','0',out])
B=[];step=12
for i in range(0,len(segs),step):
    part=segs[i:i+step]
    if i>0: part=[B[-1][1]]+part if False else part
    o=f'seg/b{i//step}.mp4'
    if os.path.exists(o): B.append((i,o)); continue
    tmp=o.replace('.mp4','.tmp.mp4'); chain(part,tmp) if len(part)>1 else run(['cp',part[0],tmp]); os.rename(tmp,o); B.append((i,o))
if not os.path.exists('video.ok'):
    with open('seg/list.txt','w') as L:
        for j,(_,o) in enumerate(B):
            L.write(f"file '{os.path.basename(o)}'\n")
            if j<len(B)-1: L.write(f"outpoint {dur(o)-XF:.3f}\n")
    run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i','seg/list.txt','-c','copy','video.mp4']); open('video.ok','w').close()
print('video ok',flush=True)
# ---- audio: voice + music bed + sfx (whoosh at cuts of new segments, hit at stats)
cuts=[];t=0
for s in shots:
    if s['ov']: cuts.append((t+0.25,'whoosh' if s['ov'][0]=='ch' else 'hit'))
    if s.get('sub'): cuts.append((t+0.3+2.0,'pop'))
    t+=s['d']
V=dur('video.mp4')
run(['ffmpeg','-y','-v','error','-f','lavfi','-i',f"sine=f=55:d={V}",'-f','lavfi','-i',f"sine=f=82.4:d={V}",'-f','lavfi','-i',f"anoisesrc=d={V}:c=brown:a=0.3",
 '-filter_complex',"[0]volume=0.5[a];[1]volume=0.35[b];[2]lowpass=f=400,volume=0.6[c];[a][b][c]amix=3,tremolo=f=0.15:d=0.5,afade=in:d=2,afade=out:st=%f:d=3,volume=0.35"%(V-3),'-ar','48000','music.wav'])
ins=['-i',VOICE,'-i','music.wav'];fl=[]
for i,(tt,n) in enumerate(cuts):
    ins+=['-i',SFX+n+'.wav']; fl.append(f'[{i+2}]adelay={int(tt*1000)}|{int(tt*1000)},volume=0.45[s{i}]')
mix='[0]aresample=48000,apad[vo];[1]volume=0.5[mu];'+';'.join(fl)+(';' if fl else '')+'[vo][mu]'+''.join(f'[s{i}]' for i in range(len(cuts)))+f'amix={2+len(cuts)}:normalize=0,loudnorm=I=-14:TP=-1.5[a]'
run(['ffmpeg','-y','-v','error',*ins,'-filter_complex',mix,'-map','[a]','-t',f'{V:.2f}','-ar','48000','mix.wav'])
run(['ffmpeg','-y','-v','error','-i','video.mp4','-i','mix.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','Fish-Desert-FINAL.mp4'])
print('DONE',dur('Fish-Desert-FINAL.mp4'))

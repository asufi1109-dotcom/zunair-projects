import json,re,os,subprocess,difflib,sys
from PIL import Image,ImageDraw,ImageFont
from concurrent.futures import ThreadPoolExecutor
R='/workspace/projects/ef183650-e56e-4a03-b707-47a1dd883163/studio'
NAST=R+'/fonts/NastaliqVar.ttf'; NASK=R+'/fonts/NaskhVar.ttf'
P=json.load(open('plan.json')); sents=P['sents']; plan={x['i']:x for x in P['plan']}
chunks=json.load(open('chunks.json'))
norm=lambda w:re.sub(r'[^\w]','',w).replace('ي','ی').replace('ك','ک').replace('ۃ','ہ').replace('ھ','ہ')
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
GAP=0.3
# voice concat
offs=[];t=0
lst=open('vo_list.txt','w')
subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-t',str(GAP),'-i','anullsrc=r=48000:cl=mono','gap.wav'])
for i in range(len(chunks)):
    offs.append(t); d=dur(f'vo/{i:02d}.wav'); t+=d+GAP
    lst.write(f"file 'vo/{i:02d}.wav'\nfile 'gap.wav'\n")
lst.close(); TOTAL=t
if not os.path.exists('voice.wav'): subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','vo_list.txt','-af','loudnorm=I=-16:TP=-1.5','-ar','48000','voice.wav'])
# sentence -> chunk mapping (sentences in order, chunks are concatenated paragraphs)
starts=[]; si=0
for ci,ch in enumerate(chunks):
    A=json.load(open(f'asr/{ci:02d}.json')); W=[(w[1],w[0]) for s in A['segs'] for w in s['w']]
    cw=ch.split(); sm=difflib.SequenceMatcher(None,[norm(x) for x in cw],[norm(x[1]) for x in W],autojunk=False)
    mp={}
    for b in sm.get_matching_blocks():
        for k in range(b.size): mp[b.a+k]=b.b+k
    def wt(i):
        if i in mp: return W[mp[i]][0]
        lo=max([k for k in mp if k<i],default=None); hi=min([k for k in mp if k>i],default=None)
        tl=W[mp[lo]][0] if lo is not None else 0; th=W[mp[hi]][0] if hi is not None else A['dur']
        il=lo if lo is not None else 0; ih=hi if hi is not None else len(cw)
        return tl+(th-tl)*(i-il)/max(1,ih-il)
    pos=0
    while si<len(sents):
        sw=sents[si].split()
        if pos+len(sw)>len(cw)+0: break
        starts.append(offs[ci]+(0 if pos==0 else max(0,wt(pos)-0.12))); pos+=len(sw); si+=1
        if pos>=len(cw): break
assert len(starts)==len(sents),(len(starts),len(sents))
times=starts+[TOTAL]
times[0]=0
json.dump(times,open('times.json','w'))
print('total',TOTAL,'shots',len(sents))
# overlays
def ur_text(d,xy,s,font,fill,anchor='ra',stroke=0):
    d.text(xy,s,font=font,fill=fill,anchor=anchor,direction='rtl',language='ur',stroke_width=stroke,stroke_fill=(0,0,0,200))
os.makedirs('ov',exist_ok=True); os.makedirs('seg',exist_ok=True)
def chapter_png(i,num,title):
    im=Image.new('RGBA',(1920,1080),(0,0,0,150)); d=ImageDraw.Draw(im)
    ur_text(d,(1780,330),num,ImageFont.truetype(NAST,64),(245,197,66,255))
    d.rectangle([1780-420,470,1780,478],fill=(245,197,66,255))
    f=ImageFont.truetype(NAST,96)
    ur_text(d,(1780,520),title,f,(255,255,255,255),stroke=2)
    p=f'ov/{i:03d}.png'; im.save(p); return p
def stat_png(i,n,l):
    im=Image.new('RGBA',(1920,1080),(0,0,0,0)); d=ImageDraw.Draw(im)
    fN=ImageFont.truetype(NASK,120); fL=ImageFont.truetype(NAST,54)
    d.rectangle([1100,700,1920,1010],fill=(8,20,30,175)); d.rectangle([1905,700,1920,1010],fill=(245,197,66,255))
    d.text((1860,720),n,font=fN,fill=(245,197,66,255),anchor='ra',stroke_width=3,stroke_fill=(0,0,0,255))
    ur_text(d,(1860,880),l,fL,(255,255,255,255),stroke=2)
    p=f'ov/{i:03d}.png'; im.save(p); return p
BAB={'ایک':'باب 1','دو':'باب 2','تین':'باب 3','چار':'باب 4','پانچ':'باب 5','چھ':'باب 6','سات':'باب 7','آٹھ':'باب 8','نو':'باب 9','دس':'باب 10'}
jobs=[]
for i,s in enumerate(sents):
    ov=None; sub='سبسکرائب' in s
    m=re.match(r'باب (\S+)۔\s*$',s); mp=re.match(r'باب (\S+)۔\s*$',sents[i-1]) if i else None
    if m and m.group(1) in BAB: ov=('ch',chapter_png(i,BAB[m.group(1)],sents[i+1].rstrip('۔؟ ')))
    elif mp and mp.group(1) in BAB: ov=('ch2',chapter_png(i,BAB[mp.group(1)],s.rstrip('۔؟ ')))
    elif plan.get(i,{}).get('stat') and isinstance(plan[i]['stat'],dict) and plan[i]['stat'].get('n'):
        ov=('st',stat_png(i,str(plan[i]['stat']['n']),plan[i]['stat'].get('l','')))
    jobs.append((i,times[i],times[i+1],ov,sub))
ENC=['-c:v','libx264','-preset','superfast','-profile:v','high','-pix_fmt','yuv420p','-b:v','6500k','-maxrate','8000k','-bufsize','12000k','-r','30','-an']
def render(j):
    i,a,b,ov,sub=j; D=b-a; out=f'seg/{i:03d}.mp4'
    if os.path.exists(out+'.ok'): return
    clip=f'clips/{i:03d}.mp4'
    if not (os.path.exists(clip) and os.path.getsize(clip)>100000):
        k=i-1
        while not (os.path.exists(f'clips/{k:03d}.mp4') and os.path.getsize(f'clips/{k:03d}.mp4')>100000): k-=1
        clip=f'clips/{k:03d}.mp4'
    cd=dur(clip) or 5; sp=min(1.6,max(1.0,D/cd)) # slow down if short
    dirn=1 if i%2 else -1
    z=f"scale=2016:1134:force_original_aspect_ratio=increase,crop=2016:1134,setpts={sp}*PTS,fps=30,crop=1920:1080:x='48+{dirn}*48*t/{D:.3f}':y='27',eq=saturation=1.08:contrast=1.04"
    inp=['-stream_loop','-1','-i',clip]; fc=f"[0:v]{z},trim=0:{D:.3f},setpts=PTS-STARTPTS,fade=in:st=0:d=0.25,fade=out:st={max(0,D-0.25):.3f}:d=0.25[v0]"
    last='v0'; n=1
    if ov:
        inp+=['-loop','1','-t',f'{D:.3f}','-i',ov[1]]
        fd="" if ov[0]=="ch2" else ",fade=in:st=0.05:d=0.3:alpha=1"
        fc+=f";[{n}:v]format=rgba{fd}[o];[{last}][o]overlay=0:0[v{n}]"; last=f'v{n}'; n+=1
    if sub:
        inp+=['-i',R+'/overlays/subscribe.mov']
        st=max(0,D-4.2)
        fc+=f";[{n}:v]setpts=PTS+{st:.3f}/TB[s];[{last}][s]overlay=0:0:eof_action=pass[v{n}]"; last=f'v{n}'; n+=1
    r=subprocess.run(['ffmpeg','-v','error','-y',*inp,'-filter_complex',fc,'-map',f'[{last}]','-t',f'{D:.3f}',*ENC,out+'.tmp.mp4'],capture_output=True,text=True)
    if r.returncode: print('ERR',i,r.stderr[-300:],flush=True); return
    os.rename(out+'.tmp.mp4',out); open(out+'.ok','w').close()
with ThreadPoolExecutor(int(sys.argv[1]) if len(sys.argv)>1 else 6) as ex: list(ex.map(render,jobs))
print('rendered',sum(os.path.exists(f'seg/{i:03d}.mp4.ok') for i in range(len(sents))),'/',len(sents))

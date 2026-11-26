import json,re,subprocess,sys,os,glob,random
from PIL import Image,ImageDraw,ImageFont,ImageFilter
FONT='/workspace/projects/530c90f0-894a-4461-94a7-0200d21d08a7/work/export/data/workspace/work/production/fonts/NotoNastaliqUrdu.ttf'
LAT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
exec(open('picks.py').read())
random.seed(7)
def run(c): subprocess.run(c,check=True)
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
GAP=0.35; SHOT=2.3; XF=0.3
TITLES={'01':'پلاسٹک کی کرسی','02':'جہاز کی کھڑکی','03':'جوتوں کا اضافی سوراخ','04':'پین کا ڈھکن','05':'فرائی پین کا ہینڈل','06':'نوٹ بک کا مارجن','07':'تالے کا سوراخ','08':'شرٹ کے بٹن','09':'ارتھ پن','10':'کپڑے کا ٹکڑا','11':'نیل کٹر','12':'F اور J کی لائن','13':'سم کا کٹا کونا','14':'شرٹ کا لوپ'}
BGS=['blobs','stripes','halftone','grid','squares','dots']
TRANS=['slideleft','circleopen','slideup','zoomin','wiperight','smoothleft','radial','slidedown','circlecrop','smoothup']
SECS=sorted(os.path.basename(f)[:2] for f in glob.glob('tts/*.wav'))
os.makedirs('seg3',exist_ok=True); os.makedirs('ov3',exist_ok=True)
def clips_for(s):
    px=[f'{s}.{i}' for i in PX[s] if os.path.exists(f'clips/{s}.{i}.mp4')]
    og=sorted(os.path.basename(f)[:-4] for f in glob.glob(f'clips/{s}.o*.mp4'))
    out=[];i=j=0
    # pexels first, then alternate so originals sit mid-section
    while i<len(px) or j<len(og):
        if i<len(px): out.append(px[i]); i+=1
        if j<len(og) and len(out)>=2: out.append(og[j]); j+=1
    return out
INTRO_BEATS=[(0.17,['00.1','00.12']),(0.12,['01.o3','01.23']),(0.14,['04.o1','04.0']),(0.15,['09.o1','09.0']),(0.12,['11.o2','11.7']),(0.07,['00.3']),(0.23,['00.17','01.o0','12.o1'])]
def badge(s):
    im=Image.new('RGBA',(1920,1080),(0,0,0,0)); d=ImageDraw.Draw(im)
    n=str(int(s)); t=TITLES[s]
    fu=ImageFont.truetype(FONT,64); fl=ImageFont.truetype(LAT,120)
    # number circle top-right
    cx,cy,r=1700,190,120
    sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).ellipse((cx-r+8,cy-r+12,cx+r+8,cy+r+12),fill=(0,0,0,140)); sh=sh.filter(ImageFilter.GaussianBlur(10))
    im=Image.alpha_composite(im,sh); d=ImageDraw.Draw(im)
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(255,214,10),outline='white',width=10)
    d.text((cx,cy+4),n,font=fl,fill=(25,25,40),anchor='mm')
    # title pill bottom
    bb=d.textbbox((0,0),t,font=fu,anchor='lt'); w=bb[2]-bb[0]+90
    x0=(1920-w)//2; y0=890
    d.rounded_rectangle((x0,y0,x0+w,y0+120),radius=60,fill=(255,255,255),outline=(255,214,10),width=8)
    d.text((960,y0+58),t,font=fu,fill=(20,20,35),anchor='mm')
    return im
def shots_for(s,D):
    n=max(2,round(D/SHOT)); L=D/n
    if s=='00':
        out=[];t=0
        for w,cl in INTRO_BEATS:
            bd=w*D; k=max(1,round(bd/SHOT))
            for q in range(k): out.append(dict(clip=cl[q%len(cl)],d=bd/k))
        return out
    cl=clips_for(s)
    return [dict(clip=cl[k%len(cl)],d=L) for k in range(n)]
def render_shot(path,s,k,sh,bg,style):
    if os.path.exists(path+'.ok'): return
    D=sh['d']+XF; src=f'clips/{sh["clip"]}.mp4'; cd=dur(src)
    sp=min(1.0,cd/D)
    pre=(f"setpts={1/sp:.4f}*PTS," if sp<1 else '')
    ins=['-i',src]
    if style=='inset':
        ang=random.choice([-0.035,0.03,-0.02,0.025])
        ins+=['-stream_loop','-1','-ss',f'{random.uniform(0,3.5):.2f}','-i',f'bg/{bg}.mp4']
        fc=(f"[0:v]{pre}scale=1440:810,pad=1464:834:12:12:white,format=rgba,rotate={ang}:c=none:ow=rotw({ang}):oh=roth({ang}),"
            f"scale=w='iw*(0.86+0.14*min(t/0.28\\,1))':h=-1:eval=frame[fg];"
            f"[1:v]fps=30,format=yuv420p[b];[b][fg]overlay=x='(W-w)/2':y='(H-h)/2-10':shortest=0:eof_action=pass[v0]")
    else:
        fc=f"[0:v]{pre}scale=2016:1134,crop=1920:1080:x='96*t/{D:.2f}':y='54*t/{D:.2f}',fps=30[v0]"
    last='v0'
    if sh.get('badge'):
        p=f'ov3/{s}.png'; badge(s).save(p)
        ins+=['-loop','1','-t',f'{D:.2f}','-i',p]; bi=len([x for x in ins if x=='-i'])-1
        fc+=f";[{bi}:v]format=rgba,fade=in:st=0.05:d=0.25:alpha=1[bd];[{last}][bd]overlay=x='-200+200*min(t/0.3\\,1)':y=0[v1]"; last='v1'
    fc+=f";[{last}]trim=0:{D:.3f},setpts=PTS-STARTPTS,eq=saturation=1.1:contrast=1.04,format=yuv420p[out]"
    run(['ffmpeg','-y','-v','error',*ins,'-filter_complex',fc,'-map','[out]','-t',f'{D:.3f}','-r','30','-an','-c:v','libx264','-preset','ultrafast','-crf','19','-threads','2',path])
    open(path+'.ok','w').close()
def section(s,si):
    out=f'seg3/S{s}.mp4'
    if os.path.exists(out): return out
    V=dur(f'tts/{s}.wav')+GAP
    shots=shots_for(s,V)
    if s not in ('00','15'): shots[0]['badge']=True
    bg=BGS[si%len(BGS)]; files=[]
    for k,sh in enumerate(shots):
        style='full' if k%3==1 else 'inset'
        if s=='00': style='full' if k%2==0 else 'inset'
        p=f'seg3/{s}_{k:02d}.mp4'; render_shot(p,s,k,sh,bg,style); files.append(p)
    # xfade chain with rotating transitions; last shot extended by XF so total = V
    ins=[];fc=[];off=0;prev='0:v'
    for f in files: ins+=['-i',f]
    for i in range(1,len(files)):
        off+=shots[i-1]['d']+(XF if i==1 else 0)-XF if False else 0
    off=0
    for i in range(1,len(files)):
        off+=shots[i-1]['d']; t=TRANS[(si*3+i)%len(TRANS)]
        fc.append(f'[{prev}][{i}:v]xfade=transition={t}:duration={XF}:offset={off-XF/2:.3f}[x{i}]'); prev=f'x{i}'
    tmp=out+'.tmp.mp4'
    if fc: run(['ffmpeg','-y','-v','error',*ins,'-filter_complex',';'.join(fc)+f';[{prev}]trim=0:{V:.3f},setpts=PTS-STARTPTS[o]','-map','[o]','-c:v','libx264','-preset','superfast','-crf','19','-pix_fmt','yuv420p','-r','30','-threads','2',tmp])
    else: run(['ffmpeg','-y','-v','error','-i',files[0],'-t',f'{V:.3f}','-c:v','libx264','-preset','superfast','-crf','19',tmp])
    os.rename(tmp,out)
    json.dump([dict(clip=x['clip'],d=x['d']) for x in shots],open(f'seg3/S{s}.json','w'))
    return out
only=sys.argv[1:]
for si,s in enumerate(SECS):
    if only and s not in only: continue
    section(s,si); print('sec',s,dur(f'seg3/S{s}.mp4'),flush=True)

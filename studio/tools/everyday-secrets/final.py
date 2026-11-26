import json,subprocess,os,glob
SFX='/workspace/projects/530c90f0-894a-4461-94a7-0200d21d08a7/work/murghi/sfx/'
GAP=0.35
def run(c): subprocess.run(c,check=True)
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
S=sorted(os.path.basename(f)[:2] for f in glob.glob('tts/*.wav'))
# check sync
for s in S:
    a=dur(f'tts/{s}.wav')+GAP; v=dur(f'seg3/S{s}.mp4')
    assert abs(a-v)<0.12,(s,a,v)
# voice track
with open('vlist.txt','w') as L:
    for s in S:
        run(['ffmpeg','-v','error','-y','-i',f'tts/{s}.wav','-af',f'aresample=48000,apad=pad_dur={GAP}','-ac','1',f'/tmp/v{s}.wav']); L.write(f"file '/tmp/v{s}.wav'\n")
run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','vlist.txt','-c','pcm_s16le','voice.wav'])
with open('slist.txt','w') as L:
    for s in S: L.write(f"file 'seg3/S{s}.mp4'\n")
run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','slist.txt','-c','copy','video.mp4'])
V=dur('video.mp4')
if not os.path.exists('music.wav') or dur('music.wav')<V: run(['python3','music.py',str(V+2)])
# sfx events
ev=[];t=0
for i,s in enumerate(S):
    sh=json.load(open(f'seg3/S{s}.json')); tt=t
    if s not in ('00','15'): ev.append((t+0.08,'pop',0.55)); ev.append((t+0.02,'whoosh',0.35))
    for k,x in enumerate(sh[:-1]):
        tt+=x['d']; ev.append((tt-0.15,'whoosh' if k%2==0 else 'tick',0.18 if k%2==0 else 0.22))
    t+=dur(f'seg3/S{s}.mp4')
ev.append((0.05,'boom',0.35))
ins=['-i','voice.wav','-i','music.wav'];fl=[]
for i,(tt,n,vol) in enumerate(ev):
    ins+=['-i',SFX+n+'.wav']; ms=int(max(0,tt)*1000); fl.append(f'[{i+2}]aresample=48000,adelay={ms}|{ms},volume={vol}[s{i}]')
mix=('[0]aresample=48000,asplit[vo][sc];[1]aresample=48000,volume=0.22[mu0];[mu0][sc]sidechaincompress=threshold=0.04:ratio=6:attack=20:release=350[mu];'
     +';'.join(fl)+';[vo][mu]'+''.join(f'[s{i}]' for i in range(len(ev)))+f'amix={2+len(ev)}:normalize=0:dropout_transition=0,loudnorm=I=-14:TP=-1.5,aresample=48000[a]')
open('/tmp/mix.txt','w').write(mix)
run(['ffmpeg','-y','-v','error',*ins,'-filter_complex_script','/tmp/mix.txt','-map','[a]','-t',f'{V:.2f}','-ar','48000','mix.wav'])
run(['ffmpeg','-y','-v','error','-i','video.mp4','-i','mix.wav','-map','0:v','-map','1:a','-c:v','libx264','-preset','superfast','-b:v','7M','-maxrate','9M','-bufsize','14M','-pix_fmt','yuv420p','-profile:v','high','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','Everyday-Secrets-FINAL.mp4'])
print('DONE',dur('Everyday-Secrets-FINAL.mp4'))

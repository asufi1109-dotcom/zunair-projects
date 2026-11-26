import json,subprocess,numpy as np,re,difflib,glob,os
from faster_whisper import WhisperModel
norm=lambda w:re.sub(r'[^\w]','',w).replace('ي','ی').replace('ك','ک').replace('ۃ','ہ').replace('ھ','ہ')
m=WhisperModel('base',compute_type='int8',cpu_threads=2)
C=json.load(open('script_chapters.json'))
for p in range(0,len(C),2):
    f=f'ttsp/p{p//2+1:02d}.wav'; pair=C[p:p+2]
    if len(pair)==1:
        subprocess.run(['cp',f,f"tts/{pair[0]['id']}.wav"]); continue
    pcm=subprocess.run(['ffmpeg','-v','error','-i',f,'-f','s16le','-ac','1','-ar','16000','-'],capture_output=True).stdout
    a=np.frombuffer(pcm,np.int16).astype(np.float32)/32768
    segs,_=m.transcribe(a,language='ur',word_timestamps=True)
    W=[[w.word.strip(),w.start,w.end] for s in segs for w in s.words]
    w1=pair[0]['text'].split(); w2=pair[1]['text'].split(); cw=w1+w2
    sm=difflib.SequenceMatcher(None,[norm(x) for x in cw],[norm(w[0]) for w in W],autojunk=False); mp={}
    for b in sm.get_matching_blocks():
        for k in range(b.size): mp[b.a+k]=b.b+k
    # estimate boundary: matched words near len(w1)
    after=[k for k in mp if k>=len(w1)][:1]; before=[k for k in mp if k<len(w1)][-1:]
    t_lo=W[mp[before[0]]][2] if before else 0; t_hi=W[mp[after[0]]][1] if after else len(a)/16000
    if t_hi-t_lo>6: t_lo=t_hi-6
    # quietest 100ms window between
    fr=int(0.05*16000); i0=int(t_lo*16000); i1=int(t_hi*16000)
    E=[np.sqrt(np.mean(a[i:i+fr*2]**2)) for i in range(i0,max(i0+1,i1-fr*2),fr)]
    cut=(i0+int(np.argmin(E))*fr+fr)/16000
    sr=48000
    subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-t',f'{cut:.3f}',f"tts/{pair[0]['id']}.wav"])
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{cut:.3f}','-i',f,f"tts/{pair[1]['id']}.wav"])
    print(f,'cut',round(cut,2),round(t_lo,2),round(t_hi,2),flush=True)

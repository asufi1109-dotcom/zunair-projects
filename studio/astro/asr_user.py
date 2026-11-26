# ASR full user WAV -> split into chapters tts/cNN.wav + asr/cNN.json
import json,re,subprocess,difflib,os,numpy as np
from faster_whisper import WhisperModel
W_IN='/workspace/projects/ef183650-e56e-4a03-b707-47a1dd883163/files/uploads/Generated Audio November 24, 2026 - 11_10PM-0d74ab4344c1.wav'
C=json.load(open('script_chapters.json'))
pcm=subprocess.run(['ffmpeg','-v','error','-i',W_IN,'-f','s16le','-ac','1','-ar','16000','-'],capture_output=True).stdout
a=np.frombuffer(pcm,np.int16).astype(np.float32)/32768
if not os.path.exists('asr_user_full.json'):
    m=WhisperModel('base',compute_type='int8',cpu_threads=2)
    segs,_=m.transcribe(a,language='ur',word_timestamps=True,initial_prompt=C[0]['text'][:200])
    W=[[w.word.strip(),round(w.start,2),round(w.end,2)] for s in segs for w in s.words]
    json.dump(W,open('asr_user_full.json','w'),ensure_ascii=False)
W=json.load(open('asr_user_full.json')); print('words',len(W),flush=True)
norm=lambda w:re.sub(r'[^\w]','',w).replace('ي','ی').replace('ك','ک').replace('ۃ','ہ').replace('ھ','ہ')
cw=[];cst=[]
for c in C: cst.append(len(cw)); cw+=c['text'].split()
sm=difflib.SequenceMatcher(None,[norm(x) for x in cw],[norm(w[0]) for w in W],autojunk=False); mp={}
for b in sm.get_matching_blocks():
    for k in range(b.size): mp[b.a+k]=b.b+k
starts=[0.0]
for ci in range(1,len(C)):
    i=cst[ci]
    while i not in mp: i+=1
    j=mp[i]-(i-cst[ci]); j=max(0,j)
    t=W[j][1]
    # snap to silence midpoint between previous word end and this start
    prev=W[j-1][2] if j>0 else t
    starts.append(round((prev+t)/2,2))
dur=len(a)/16000; starts.append(dur)
os.makedirs('tts_user',exist_ok=True); os.makedirs('asr',exist_ok=True)
for ci,c in enumerate(C):
    s,e=starts[ci],starts[ci+1]
    subprocess.run(['ffmpeg','-v','error','-y','-i',W_IN,'-ss',f'{s:.3f}','-to',f'{e:.3f}','-ar','24000','-ac','1',f"tts_user/{c['id']}.wav"],check=True)
    ww=[[x[0],round(x[1]-s,2),round(x[2]-s,2)] for x in W if s<=x[1]<e]
    json.dump({'dur':round(e-s,2),'words':ww},open(f"asr/{c['id']}.json",'w'),ensure_ascii=False)
    print(c['id'],round(s,1),round(e-s,1),len(ww),flush=True)

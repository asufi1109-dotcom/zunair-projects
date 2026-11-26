import json, os, subprocess, numpy as np
from faster_whisper import WhisperModel
V='raw_voice.wav'; CH=120
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',V,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout,np.int16).astype(np.float32)/32768
m=WhisperModel('base',device='cpu',compute_type='int8',cpu_threads=2)
os.makedirs('asr_parts',exist_ok=True)
n=int(np.ceil(len(a)/16000/CH))
for i in range(n):
    p=f'asr_parts/{i:02d}.json'
    if os.path.exists(p): continue
    off=i*CH; seg=a[off*16000:(off+CH)*16000]
    segs,_=m.transcribe(seg,language='ur',word_timestamps=True,beam_size=1,vad_filter=False)
    W=[(w.start+off,w.end+off,w.word) for s in segs for w in s.words]
    json.dump(W,open(p,'w'),ensure_ascii=False); print('chunk',i,len(W),flush=True)
W=[]
for i in range(n): W+=json.load(open(f'asr_parts/{i:02d}.json'))
json.dump(W,open('asr.json','w'),ensure_ascii=False); print('done',len(W))

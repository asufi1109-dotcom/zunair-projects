import json,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel('small',compute_type='int8',cpu_threads=2)
pcm=subprocess.run(['ffmpeg','-v','error','-i','vo.wav','-f','s16le','-ac','1','-ar','16000','-'],capture_output=True).stdout
a=np.frombuffer(pcm,np.int16).astype(np.float32)/32768
segs,_=m.transcribe(a,language='ur',word_timestamps=True,initial_prompt=open('script_sample.txt').read()[:400])
W=[[w.word.strip(),round(w.start,2),round(w.end,2)] for s in segs for w in s.words]
json.dump(W,open('words.json','w'),ensure_ascii=False)
print(len(W)); print(' '.join(f'{w[0]}@{w[1]}' for w in W))

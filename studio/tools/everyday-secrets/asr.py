import json,subprocess,numpy as np
from faster_whisper import WhisperModel
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','orig.mp3','-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout,np.int16).astype(np.float32)/32768
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4)
segs,info=m.transcribe(a,language='ur',word_timestamps=True,beam_size=1)
S=[]
for s in segs: S.append(dict(s=s.start,e=s.end,t=s.text,w=[(w.start,w.end,w.word) for w in s.words])); print(round(s.start,1),s.text,flush=True)
json.dump(S,open('asr.json','w'),ensure_ascii=False)

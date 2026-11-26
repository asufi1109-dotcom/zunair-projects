import json,subprocess,numpy as np,sys,os
from faster_whisper import WhisperModel
m=WhisperModel('base',compute_type='int8',cpu_threads=2)
C={c['id']:c for c in json.load(open('script_chapters.json'))}
for cid in sys.argv[1].split(','):
    if os.path.exists(f'asr/{cid}.json'): continue
    while not os.path.exists(f'tts/{cid}.wav'): import time; time.sleep(5)
    pcm=subprocess.run(['ffmpeg','-v','error','-i',f'tts/{cid}.wav','-f','s16le','-ac','1','-ar','16000','-'],capture_output=True).stdout
    a=np.frombuffer(pcm,np.int16).astype(np.float32)/32768
    segs,_=m.transcribe(a,language='ur',word_timestamps=True,initial_prompt=C[cid]['text'][:200])
    W=[[w.word.strip(),round(w.start,2),round(w.end,2)] for s in segs for w in s.words]
    json.dump({'dur':round(len(a)/16000,2),'words':W},open(f'asr/{cid}.json','w'),ensure_ascii=False)
    print(cid,len(W),round(len(a)/16000,1),flush=True)

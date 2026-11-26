import json,subprocess,numpy as np,os,sys
from faster_whisper import WhisperModel
from concurrent.futures import ProcessPoolExecutor
def work(i):
    m=WhisperModel('base',compute_type='int8',cpu_threads=2)
    src=f'tts/{i:02d}.wav'; dst=f'vo/{i:02d}.wav'
    subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-af','atempo=0.9','-ar','48000','-ac','1',dst])
    pcm=subprocess.run(['ffmpeg','-v','error','-i',dst,'-f','s16le','-ac','1','-ar','16000','-'],capture_output=True).stdout
    a=np.frombuffer(pcm,np.int16).astype(np.float32)/32768
    segs,_=m.transcribe(a,language='ur',word_timestamps=True)
    segs=list(segs)
    json.dump({'dur':len(a)/16000,'segs':[{'s':s.start,'e':s.end,'t':s.text,'w':[[w.word,w.start,w.end] for w in s.words]} for s in segs]},open(f'asr/{i:02d}.json','w'),ensure_ascii=False)
    return i,len(a)/16000,(segs[0].text[:80] if segs else '')
os.makedirs('vo',exist_ok=True);os.makedirs('asr',exist_ok=True)
with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv)>1 else 4) as ex:
    for r in ex.map(work,[int(x) for x in sys.argv[2].split(",")] if len(sys.argv)>2 else range(13)): print(*r,flush=True)

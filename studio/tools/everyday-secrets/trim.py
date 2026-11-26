import sys,subprocess,numpy as np,shutil,os
from faster_whisper import WhisperModel
m=WhisperModel('base',device='cpu',compute_type='int8',cpu_threads=2)
os.makedirs('tts_raw',exist_ok=True)
for t in sys.argv[1:]:
    f=f'tts/{t}.wav'; shutil.copy(f,f'tts_raw/{t}.wav')
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-t','40','-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout,np.int16).astype(np.float32)/32768
    segs,_=m.transcribe(a,beam_size=1,language='en',word_timestamps=True)
    end=None
    for s in segs:
        for w in s.words:
            if 'them' in w.word.lower(): end=w.end
        if end: break
    print(t,end,flush=True)
    if end:
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(end+0.15),'-i',f'tts_raw/{t}.wav',f])

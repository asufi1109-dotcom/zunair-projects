import sys,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel('base',device='cpu',compute_type='int8',cpu_threads=2)
for f in sys.argv[1:]:
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout,np.int16).astype(np.float32)/32768
    segs,_=m.transcribe(a,beam_size=1)
    print('==',f); [print(round(s.start,1),s.text,flush=True) for s in segs]

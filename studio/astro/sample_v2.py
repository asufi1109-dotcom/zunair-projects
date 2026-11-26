import sys,os,subprocess
src=open('build.py').read().replace("if __name__ == '__main__':","if False:")
exec(src)
os.makedirs('ov',exist_ok=True); os.makedirs('seg',exist_ok=True); os.makedirs('final',exist_ok=True)
LIM=float(sys.argv[1])
need=sorted({s[2:] for i,v in S.items() if times[i]<LIM for s in v if s.startswith('q:')})
Q=dict(fetch(q) for q in need)
J=[j for j in jobs(Q) if j['a']<LIM]; T=J[-1]['b']; print(len(J),T,flush=True)
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(2) as ex: list(ex.map(render,J))
open('/tmp/sl.txt','w').write(''.join(f"file '{A}/seg/{j['id']}.mp4'\n" for j in J))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','/tmp/sl.txt','-c','copy','/tmp/s2v.mp4'],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-t',str(GAP),'-i','anullsrc=r=24000:cl=mono','/tmp/gap.wav'])
open('/tmp/vl.txt','w').write(''.join(f"file '{A}/tts/{c['id']}.wav'\nfile '/tmp/gap.wav'\n" for c in C[:3]))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','/tmp/vl.txt','-t',f'{T:.3f}','-af','loudnorm=I=-15:TP=-1.5','-ar','48000','-ac','2','/tmp/s2a.wav'],check=True)
ch=[off[c['id']] for c in C[1:] if off[c['id']]<T]
inp=['-i','/tmp/s2v.mp4','-i','/tmp/s2a.wav']; sx=[]
for k,t in enumerate(ch):
    inp+=['-i',R+'/sfx/whoosh.wav']; ms=int(max(0,t-0.2)*1000); sx.append(f'[{2+k}:a]adelay={ms}|{ms},volume=0.5[x{k}]')
fc=(';'.join(sx)+';' if sx else '')+'[1:a]'+''.join(f'[x{k}]' for k in range(len(ch)))+f'amix=inputs={1+len(ch)}:normalize=0:duration=first,alimiter=limit=0.95[a]'
subprocess.run(['ffmpeg','-v','error','-y',*inp,'-filter_complex',fc,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart','-t',f'{T:.3f}','/tmp/Astro-Style-Sample-2.mp4'],check=True)
print('done',T)

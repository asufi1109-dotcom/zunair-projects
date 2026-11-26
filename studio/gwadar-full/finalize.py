import json,subprocess,os
times=json.load(open('times.json')); n=len(times)-1
open('seg_list.txt','w').write(''.join(f"file 'seg/{i:03d}.mp4'\n" for i in range(n)))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','seg_list.txt','-c','copy','/tmp/vnm.mp4'],check=True)
P=json.load(open('plan.json'));import re
ch=[times[i] for i,s in enumerate(P['sents']) if re.match(r'باب \S+۔',s)]
T=times[-1]
inp=['-i','/tmp/vnm.mp4','-i','voice.wav']
fc=""
sx=[]
for k,t in enumerate(ch):
    inp+=['-i','../sfx/whoosh.wav']; sx.append(f"[{2+k}:a]adelay={int(max(0,t-0.2)*1000)}|{int(max(0,t-0.2)*1000)},volume=0.5[x{k}]")
fc+=';'.join(sx)+(';' if sx else '')
fc+="[1:a]aformat=channel_layouts=stereo[v];[v]"+''.join(f'[x{k}]' for k in range(len(ch)))+f"amix=inputs={1+len(ch)}:normalize=0:duration=first,alimiter=limit=0.95[a]"
subprocess.run(['ffmpeg','-v','error','-y',*inp,'-filter_complex',fc,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-t',f'{T:.3f}','/tmp/Gwadar-Final.mp4'],check=True)
print('done',T)

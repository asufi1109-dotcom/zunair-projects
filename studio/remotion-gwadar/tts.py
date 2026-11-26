import json,base64,re,sys,os,subprocess,time
from gem import gen
MODEL=os.environ.get('M','gemini-3.8-flash-tts'); VOICE=os.environ.get('V','Leda')
STYLE=("Read this Urdu narration as a deep, calm, authoritative male documentary narrator, like a National Geographic voice-over. Measured pace, clear diction, slight dramatic pause before key numbers and names. Read exactly this text and nothing else:\n\n")
secs=re.split(r'^\[(.+?)\]\s*$',open('script.txt').read(),flags=re.M)[1:]
secs=list(zip(secs[0::2],secs[1::2]))
os.makedirs('tts',exist_ok=True)
only=sys.argv[1:]
for i,(name,txt) in enumerate(secs):
    tag=f'{i:02d}'
    if only and tag not in only: continue
    out=f'tts/{tag}.wav'
    if os.path.exists(out): continue
    for k in range(8):
        try:
            d=gen(MODEL,[{"text":STYLE+txt.strip()}],{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":VOICE}}}},timeout=300)
            idd=d['candidates'][0]['content']['parts'][0]['inlineData']; pcm=base64.b64decode(idd['data']); mt=idd['mimeType']; break
        except Exception as e:
            print('err',tag,e,flush=True); time.sleep(45)
    else: sys.exit(1)
    fmt=[] if 'wav' in mt else ['-f','s16le','-ar','24000','-ac','1']
    subprocess.run(['ffmpeg','-v','error','-y',*fmt,'-i','-',out],input=pcm)
    print(tag,name,len(pcm)/48000,flush=True)

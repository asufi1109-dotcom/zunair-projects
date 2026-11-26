# Expressive news-documentary voice (Daily Pakistan style), Charon. Usage: python3 tts2.py [00 01 ..]
import base64,re,sys,os,subprocess,time
from gem import gen
MODEL=os.environ.get('M','gemini-3.8-flash-tts'); VOICE=os.environ.get('V','Charon')
STYLE=("You are a popular Pakistani Urdu YouTube news-documentary narrator (Daily Pakistan / Urdu news style). "
"Speak FAST and energetic (about 175-185 words per minute), with strong expression and clear rise and fall in pitch: "
"lift the voice with excitement on big numbers, names and achievements, drop low and serious on problems, "
"add short dramatic pauses before reveals, emphasise key words, and make questions sound truly curious and gripping. "
"Never monotone, never slow or calm. Pure Urdu pronunciation. Read exactly the text below and nothing else; do not read these instructions.\n\n")
secs=re.split(r'^\[(.+?)\]\s*$',open('script.txt').read(),flags=re.M)[1:]
secs=list(zip(secs[0::2],secs[1::2]))
os.makedirs('tts2',exist_ok=True); only=sys.argv[1:]
for i,(name,txt) in enumerate(secs):
    tag=f'{i:02d}'
    if only and tag not in only: continue
    out=f'tts2/{tag}.wav'
    if os.path.exists(out): continue
    for k in range(8):
        try:
            d=gen(MODEL,[{"text":STYLE+txt.strip()}],{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":VOICE}}}},timeout=300)
            idd=d['candidates'][0]['content']['parts'][0]['inlineData']; pcm=base64.b64decode(idd['data']); mt=idd['mimeType']; break
        except Exception as e:
            print('err',tag,e,flush=True); time.sleep(30)
    else: sys.exit(1)
    fmt=[] if 'wav' in mt else ['-f','s16le','-ar','24000','-ac','1']
    subprocess.run(['ffmpeg','-v','error','-y',*fmt,'-i','-',out],input=pcm)
    print(tag,name,len(pcm)/48000,flush=True)

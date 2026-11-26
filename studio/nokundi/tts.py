import base64,subprocess,sys,time
from gem import gen
STYLE=("Read this Urdu narration as an energetic, expressive Pakistani TV news documentary narrator (Daily Pakistan style): fast confident pace, punchy emphasis on numbers and names, short dramatic pauses before questions. Read exactly this text and nothing else:\n\n")
txt=open('script_sample.txt').read()
for k in range(6):
    try:
        d=gen(sys.argv[1] if len(sys.argv)>1 else 'gemini-3.8-flash-tts',[{"text":STYLE+txt}],{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":"Charon"}}}},timeout=300)
        p=d['candidates'][0]['content']['parts'][0]['inlineData'];pcm=base64.b64decode(p['data']);break
    except Exception as e: print('err',e,flush=True);time.sleep(30)
else: sys.exit(1)
subprocess.run(['ffmpeg','-v','error','-y','-f','s16le','-ar','24000','-ac','1','-i','-','vo_raw.wav'],input=pcm)
print('dur',len(pcm)/48000)

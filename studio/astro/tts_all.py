import base64,subprocess,sys,time,json
from concurrent.futures import ThreadPoolExecutor
from gem import gen
import os
MODEL=os.environ.get('TTSM','gemini-3.8-flash-tts')
STYLE=("Read this Urdu narration as an energetic, expressive Pakistani TV news documentary narrator (Daily Pakistan style): fast confident pace, punchy emphasis on numbers and names, short dramatic pauses before questions. Read exactly this text and nothing else:\n\n")
C=json.load(open('script_chapters.json'))
ids=sys.argv[1].split(',') if len(sys.argv)>1 else [c['id'] for c in C]
def one(c):
    if c['id'] not in ids: return
    n=len(c['text'].split())
    for k in range(int(os.environ.get("TRIES","12"))):
        try:
            d=gen(MODEL,[{"text":STYLE+c['text']}],{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":"Charon"}}}},timeout=300)
            pcm=base64.b64decode(d['candidates'][0]['content']['parts'][0]['inlineData']['data'])
            dur=len(pcm)/48000
            if dur < n*0.25 or dur > n*0.6: print(c['id'],'bad dur',dur,n,flush=True); continue
            break
        except Exception as e: print(c['id'],'err',str(e)[:150],flush=True); time.sleep(60)
    else: print(c['id'],'FAILED',flush=True); return
    subprocess.run(['ffmpeg','-v','error','-y','-f','s16le','-ar','24000','-ac','1','-i','-','-af','silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,atempo=1.12,loudnorm=I=-16:TP=-1.5','-ar','48000','-ac','1',f'tts/{c["id"]}.wav'],input=pcm)
    print(c['id'],'ok',round(dur/1.12,1),flush=True)
with ThreadPoolExecutor(2) as ex: list(ex.map(one,C))

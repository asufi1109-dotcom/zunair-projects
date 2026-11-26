import base64,subprocess,json,time,os
from gem import gen
MODEL='gemini-2.5-flash-preview-tts'
STYLE=("Read this Urdu narration as an energetic, expressive Pakistani TV news documentary narrator (Daily Pakistan style): fast confident pace, punchy emphasis on numbers and names, short dramatic pauses before questions. Read exactly this text and nothing else:\n\n")
C=json.load(open('script_chapters.json'))
os.makedirs('ttsp',exist_ok=True)
for p in range(0,len(C),2):
    out=f'ttsp/p{p//2+1:02d}.wav'
    if os.path.exists(out): continue
    txt="\n\n".join(c['text'] for c in C[p:p+2]); n=len(txt.split())
    for k in range(3):
        try:
            d=gen(MODEL,[{"text":STYLE+txt}],{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":"Charon"}}}},timeout=600)
            pcm=base64.b64decode(d['candidates'][0]['content']['parts'][0]['inlineData']['data']); dur=len(pcm)/48000
            if dur<n*0.25 or dur>n*0.6: print(out,'bad dur',dur,n,flush=True); continue
            break
        except Exception as e: print(out,'err',str(e)[:200],flush=True); time.sleep(30)
    else: print(out,'FAILED',flush=True); continue
    subprocess.run(['ffmpeg','-v','error','-y','-f','s16le','-ar','24000','-ac','1','-i','-','-af','silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,atempo=1.12,loudnorm=I=-16:TP=-1.5','-ar','48000','-ac','1',out],input=pcm)
    print(out,'ok',round(dur/1.12,1),n,flush=True)

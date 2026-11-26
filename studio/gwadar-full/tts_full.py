import base64,sys,os,subprocess,time,json
from concurrent.futures import ThreadPoolExecutor
from gem import gen
VOICE='Charon'
MODELS=['gemini-3.8-flash-tts','gemini-3.1-flash-tts-preview','gemini-3.8-flash-lite-tts','gemini-2.5-flash-preview-tts','gemini-2.5-pro-preview-tts']
STYLE=open('style.txt').read()
paras=[p.strip() for p in open('../scripts/gwadar-script.txt').read().split('\n') if p.strip()]
chunks=[];cur=[]
for p in paras:
    cur.append(p)
    if sum(len(x.split()) for x in cur)>=260: chunks.append('\n'.join(cur)); cur=[]
if cur: chunks.append('\n'.join(cur))
json.dump(chunks,open('chunks.json','w'),ensure_ascii=False)
os.makedirs('tts',exist_ok=True)
print(len(chunks),'chunks',flush=True)
def run(i):
    out=f'tts/{i:02d}.wav'
    if os.path.exists(out): return
    for k in range(12):
        model=MODELS[(i+k)%len(MODELS)] if k else MODELS[i%2]
        try:
            d=gen(model,[{"text":STYLE+chunks[i]}],{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":VOICE}}}},timeout=400)
            idd=d['candidates'][0]['content']['parts'][0]['inlineData']; pcm=base64.b64decode(idd['data']); mt=idd['mimeType']
            fmt=[] if 'wav' in mt else ['-f','s16le','-ar','24000','-ac','1']
            subprocess.run(['ffmpeg','-v','error','-y',*fmt,'-i','-',out+'.tmp.wav'],input=pcm); os.rename(out+'.tmp.wav',out)
            print('ok',i,model,len(pcm)/48000,flush=True); return
        except Exception as e:
            print('err',i,model,str(e)[:120],flush=True); time.sleep(8)
with ThreadPoolExecutor(6) as ex: list(ex.map(run,range(len(chunks))))
print('DONE',flush=True)

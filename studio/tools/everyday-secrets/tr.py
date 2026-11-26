import base64,sys
from concurrent.futures import ThreadPoolExecutor
from gem import gen,text
b=base64.b64encode(open('a48.mp3','rb').read()).decode()
A={"inline_data":{"mime_type":"audio/mp3","data":b}}
p1="""Transcribe this Urdu/Hindi narration completely and verbatim in Urdu script (keep English words in Latin script). Output a JSON list of segments: [{"t":"mm:ss","text":"..."}], one segment per sentence, covering the whole audio to the end."""
p2="""You are a voice director. Analyze this narrator's delivery in detail so it can be recreated with a female TTS voice: speaking rate (approx words per minute), pacing, pauses between items, energy, tone, pitch movement, emphasis patterns, how each list item is introduced (e.g. 'number X'), hook/intro style, outro style, background music presence and loudness. Then list the structure: intro, each numbered item with its topic and approx start time (mm:ss), then outro. Answer in English, concise."""
def j1(): open('transcript.json','w').write(text(gen("gemini-flash-latest",[A,{"text":p1}],{"responseMimeType":"application/json","temperature":0})))
def j2(): open('style.txt','w').write(text(gen("gemini-flash-latest",[A,{"text":p2}],{"temperature":0.2})))
with ThreadPoolExecutor(2) as ex:
    for f in [ex.submit(j1),ex.submit(j2)]: f.result()
print("ok")

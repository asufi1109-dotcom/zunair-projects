import json,urllib.request
def gen(model,parts,cfg=None,timeout=900,system=None):
    body={"contents":[{"parts":parts}]}
    if cfg: body["generationConfig"]=cfg
    if system: body["systemInstruction"]={"parts":[{"text":system}]}
    r=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",data=json.dumps(body).encode(),headers={"Content-Type":"application/json"})
    return json.load(urllib.request.urlopen(r,timeout=timeout))
def text(d): return d['candidates'][0]['content']['parts'][0]['text']

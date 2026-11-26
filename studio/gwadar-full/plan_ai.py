import json,re
from gem import gen,text
paras=[p.strip() for p in open('../scripts/gwadar-script.txt').read().split('\n') if p.strip()]
sents=[]
for p in paras:
    for s in re.split(r'(?<=[۔؟!])\s+',p):
        if s.strip(): sents.append(s.strip())
print(len(sents))
prompt=("You plan B-roll for an Urdu YouTube documentary about Gwadar, Pakistan (port, new international airport, free zone, CPEC, Balochistan, ships, industry, investors, challenges). "
"For EACH numbered Urdu sentence return 2 short English stock-video search queries (Pexels/Pixabay) that visually match it. "
"Prefer concrete generic visuals that exist on stock sites (e.g. 'container ship port aerial', 'airport runway airplane landing', 'arabian sea coast cliffs', 'factory workers assembly line', 'world map globe', 'money counting rupees', 'desert road truck', 'construction crane', 'fishermen boat'). Avoid people faces of politicians. "
"Also give 'stat': a short Urdu on-screen number callout ONLY if the sentence has a key number (e.g. {\"n\":\"3,658\",\"l\":\"میٹر لمبا رن وے\"}), else null. Use Western digits for n. "
"Return JSON list: [{\"i\":index,\"q\":[q1,q2],\"stat\":...}] for all sentences, nothing else.\n\n"+
"\n".join(f"{i}. {s}" for i,s in enumerate(sents)))
import time
for M in ['gemini-3.5-flash','gemini-3.8-flash','gemini-2.5-flash','gemini-3-flash-preview']:
    try:
        d=gen(M,[{"text":prompt}],{"responseMimeType":"application/json","temperature":0.4},timeout=600); break
    except Exception as e: print(M,e)
plan=json.loads(text(d))
json.dump({'sents':sents,'plan':plan},open('plan.json','w'),ensure_ascii=False,indent=0)
print(len(plan),plan[:3])

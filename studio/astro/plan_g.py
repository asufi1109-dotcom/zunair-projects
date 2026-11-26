import json,re
from gem import gen,text
SE=json.load(open('sents.json'))
REAL={'r_a_pad':'Long March rocket standing on launch pad at dawn','r_a_cabin':'astronauts strapped inside Shenzhou capsule','r_a_liftoff':'rocket liftoff with fire and smoke','r_a_ascent':'rocket climbing into sky','r_a_onboard':'onboard camera view in capsule during ascent','r_a_sep':'rocket stage separation in space','r_a_cabin2':'crew in capsule, another angle','r_a_aliwave':'Zeeshan Ali in white spacesuit smiling and waving, crowd behind','r_a_crowd':'crowd waving Chinese and Pakistani flags at send-off','r_a_salute':'three astronauts saluting at send-off ceremony','r_a_wave3':'three astronauts in spacesuits waving','r_a_bus':'astronauts bus leaving for launch pad','r_a_ali1':'Zeeshan Ali close-up in spacesuit','r_a_ali2':'Zeeshan Ali speaking at press conference, close-up','r_a_ali3':'Zeeshan Ali speaking, close-up','r_a_ali4':'Zeeshan Ali speaking, medium','r_a_ali6':'Zeeshan Ali interview close-up','r_a_crew3':'three astronauts seated at press conference behind glass','r_a_crew4':'three astronauts at press conference, red background Chinese flag','r_a_spokes':'Chinese space agency spokesperson at podium','r_a_hall':'press conference hall Jiuquan, big blue screen','r_a_portraits':'portraits of the three astronauts'}
for k in list(REAL):
    import os
    if not os.path.exists(f'rem/public/{k}.mp4'): REAL.pop(k)
lines="\n".join(f"{i}|{round(x['e']-x['t'],1)}s|{x['s']}" for i,x in enumerate(SE))
P=f"""Plan visuals for an Urdu documentary about Pakistan's first astronaut (Shenzhou-24, Tiangong). For EACH sentence pick 1 visual (2 if longer than 4.5 s). Visual = a REAL clip key from the menu (preferred whenever the sentence is about today's launch, the crew, Zeeshan Ali, press conference, send-off) or a stock search "q:<2-4 English words>" for Pexels (space station, earth from orbit, Pakistan flag, Islamabad, Beijing, laboratory, seeds, algae, moon, satellites, rocket museum, children, etc). Never use the same q twice; vary real clips, do not use the same real clip in consecutive sentences; real clips may repeat in the whole video at most 5 times each.
Also: "stat": [number_or_short_Urdu, short Urdu label] ONLY when the sentence states a key number/date (copy it exactly from the sentence, digits allowed like 2003, 25 کروڑ); at most one every ~4 sentences. "tag": true when a stock clip stands in for a specific real thing (e.g. Tiangong, Badr-1 satellite, Rehbar rocket, SUPARCO, Ahsan Iqbal event). "low": Urdu lower-third name only first time a person appears on screen in a real clip.
REAL MENU: {json.dumps(REAL)}
Return JSON list: [{{"i":0,"v":["r_a_liftoff","q:rocket launch night"],"stat":null,"tag":false,"low":null}},...] for every i.
SENTENCES (i|duration|text):
{lines}"""
d=gen('gemini-3.5-flash',[{"text":P}],{"responseMimeType":"application/json","temperature":0.4})
J=json.loads(text(d)); json.dump(J,open('shots_auto.json','w'),ensure_ascii=False,indent=0)
print(len(J),len(SE))

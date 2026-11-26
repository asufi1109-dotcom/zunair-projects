import json
from gem import gen,text
C=json.load(open('script_chapters.json'))
old="\n\n".join(f"[{c['id']}] {c['title']}\n{c['text']}" for c in C)
facts=open('facts_extra.txt').read()
P=f"""You write narration for a faceless Urdu YouTube documentary channel (Pakistan pride, formal but simple Urdu, Daily-Pakistan/Exploration-World tone). Expand the existing short script into a FULL 15-16 minute script of about 3300-3400 Urdu words total, in 14 chapters.
Structure: hook question -> "ناظرین" stakes -> today's launch -> docking -> Tiangong explained step by step (new) -> China's human spaceflight journey (new) -> who is Zeeshan Ali + crew -> Pakistan's own space history Rehbar to Badr (new) -> Pakistan-China space friendship 2018-2025 satellites, iCube-Qamar (new) -> selection and training story -> what he will do in space (experiments, explain microalgae/quinoa simply) -> what life on a space station is like (only from facts; you may explain simple physics like weightlessness in plain words, no numbers not in facts) -> his message + Pakistan reaction -> what Pakistan gains / future Moon, rover, "launch pad" -> close with question for comments, subscribe line, "اللہ حافظ".
Keep the existing chapters' sentences where they fit (you may lightly expand). Use ONLY facts and numbers from the FACTS list; never invent a number, date, name or quote. Numbers written as Urdu words (e.g. دو ہزار تیس). Short sentences, each ending with ۔ or ؟ . No headings inside text, no stage directions, no English words (write names in Urdu script). Each chapter 180-300 words.
Return JSON: [{{"id":"c01","title":"<short Urdu chapter title>","text":"<narration>"}}, ...] exactly 14 items.

FACTS:
{facts}

EXISTING SCRIPT:
{old}"""
d=gen('gemini-3.5-flash',[{"text":P}],{"responseMimeType":"application/json","temperature":0.7})
J=json.loads(text(d))
json.dump(J,open('script_full_chapters.json','w'),ensure_ascii=False,indent=1)
print(len(J),sum(len(c['text'].split()) for c in J))
for c in J: print(c['id'],c['title'],len(c['text'].split()))

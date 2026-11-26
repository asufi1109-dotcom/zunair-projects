import json
from gem import gen,text
J=json.load(open('script_full_chapters.json')); facts=open('facts_extra.txt').read()
P=f"""Expand this Urdu documentary script so EVERY chapter has 230-270 words (total about 3400). Add depth with explanation, context, storytelling, rhetorical questions and "دوستو"/"ناظرین" asides, simple analogies; do NOT add any new number, date, name or quote beyond the FACTS. Keep same 14 chapters, ids and titles, same order, no headings in text, no English words, sentences end with ۔ or ؟. Return the same JSON shape.
FACTS:
{facts}
SCRIPT:
{json.dumps(J,ensure_ascii=False)}"""
d=gen('gemini-3.5-flash',[{"text":P}],{"responseMimeType":"application/json","temperature":0.6})
J2=json.loads(text(d)); json.dump(J2,open('script_full_chapters.json','w'),ensure_ascii=False,indent=1)
print(len(J2),sum(len(c['text'].split()) for c in J2),[len(c['text'].split()) for c in J2])

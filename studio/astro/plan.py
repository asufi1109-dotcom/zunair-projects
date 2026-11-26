import json, sys, os, time, re
from concurrent.futures import ThreadPoolExecutor
from gem import gen, text

C = {c['id']: c for c in json.load(open('script_chapters.json'))}
FACTS = json.load(open('facts_visual.json')) if os.path.exists('facts_visual.json') else {}
PLACES = "rekodiq nokundi chagai dalbandin saindak taftan quetta sibi jacobabad rohri hyderabad karachi portqasim mashkel washuk panjgur hoshab turbat gwadar khuzdar awaran bela kharan islamabad zhob lahore kashgar dubai hormuz muscat"
REAL = {
  'r_pm1': 'PM Shehbaz Sharif meeting room with Barrick delegation (Nov 2026), wide shot',
  'r_pm2': 'PM Shehbaz Sharif with Barrick chairman John Thornton (Nov 2026)',
  'r_bristow': 'Barrick CEO Mark Bristow speaking at Pakistan Minerals Investment Forum',
  'r_forum': 'Pakistan Minerals Investment Forum hall, Barrick CEO on stage',
  'r_gwcoast': 'real aerial of Gwadar city coastal road (Marine Drive)',
  'r_gwport2': 'real aerial of Gwadar port cranes and berths',
  'r_sign': 'Gwadar Port Authority signing ceremony with Chinese firm officials',
  'r_mine1': 'aerial open-pit mine terraces (representational)',
  'r_mine2': 'aerial deep open-pit copper mine (representational)',
  'r_mine3': 'huge desert open-pit mine with mountains (representational)',
}
SYS = f"""You are a video editor for a fast Urdu YouTube documentary in Vox / Johnny Harris / Think School style.
You get one chapter's narration as numbered words with start times (seconds). Return ONLY JSON: {{"shots":[...]}}.
Rules:
- A new shot every 1.6-3.2 seconds (faster, ~1.0-1.5 s, in the first 10 seconds of chapter c01). Shots cover the whole chapter from t=0 to the end. Shot "t" = start time of the word where it begins (use the given times exactly). Sorted by t.
- Visuals must match the words being spoken at that moment. Facts on screen must be exactly as the script says (places, which line, which road).
- prefix/suffix fields only contain $, Rs, % or empty; all Urdu words go in label/chip.
- About 45% clips, 55% graphics (map, counter, progress, news, compare, timeline, quote). Never two maps in a row longer than 8 s total; vary types.
- On-screen text: Urdu only (Nastaliq), max 7 words, only facts that the narration states. Numbers in on-screen text may use digits.
- "at": the time (s) the text/number should pop = the time of the key word.
Shot types and fields:
 clip: {{"t","type":"clip","q":"<english stock footage search query, 2-4 words, concrete visual>" OR "src":"<real clip key>","tag":true if stock footage stands in for a Pakistani place/thing, "text":"<urdu>"(optional),"mode":"under|big|box|typer|lower","u":"<one word from text to underline>","ut":<time of that word>,"at":<time>,"color":"gold|red|copper|blue"}}
 map: {{"t","type":"map","view":"pakistan|balochistan|chagai|corridor|rail|region|gwadar" OR "cam":[[t,"view"],[t2,"view2"]],"pins":[{{"k":"<place key>","text":"<urdu name>","t":<time>,"big":bool}}],"routes":[{{"pts":["key","key",...],"t":<time>,"d":<draw seconds>,"dashed":bool(proposed/planned),"color":"gold|blue|red|white"}}],"chips":[{{"text":"<urdu>","t":<time>,"bg":"gold|red"}}],"legend":bool,"num":{{"value":<number>,"label":"<urdu>","t":<time>,"prefix":""}}}}
   place keys: {PLACES}
 counter: {{"t","type":"counter","value":<number>,"prefix":"$ or Rs or empty","suffix":"% or empty ONLY (never Urdu here)","label":"<urdu unit + meaning, e.g. کلومیٹر لمبی ریلوے لائن>","chip":"<short urdu context>","at":<time>,"q":"<optional background stock query>"}}
 progress: {{"t","type":"progress","value":<0-100>,"label":"<urdu>","chip":"<urdu>","at":<time>,"q":"<optional>"}}
 news: {{"t","type":"news","source":"<urdu source e.g. ڈان / ایکسپریس ٹریبیون / اے پی پی / وزارتِ منصوبہ بندی>","date":"<date in Urdu digits e.g. ۱۵ نومبر ۲۰۲۶>","headline":"<urdu headline, <=12 words, faithful>","sub":"<optional urdu>","at":<time>}}
 compare: {{"t","type":"compare","title":"<urdu>","a":{{"value":<n>,"label":"<urdu>","prefix":"","suffix":""}},"b":{{...}},"at":<time>,"q":"<optional>"}}
 timeline: {{"t","type":"timeline","title":"<urdu>","items":[{{"year":"2021","label":"<urdu>","t":<time>}}]}} (2-4 items)
 quote: {{"t","type":"quote","text":"<urdu paraphrase of an official statement>","by":"<urdu name>","at":<time>,"q":"<optional>"}}
 title: {{"t":0,"type":"title","num":"<e.g. باب ۲>","title":"<chapter title>","q":"<stock query>"}} — use ONLY as the first shot of chapters c02..c12, 1.6-2.2 s long.
Real Pakistani clips you may use with "src" (use each where it fits the words, 2-4 s; prefer them over stock when relevant; r_mine* are representational so set tag true): {json.dumps(REAL, ensure_ascii=False)}
Stock queries: concrete and visual (e.g. "desert highway aerial", "freight train desert", "container ship port aerial", "gold bars", "copper wire", "excavator mining", "construction workers road", "balochistan mountains", "map planning meeting", "soldiers patrol desert"). Avoid people's faces implying specific officials.
Return valid JSON only."""

def plan(cid):
    out = f'plans/{cid}.json'
    if os.path.exists(out): return cid, 'cached'
    while not os.path.exists(f'asr/{cid}.json'): time.sleep(5)
    A = json.load(open(f'asr/{cid}.json'))
    words = ' '.join(f'{i}:{w[0]}@{w[1]}' for i, w in enumerate(A['words']))
    prompt = f"Chapter {cid}: {C[cid]['title']}\nDuration: {A['dur']} s\nScript text (correct spelling):\n{C[cid]['text']}\n\nKey facts for graphics: {json.dumps(FACTS.get(cid, []), ensure_ascii=False)}\n\nTimed words (ASR spelling may be wrong, times are right):\n{words}"
    for k in range(8):
        try:
            d = gen('gemini-3.5-flash', [{"text": prompt}], {"responseMimeType": "application/json", "temperature": 0.6}, system=SYS, timeout=300)
            J = json.loads(text(d))
            shots = J['shots'] if isinstance(J, dict) else J
            shots = sorted([s for s in shots if 't' in s], key=lambda s: s['t'])
            assert len(shots) > 8
            json.dump({'dur': A['dur'], 'shots': shots}, open(out, 'w'), ensure_ascii=False, indent=1)
            return cid, len(shots)
        except Exception as e:
            print(cid, 'retry', str(e)[:120], flush=True); time.sleep(15 + 10 * k)
    return cid, 'FAILED'

if __name__ == '__main__':
    os.makedirs('plans', exist_ok=True)
    ids = sys.argv[1].split(',')
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(plan, ids): print(*r, flush=True)

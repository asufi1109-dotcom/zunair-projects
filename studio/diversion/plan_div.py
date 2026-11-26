import json
from gem import gen, text
SE = json.load(open('sents.json'))
REAL = {
 'y:RycWjdyffNw:20:tl': 'Dasu: muddy Indus river flowing out of diversion tunnel outlets (real news footage)',
 'y:RycWjdyffNw:26:tl': 'Dasu construction site with machinery and tunnel portal (real)',
 'y:RycWjdyffNw:30:tl': 'Dasu aerial of construction site in gorge (real)',
 'y:RycWjdyffNw:45:tl': 'Dasu: two diversion tunnel portals, river entering (real)',
 'y:RycWjdyffNw:60:tl': 'Dasu concrete batching plant, workers (real)',
 'y:RycWjdyffNw:65:tl': 'Dasu aerial of tunnel intake structures with river (real)',
 'y:RycWjdyffNw:70:tl': 'Dasu tunnel portals in rock wall, river (real)',
 'y:RycWjdyffNw:80:tl': 'Dasu river gorge with cofferdam (real)',
 'y:RycWjdyffNw:95:tl': 'Dasu valley with vehicles on dry riverbed (real)',
 'y:RycWjdyffNw:100:tl': 'inside a lit construction tunnel (real)',
 'y:w6oien-u9-g:40:top': 'Diamer-Bhasha: big tunnel portal in rock with yellow lights (real)',
 'y:w6oien-u9-g:46:top': 'Diamer-Bhasha: dark tunnel interior being dug (real)',
 'y:w6oien-u9-g:90:top': 'Diamer-Bhasha: lit tunnel interior (real)',
 'y:w6oien-u9-g:120:top': 'Diamer-Bhasha: excavator and dump trucks at site (real)',
 'y:w6oien-u9-g:130:top': 'Diamer-Bhasha: wide view of barren valley site (real)',
 'y:w6oien-u9-g:135:top': 'Diamer-Bhasha: rock excavation (real)',
 'y:lhPHdqHPVyk:6:left': '3D animation: Indus river winding through mountains (Dasu model)',
 'y:lhPHdqHPVyk:22:left': '3D animation: river valley close (Dasu model)',
 'y:lhPHdqHPVyk:30:left': '3D animation: completed Dasu dam with river',
 'y:lhPHdqHPVyk:81:left': '3D animation: upstream cofferdam structure',
 'y:lhPHdqHPVyk:91:left': '3D animation: downstream cofferdam and tunnels',
 'y:lhPHdqHPVyk:141:left': '3D animation: dam face with spillway, WAPDA logo',
 'y:lhPHdqHPVyk:146:left': '3D animation: dam spillway releasing water',
 'ai:ai_diversion_site': 'AI photo: dam site with river diverted into tunnel, dry riverbed between cofferdams, machines',
 'ai:ai_tunnel_flow': 'AI photo: inside giant diversion tunnel with river rushing through',
 'ai:ai_dam_complete': 'AI photo: completed tall concrete dam in Karakoram canyon with lake',
 'ai:ai_cofferdam': 'AI photo: rock-fill cofferdam across river with workers',
 'g:diagram': 'animated diagram explaining river diversion (tunnel + 2 cofferdams + dry zone) - use ONCE in the analogy chapter c03 for the sentence that explains the method with tunnels and cofferdams',
 'g:route': 'animated map along Indus: Chilas, Diamer-Bhasha, Dasu (74 km), Tarbela - use ONCE where Diamer-Bhasha location 74 km above Dasu is mentioned',
}
lines = "\n".join(f"{i}|{x['c']}|{round(x['e']-x['t'],1)}s|{x['s']}" for i, x in enumerate(SE))
P = f"""Plan visuals for an Urdu documentary (about 10 min) on how Pakistan diverted the Indus river at Dasu and Diamer-Bhasha dams, with Tarbela and Hoover dam history.
For EACH sentence give "v": a list of visuals in order. Chapter c01 is the HOOK: give 3-4 visuals per sentence (fast 1.5 s cuts). Other chapters: 1 visual, 2 if the sentence is longer than 4.5 s, 3 if longer than 9 s.
Visual types:
- a key from the REAL/AI/GRAPHIC MENU (real footage keys may be used at most 3 times each in the whole video, never in consecutive sentences; AI keys at most 3 times each; graphics exactly once each)
- "q:<2-4 English words>" Pexels stock search (rivers, mountains, Karakoram, glaciers melting, water flowing, construction workers, excavators, concrete pouring, road roller, drilling rock, tunnel boring, cranes, power lines, turbines, farms irrigation, Pakistan flag, flood, city lights, Hoover dam, Colorado river canyon). Never repeat the same q.
- "v:<2-3 English words>" a VERTICAL stock clip (use exactly 4 in the whole video, in different chapters, for short dramatic moments)
- "split:q:<words>|q:<words>" a split screen comparing two things (use exactly 2 in the whole video, e.g. Dasu vs Diamer-Bhasha, or before vs after)
Also per sentence:
"stat": [number, short Urdu label] ONLY when the sentence states a key number; number must be written with western digits exactly as in the sentence meaning (e.g. "272" for دو سو بہتر, "4500", "1.33", "15500", "133", "35"), label 1-3 Urdu words incl. unit (e.g. "میٹر اونچا ڈیم", "ارب روپے"). At most one stat every 3 sentences, about 14 total.
"hit": true for about 8 dramatic sentences (river diverted, historic, biggest numbers) -> camera shake + boom.
"tag": true when a stock clip stands in for a specific real Pakistani place/thing.
REAL/AI/GRAPHIC MENU: {json.dumps(REAL, ensure_ascii=False)}
Return JSON list for every i: [{{"i":0,"v":["q:mighty river gorge","ai:ai_diversion_site","v:river rapids"],"stat":null,"hit":true,"tag":false}},...]
SENTENCES (i|chapter|duration|text):
{lines}"""
d = gen('gemini-3.5-flash', [{"text": P}], {"responseMimeType": "application/json", "temperature": 0.4})
J = json.loads(text(d)); json.dump(J, open('shots.json', 'w'), ensure_ascii=False, indent=0)
print(len(J), len(SE))

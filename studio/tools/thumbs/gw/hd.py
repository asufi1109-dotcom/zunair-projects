import sys,json,base64,urllib.request
sys.path.insert(0,'../../../gwadar-full'); from gem import gen
from PIL import Image
pm=base64.b64encode(open('pm1.jpg','rb').read()).decode()
st=base64.b64encode(open('ML1-1.jpg','rb').read()).decode()
P={'a':"Left two-thirds: Gwadar deep-sea port in Balochistan, Pakistan, turquoise Arabian Sea, giant cargo ship with colourful containers at orange gantry cranes, new Gwadar International Airport terminal with a large white passenger jet taking off behind, Pakistan and China flags on tall poles, hammerhead cliffs. Right third: Pakistani Prime Minister Shehbaz Sharif, smiling, navy suit with Pakistan flag pin, pointing his finger toward the port, chest-up.",
'b':"A huge modern airport runway on the Balochistan coast at Gwadar, golden sandstone cliffs and turquoise Arabian Sea behind, one giant white double-decker jet (no airline logos) landing low over the runway, gleaming new terminal building with Pakistan flag. Right third: Pakistani Prime Minister Shehbaz Sharif, surprised wide-eyed expression, navy suit, pointing at the plane, chest-up.",
'c':"Gwadar Free Zone in Balochistan: new white factories and warehouses, workers in orange vests and hard hats, a truck carrying colourful export containers driving toward a port with yellow cranes and a cargo ship on turquoise sea, Pakistan and China flags flying. Right third: Pakistani Prime Minister Shehbaz Sharif, big happy smile, navy suit, pointing toward the factories, chest-up."}
k=sys.argv[1]
txt=("Create an ultra-sharp, high-detail, professional YouTube thumbnail photo, 16:9, bright hyper-saturated photoreal style and lighting like the second reference image (style only, ignore its text). The man must look exactly like the man in the centre (cream shirt) of the first reference photo: Shehbaz Sharif, grey swept-back hair, grey moustache; crisp skin detail, in perfect focus. "+P[k]+" Everything tack-sharp, no blur, no noise, clean edges, crisp details. Keep the top 20% plain blue sky. No text, no letters, no watermark, no logos.")
d=gen(sys.argv[2],[{"text":txt},{"inline_data":{"mime_type":"image/jpeg","data":pm}},{"inline_data":{"mime_type":"image/jpeg","data":st}}],
 cfg={"responseModalities":["IMAGE"],"imageConfig":{"aspectRatio":"16:9","imageSize":"4K"}})
for p in d['candidates'][0]['content']['parts']:
    if 'inlineData' in p: open(f'hd_{k}.png','wb').write(base64.b64decode(p['inlineData']['data'])); print(k,Image.open(f'hd_{k}.png').size); break
else: print(k,json.dumps(d)[:500])

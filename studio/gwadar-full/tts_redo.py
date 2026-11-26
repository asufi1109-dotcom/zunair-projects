import re
src=open('tts_full.py').read()
src=src.replace("'gemini-3.8-flash-lite-tts',","")
src=re.sub(r"json.dump\(chunks.*\n","",src)
src=src.replace("list(ex.map(run,range(len(chunks))))","list(ex.map(run,[10,11]))")
exec(src)

import json,re,difflib
norm=lambda w:re.sub(r'[^\w]','',w).replace('ي','ی').replace('ك','ک').replace('ۃ','ہ').replace('ھ','ہ')
C=json.load(open('script_chapters.json')); out=[]
for c in C:
    A=json.load(open(f"asr/{c['id']}.json")); W=A['words']
    ss=[s.strip() for s in re.split(r'(?<=[۔؟:])\s+|\n',c['text']) if s.strip()]
    cw=[]; idx=[]
    for s in ss: idx.append(len(cw)); cw+=s.split()
    sm=difflib.SequenceMatcher(None,[norm(x) for x in cw],[norm(w[0]) for w in W],autojunk=False); mp={}
    for b in sm.get_matching_blocks():
        for k in range(b.size): mp[b.a+k]=b.b+k
    def wt(i):
        if i in mp: return W[mp[i]][1]
        lo=max([k for k in mp if k<i],default=None); hi=min([k for k in mp if k>i],default=None)
        tl=W[mp[lo]][1] if lo is not None else 0; th=W[mp[hi]][1] if hi is not None else A['dur']
        il=lo if lo is not None else 0; ih=hi if hi is not None else len(cw)
        return tl+(th-tl)*(i-il)/max(1,ih-il)
    L=[len(x.replace(' ','')) for x in ss]; tot=sum(L); cum=0; st=[]
    for k in range(len(ss)):
        p=A['dur']*cum/tot; cum+=L[k]
        i=idx[k]; m=W[mp[i]][1]-0.1 if i in mp else None
        st.append(0 if k==0 else (m if m is not None and abs(m-p)<2.5 else p))
    for k in range(1,len(st)): st[k]=max(st[k],st[k-1]+0.6)
    for k,s in enumerate(ss): out.append({'c':c['id'],'k':k,'t':round(st[k],2),'e':round(st[k+1] if k+1<len(ss) else A['dur'],2),'s':s})
json.dump(out,open('sents.json','w'),ensure_ascii=False,indent=0)
for i,x in enumerate(out): print(i,x['c'],x['t'],round(x['e']-x['t'],1),x['s'][:70])

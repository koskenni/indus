import re,json,collections
L=[l.split() for l in open('indus_corpus_1995.txt',encoding='latin-1').read().replace('\r','\n').split('\n') if l.strip()]
SIGN=re.compile(r'^(\d{3})(.)(..)$')
E=[]
for t in L:
    num=t[0]; code=t[1]; lines=[]; cur=None; i=2; extra=[]
    while i<len(t):
        x=t[i]
        if re.match(r'^[A-Z]L\d+$',x):
            cur=dict(mark=x,signs=[]); lines.append(cur)
            if x[0]=='A': extra=t[i+1:i+4]; i+=4; continue
        else:
            m=SIGN.match(x)
            if m: cur['signs'].append(dict(n=int(m.group(1)),v=m.group(2),f=m.group(3),raw=x))
            else: cur.setdefault('bad',[]).append(x)
        i+=1
    E.append(dict(num=num,code=code,extra=extra,lines=lines))
json.dump(E,open('c95.json','w'))
print(len(E)); print(collections.Counter(len(e['lines']) for e in E))
bad=[(e['num'],l.get('bad')) for e in E for l in e['lines'] if l.get('bad')]; print(len(bad),bad[:10])
print(collections.Counter(s['f'] for e in E for l in e['lines'] for s in l['signs']).most_common())
print(collections.Counter(s['n'] for e in E for l in e['lines'] for s in l['signs'] if s['n']>390 or s['n']==0).most_common(20))
print([e['num']+' '+' '.join(e['extra']) for e in E[:5]]); print([e['num'] for e in E if not e['num'].isdigit()][:20])

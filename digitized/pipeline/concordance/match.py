import re,csv,json,collections,difflib
D='/home/koskenni/ai/indus/digitized'
SIGN=re.compile(r'^(\d{3})(.)(.*)$')
E=[]
for ln in open('c95.txt',encoding='latin-1'):
    t=ln.split()
    if len(t)<4: continue
    lines=[];cur=None;i=2;f56=[]
    while i<len(t):
        x=t[i]
        if re.match(r'^[A-Z]L\d+$',x):
            cur=[];lines.append(cur)
            if not f56: f56=t[i+2:i+4]; i+=4; continue
        else:
            m=SIGN.match(x)
            if m and cur is not None: cur.append((int(m.group(1)),m.group(2),m.group(3)))
        i+=1
    key=t[0]; base=int(key) if key.isdigit() else (int(f56[0][:4]) if f56 and f56[0][:4].isdigit() else None)
    alt=[int(x[:4]) for x in f56 if x[:4].isdigit()]
    E.append(dict(key=key,code=t[1],f56=f56,base=base,alt=alt,lines=lines,raw=ln.strip()))
C=list(csv.DictReader(open(D+'/corpus_inscriptions.tsv'),delimiter='\t'))
ours=collections.defaultdict(list)
for r in C:
    segs=[[t.rstrip('*') for t in s.split()] for s in r['text'].split('/')]
    ours[int(r['number'])].append(dict(id=r['inscription'],segs=segs,flat=[t for s in segs for t in s],r=r))
def flat95(e,mode):
    L=[[s[0] for s in l] for l in e['lines']]
    if mode=='rev_each': return [x for l in L for x in l[::-1]]
    if mode=='rev_all': return [x for l in L for x in l][::-1]
    if mode=='rev_each_rl': return [x for l in L[::-1] for x in l[::-1]]
    return [x for l in L for x in l]
# bootstrap: single-line both sides, unique base, equal length
cnt=collections.defaultdict(collections.Counter)
byb=collections.Counter(e['base'] for e in E)
for e in E:
    if e['base'] is None or byb[e['base']]!=1 or len(e['lines'])!=1: continue
    o=ours.get(e['base'],[])
    if len(o)!=1 or len(o[0]['segs'])!=1: continue
    a=o[0]['flat']; b=flat95(e,'rev_each')
    if len(a)!=len(b): continue
    for x,y in zip(a,b): cnt[x][y]+=1
M={x:c.most_common(1)[0][0] for x,c in cnt.items()}
pur=sum(c.most_common(1)[0][1] for c in cnt.values())/sum(sum(c.values()) for c in cnt.values())
print('bootstrap signs',len(M),'tokens',sum(sum(c.values()) for c in cnt.values()),'purity',round(pur,3))
json.dump({k:dict(v) for k,v in cnt.items()},open('boot.json','w'))
import pickle; pickle.dump((E,dict(ours)),open('data.pkl','wb'))

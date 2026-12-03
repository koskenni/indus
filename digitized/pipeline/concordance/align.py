import pickle,json,collections,difflib,csv
E,ours=pickle.load(open('data.pkl','rb'))
boot={k:collections.Counter(v) for k,v in json.load(open('boot.json')).items()}
def flat95(e,mode):
    L=[[s[0] for s in l] for l in e['lines']]
    if mode=='rev_each': return [x for l in L for x in l[::-1]]
    if mode=='rev_each_rl': return [x for l in L[::-1] for x in l[::-1]]
    return [x for l in L for x in l][::-1]
def score(a,b,cnt):
    # a: our 1979 signs, b: 1994 numbers; tokens equal if b in the set of observed images of a
    sm=difflib.SequenceMatcher(None,[x for x in a],[str(y) for y in b],autojunk=False)
    # use mapped comparison: map a to its majority 1994 number
    ma=[str(cnt[x].most_common(1)[0][0]) if x in cnt and cnt[x] else '?'+x for x in a]
    sm=difflib.SequenceMatcher(None,ma,[str(y) for y in b],autojunk=False)
    m=sum(bl.size for bl in sm.get_matching_blocks())
    return 2*m/(len(a)+len(b)) if a or b else 1, sm, ma
def run(cnt):
    res=[]
    for k,e in enumerate(E):
        cands=set()
        for b in [e['base']]+e['alt']:
            if b is not None: cands.update(x['id'] for x in ours.get(b,[]))
        best=None
        for b in set([e['base']]+e['alt']):
            for o in ours.get(b,[]):
                for mode in ('rev_each','rev_each_rl','rev_all'):
                    s,sm,ma=score(o['flat'],flat95(e,mode),cnt)
                    if best is None or s>best[0]+1e-9: best=(s,o['id'],mode,o['flat'],flat95(e,mode),ma)
        res.append((k,best))
    return res
res=run(boot)
# rebuild counts from aligned positions of good matches
cnt=collections.defaultdict(collections.Counter)
for k,b in res:
    if not b or b[0]<0.6: continue
    s,oid,mode,a,bb,ma=b
    sm=difflib.SequenceMatcher(None,ma,[str(y) for y in bb],autojunk=False)
    for op,i1,i2,j1,j2 in sm.get_opcodes():
        if op=='equal' or (op=='replace' and i2-i1==j2-j1):
            for i,j in zip(range(i1,i2),range(j1,j2)): cnt[a[i]][bb[j]]+=1
res=run(cnt)
pickle.dump((res,{k:dict(v) for k,v in cnt.items()}),open('align.pkl','wb'))
sc=[b[0] for k,b in res if b]
print('entries',len(E),'matched',len(sc),'unmatched',sum(1 for k,b in res if not b))
print('score dist',collections.Counter(round(min(s,0.999)*10)/10 for s in sc).most_common())
print('modes',collections.Counter(b[2] for k,b in res if b and b[0]>=0.6))
used=collections.Counter(b[1] for k,b in res if b and b[0]>=0.6)
allids=[o['id'] for v in ours.values() for o in v]
print('our inscriptions matched',len(used),'of',len(allids),'; matched by >1 entry',sum(1 for v in used.values() if v>1))

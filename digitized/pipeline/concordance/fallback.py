import pickle,collections,difflib
E,ours=pickle.load(open('data.pkl','rb')); res,cnt=pickle.load(open('align.pkl','rb'))
cnt={k:collections.Counter(v) for k,v in cnt.items()}
MAJ={k:c.most_common(1)[0][0] for k,c in cnt.items()}
def f95(e,mode):
    L=[[s[0] for s in l] for l in e['lines']]
    return [x for l in (L[::-1] if mode=='rev_each_rl' else L) for x in l[::-1]]
match={}  # our id -> (score, entry idx, mode, how)
for k,b in res:
    if b and b[0]>=0.6:
        if b[1] not in match or b[0]>match[b[1]][0]: match[b[1]]=(b[0],k,b[2],'key')
seqs=[(k,m,f95(e,m)) for k,e in enumerate(E) for m in ('rev_each','rev_each_rl')]
bylen=collections.defaultdict(list)
for k,m,s in seqs: bylen[len(s)].append((k,m,s,collections.Counter(s)))
for v in ours.values():
    for o in v:
        if o['id'] in match and match[o['id']][0]>=0.999: continue
        ma=[MAJ.get(x,-1) for x in o['flat']]; mc=collections.Counter(ma)
        best=match.get(o['id'])
        for L in range(max(0,len(ma)-2),len(ma)+3):
            for k,m,s,sc in bylen[L]:
                ov=sum((mc&sc).values())
                if 2*ov/(len(ma)+L+1e-9) < (best[0] if best else 0.6): continue
                r=difflib.SequenceMatcher(None,ma,s,autojunk=False).ratio()
                if best is None or r>best[0]+1e-9: best=(r,k,m,'content')
        if best: match[o['id']]=best
pickle.dump((match,cnt),open('match.pkl','wb'))
allids=[o['id'] for v in ours.values() for o in v]
print('matched',len(match),'of',len(allids))
print(collections.Counter((h, round(min(s,0.999),1)) for s,k,m,h in match.values()).most_common(20))
un=[o for v in ours.values() for o in v if o['id'] not in match]
print('unmatched',len(un),collections.Counter(o['r']['text'] for o in un).most_common(10))
print('401,400,399 ->',{x:cnt.get(x,collections.Counter()).most_common(3) for x in ('401','400','399')})

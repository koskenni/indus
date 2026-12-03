import pickle,json,collections,re
C='/home/koskenni/ai/indus/work/concord/'
E,ours=pickle.load(open(C+'data.pkl','rb')); match,cnt=pickle.load(open(C+'match.pkl','rb'))
sp=json.load(open('/home/koskenni/ai/indus/work/signs95/sprite.json'))
# 1979 numbers per 1995 entry
to79=collections.defaultdict(list)
for oid,(sc,k,mode,how) in match.items(): to79[k].append(oid)
# reverse concordance: 1994 sign -> 1979 signs (share>=5%)
rev=collections.defaultdict(collections.Counter)
for x,c in cnt.items():
    for y,n in c.items(): rev[y][x]+=n
REV={}
for y,c in rev.items():
    t=sum(c.values()); REV[y]=[x for x,n in c.most_common() if n>=2 and n/t>=0.05][:3]
ent=[]
for i,e in enumerate(E):
    toks=e['raw'].split()
    sides=[]; cur=None
    j=2
    while j<len(toks):
        t=toks[j]
        m=re.match(r'^([A-Z])L(\d+)$',t)
        if m:
            cur=dict(s=m.group(1),l=[]); sides.append(cur)
            j+=1 if sides and len(sides)>1 else 4   # first marker is followed by 3 fields
            continue
        if re.match(r'^\d{3}.{3}$',t) and cur is not None:
            cur['l'].append(t[:4])
        j+=1
    # group lines: marker letter = side, digit = line
    lines=[]
    for s in sides: lines.append([s['s'],s['l']])
    ids=sorted(set(to79.get(i,[])),key=lambda s:(int(re.sub(r'\D','',s) or 0),s))
    ent.append(dict(k=e['key'],c=e['code'],g=e['f56'][0][:4],q=e['f56'][0][4:],n79=ids,L=lines))
# side/line labels from raw
for e,x in zip(E,ent):
    marks=re.findall(r'\b([A-Z])L(\d)',e['raw'])
    for (s,l),ln in zip(marks,x['L']): ln[0]=s+l
grp=collections.Counter((x['g']) for x in ent if x['q'] in ('01','02','04'))
for x in ent: x['gn']=grp[x['g']] if x['q'] in ('01','02','04') else 0
freq=collections.Counter(t for x in ent for _,l in x['L'] for t in l)
out=dict(E=ent,SP=sp,REV={f'{k:03d}':v for k,v in REV.items()},F=freq)
s=json.dumps(out,separators=(',',':'))
open('data.json','w').write(s)
print(len(ent),len(s),sum(1 for x in ent if x['n79']),sum(1 for x in ent if not any(l for _,l in x['L'])))
print(ent[0],ent[2000])
# codes whose glyph is not the exact variant named by the code (letter missing from the sign list,
# or no letter given for a sign that has several forms)
cm=json.load(open('/home/koskenni/ai/indus/work/signs95/glyphs/code_map.json'))
out['FB']={c:f[:4] for c,f in cm.items() if f and f[3] not in '._' and f[:4]!=c[:3]+c[3].lower()}
s=json.dumps(out,separators=(',',':'))
open('data.json','w').write(s)
print('fallback codes',out['FB'])

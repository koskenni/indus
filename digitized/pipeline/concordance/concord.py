import pickle,collections,csv
match,cnt=pickle.load(open('match.pkl','rb'))
D='/home/koskenni/ai/indus/digitized'
SL=collections.OrderedDict()
for r in csv.DictReader(open(D+'/sign_list.tsv'),delimiter='\t'): SL.setdefault(r['sign'],0)
freq=collections.Counter()
for r in csv.DictReader(open(D+'/corpus_signs_long.tsv'),delimiter='\t'): freq[r['sign']]+=1
rows=[];inv=collections.defaultdict(collections.Counter)
for s in sorted(set(SL)|set(cnt),key=int):
    c=cnt.get(s,collections.Counter()); tot=sum(c.values())
    for y,n in c.items(): inv[y][s]+=n
    top=c.most_common()
    main=top[0][0] if top else ''
    share=top[0][1]/tot if tot else 0
    others=[f'{y}:{n}' for y,n in top[1:] if n>=2 and n/tot>=0.05]
    rows.append(dict(sign_1979=s,corpus_freq=freq[s],aligned=tot,parpola_1994=f'{main:03d}' if main!='' else '',share=f'{share:.3f}' if tot else '',
                     other_1994=' '.join(others),noise=' '.join(f'{y}:{n}' for y,n in top[1:] if not(n>=2 and n/tot>=0.05))))
for r in rows:
    if r['parpola_1994']:
        sh=[f'{x}:{n}' for x,n in inv[int(r['parpola_1994'])].most_common() if x!=r['sign_1979'] and n>=2 and n/sum(inv[int(r['parpola_1994'])].values())>=0.05]
        r['shares_1994_with']=' '.join(sh)
    else: r['shares_1994_with']=''
F=list(rows[0].keys())
with open('concordance_1979_1994.tsv','w',newline='') as fh:
    w=csv.DictWriter(fh,F,delimiter='\t',lineterminator='\n'); w.writeheader(); w.writerows(rows)
print('1979 signs',len(rows),'with mapping',sum(1 for r in rows if r['parpola_1994']),'unmapped used in corpus',[(r['sign_1979'],r['corpus_freq']) for r in rows if not r['parpola_1994'] and r['corpus_freq']])
print('splits (one 1979 -> several 1994):',[(r['sign_1979'],r['parpola_1994'],r['other_1994']) for r in rows if r['other_1994']])
m=collections.defaultdict(list)
for r in rows:
    if r['parpola_1994']: m[r['parpola_1994']].append(r['sign_1979'])
print('merges (several 1979 -> same main 1994):',{k:v for k,v in m.items() if len(v)>1})
print('distinct 1994 numbers used:',len(inv))

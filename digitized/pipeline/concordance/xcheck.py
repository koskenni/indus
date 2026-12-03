import pickle,collections,difflib,csv
E,ours=pickle.load(open('data.pkl','rb')); match,cnt=pickle.load(open('match.pkl','rb'))
OK=set()
for x,c in cnt.items():
    t=sum(c.values())
    for y,n in c.items():
        if n>=2 and n/t>=0.05: OK.add((x,y))
MAJ={k:c.most_common(1)[0][0] for k,c in cnt.items()}
O={o['id']:o for v in ours.values() for o in v}
def f95(e,mode):
    L=[[s for s in l] for l in e['lines']]
    return [x for l in (L[::-1] if mode=='rev_each_rl' else L) for x in l[::-1]]
out=[];kinds=collections.Counter();insc=collections.Counter()
for oid,(sc,k,mode,how) in match.items():
    o=O[oid]; e=E[k]; a=o['flat']; b=f95(e,mode); bn=[s[0] for s in b]
    # align on "compatible" tokens: map a token to 1994 if OK pair exists with b token
    ma=[MAJ.get(x,-1) for x in a]
    sm=difflib.SequenceMatcher(None,ma,bn,autojunk=False)
    diffs=[]
    for op,i1,i2,j1,j2 in sm.get_opcodes():
        if op=='equal': continue
        if op=='replace' and i2-i1==j2-j1:
            for i,j in zip(range(i1,i2),range(j1,j2)):
                if (a[i],bn[j]) in OK: continue
                diffs.append(('sign',i+1,a[i],f'{bn[j]:03d}{b[j][1]}',b[j][2]))
        else:
            diffs.append((op,i1+1,' '.join(a[i1:i2]),' '.join(f'{s[0]:03d}{s[1]}' for s in b[j1:j2]),' '.join(s[2] for s in b[j1:j2])))
    for d in diffs:
        kinds[(d[0],how)]+=1
        out.append(dict(inscription=oid,match=how,score=f'{sc:.2f}',e95=e['key'],kind=d[0],position=d[1],ours_1979=d[2],
            expected_1994=' '.join(f'{MAJ.get(x,-1):03d}' for x in d[2].split()) if d[2] else '',coded_1995=d[3],flags_1995=d[4],
            our_text=o['r']['text'],text_1995=' / '.join(' '.join(f'{s[0]:03d}{s[1]}' for s in l[::-1]) for l in e['lines'])))
    if diffs: insc[how]+=1
with open('crosscheck_1995.tsv','w',newline='') as fh:
    w=csv.DictWriter(fh,list(out[0].keys()),delimiter='\t',lineterminator='\n'); w.writeheader(); w.writerows(out)
print('inscriptions with differences',dict(insc),'diffs',len(out)); print(kinds)
pairs=collections.Counter((d['ours_1979'],d['coded_1995'][:3]) for d in out if d['kind']=='sign')
print('most common sign diffs (ours 1979 -> 1995 coded):',pairs.most_common(25))

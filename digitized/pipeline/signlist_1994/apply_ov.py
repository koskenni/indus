import pickle,re,collections
cells=pickle.load(open('cells_lab.pkl','rb')); G=pickle.load(open('grid.pkl','rb'))
rows=collections.defaultdict(list)
for c in cells: rows[(c['page'],c['row'])].append(c)
def parse(tok):
    m=re.match(r'^(\d+\*?)([a-z]+|_)$',tok); s=m.group(1)
    k=int(s[:-1])+386 if s.endswith('*') else int(s); return k,m.group(2)
errs=0
for line in open('overrides.txt'):
    line=line.split('#')[0].strip()
    if not line: continue
    parts=[x.strip() for x in line.split('|')]
    head,toks=parts[0].split(':'); p,r=map(int,head.split()); toks=toks.split()
    rc=sorted(rows[(p,r)],key=lambda c:c['cx'])
    base=dict(rc[0]) if rc else None
    for opt in parts[1:]:
        key,val=opt.split('=')
        for v in val.split(','):
            if key=='del':
                x=float(v); j=min(range(len(rc)),key=lambda j:abs(rc[j]['cx']-x)); rc.pop(j)
            elif key=='add':
                x=rc[0]['cx']-G[p][1] if v=='first' else float(v)
                n=dict(base); n.update(cx=x,ref=(int(x-50),int(x+50)),added=True); rc.append(n)
    rc.sort(key=lambda c:c['cx'])
    # drop near-duplicates while too many
    while len(rc)>len(toks):
        d=[(rc[j+1]['cx']-rc[j]['cx'],j) for j in range(len(rc)-1)]; g,j=min(d)
        if g>130: break
        rc.pop(j+1 if not rc[j+1].get('added') else j)
    if len(rc)!=len(toks):
        print('MISMATCH',p,r,len(rc),len(toks),[int(c['cx']) for c in rc]); errs+=1; continue
    for c,t in zip(rc,toks):
        k,l=parse(t); c['sign']=k; c['let']=l; c['ok']=True; c['manual']=True
    rows[(p,r)]=rc
out=[c for key in sorted(rows) for c in sorted(rows[key],key=lambda c:c['cx'])]
pickle.dump(out,open('cells_final.pkl','wb'))
print('cells',len(out),'errors',errs)

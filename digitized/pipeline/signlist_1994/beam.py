import pickle,collections,string
exec(open('cmap.py').read())
G=pickle.load(open('groups.pkl','rb')); C=pickle.load(open('cells.pkl','rb'))
LET=list(string.ascii_lowercase)+[c+c for c in string.ascii_lowercase]
def comp(chs,s):
    if len(chs)!=len(s): return False
    return all(c=='?' or t in c for c,t in zip(chs,s))
gb=collections.defaultdict(list)
for g in G: gb[(g['page'],g['row'])].append(g)
cells=[]
for p in range(1,10):
    for ri,r in enumerate(C[p]['rows']):
        for a,b in r['refs']:
            cx=(a+b)/2
            near=[g for g in gb[(p,ri)] if -15<=g['y0']-r['y0']<=45]
            cells.append(dict(page=p,row=ri,cx=cx,ref=(a,b),y0=r['y0'],y1=r['y1'],
                lets=[g for g in near if cx-135<=g['x1']<=cx-40],
                nums=[g for g in near if cx-480<=g['x0']<=cx+40]))
def numstr(k): return str(k) if k<=386 else str(k-386)+'*'
def emit(c,k,j,new):
    s=0
    if j>=0:
        if any(comp(g['chs'],LET[j]) for g in c['lets']): s+=2
        elif any(len(g['chs'])==1 and g['chs'][0] not in ('?','|1li') for g in c['lets']): s-=3
        elif c['lets']: s-=1
        else: s-=1
    if new:
        if any(comp(g['chs'],numstr(k)) for g in c['nums']): s+=3
        else: s-=2
        if j==-1 and any(comp(g['chs'],'a') for g in c['lets']): s-=1
    return s
beam={(0,-1):(0.0,None)}  # state->(score,backptr)
hist=[]
for i,c in enumerate(cells):
    nb={}
    for (k,j),(sc,_) in beam.items():
        opts=[]
        if j>=0 and j+1<len(LET): opts.append(((k,j+1),False))
        if k<398: opts+= [((k+1,0),True),((k+1,-1),True)]
        for (st,new) in opts:
            v=sc+emit(c,st[0],st[1],new)
            if j==0 and new: v-=1   # sign with only an 'a'
            if st not in nb or v>nb[st][0]: nb[st]=(v,(k,j))
    beam=dict(sorted(nb.items(),key=lambda t:-t[1][0])[:300])
    hist.append(beam)
# backtrack
st=max(beam,key=lambda s:beam[s][0]); path=[]
for i in range(len(cells)-1,-1,-1):
    path.append(st); st=hist[i][st][1]
path=path[::-1]
for c,(k,j) in zip(cells,path): c['sign']=k; c['let']=LET[j] if j>=0 else '_'
print('final',path[-1],'score',max(v[0] for v in beam.values()))
# report weak cells
bad=[]
for c in cells:
    k=c['sign']; j=LET.index(c['let']) if c['let']!='_' else -1
    first= c['let'] in ('a','_')
    okl= j<0 or any(comp(g['chs'],c['let']) for g in c['lets'])
    okn= (not first) or any(comp(g['chs'],numstr(k)) for g in c['nums'])
    c['ok']=okl and okn
    if not c['ok']: bad.append(c)
print('cells',len(cells),'weak',len(bad))
for c in bad[:60]: print(c['page'],c['row'],int(c['cx']),numstr(c['sign']),c['let'],[''.join(x if len(x)==1 else '['+x+']' for x in g['chs']) for g in c['lets']])
pickle.dump(cells,open('cells_lab.pkl','wb'))

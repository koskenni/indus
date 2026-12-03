import pickle,collections,string
exec(open('cmap.py').read())
comps=pickle.load(open('lcomps_named.pkl','rb')); C=pickle.load(open('cells.pkl','rb'))
for c in comps: c['ch']=c['name']
comps=[c for c in comps if c['ch']!=J]
# group per row
groups=[]
byrow=collections.defaultdict(list)
for c in comps: byrow[(c['page'],c['row'])].append(c)
for key in sorted(byrow):
    cs=sorted(byrow[key],key=lambda c:c['x'])
    rings=[c for c in cs if c['ch']=='O']
    cs=[c for c in cs if c['ch']!='O']
    gs=[]
    for c in cs:
        if gs and c['x']-(gs[-1][-1]['x']+gs[-1][-1]['w'])<22 and abs((c['y']+c['h'])-(gs[-1][-1]['y']+gs[-1][-1]['h']))<20: gs[-1].append(c)
        else: gs.append([c])
    for g in gs:
        x0=min(c['x'] for c in g); x1=max(c['x']+c['w'] for c in g); y0=min(c['y'] for c in g); y1=max(c['y']+c['h'] for c in g)
        circ=any(r['x']-10<=x0 and x1<=r['x']+r['w']+10 and r['y']-10<=y0 and y1<=r['y']+r['h']+10 for r in rings)
        groups.append(dict(page=key[0],row=key[1],x0=x0,x1=x1,y0=y0,y1=y1,chs=[c['ch'] for c in g],circ=circ))
    # ring with no letter inside -> maybe letter merged with ring; record as circled unknown
    for r in rings:
        if not any(r['x']-10<=g['x0'] and g['x1']<=r['x']+r['w']+10 and g['page']==key[0] and g['row']==key[1] for g in groups):
            groups.append(dict(page=key[0],row=key[1],x0=r['x'],x1=r['x']+r['w'],y0=r['y'],y1=r['y']+r['h'],chs=['?'],circ=True))
groups.sort(key=lambda g:(g['page'],g['row'],g['x0']))
LET=list(string.ascii_lowercase)+[c+c for c in string.ascii_lowercase]
def comp(chs,s):
    if len(chs)!=len(s): return False
    return all(c=='?' or t in c for c,t in zip(chs,s))
k=0; L=0; out=[]; log=[]
for g in groups:
    nxt=LET[L] if L<len(LET) else None
    num=str(k+1)
    if k>=386: num=str(k+1-386)+'*'
    if comp(g['chs'],num) or (k>=386 and comp(g['chs'],num[:-1]) ):
        k+=1; L=0; g['lab']=('num',k); out.append(g); continue
    if nxt and comp(g['chs'],nxt) and k>0:
        g['lab']=('let',k,nxt); L+=1; out.append(g); continue
    # allow skipping letter? log
    g['lab']=None; log.append((g['page'],g['row'],g['x0'],''.join(x if len(x)==1 else '['+x+']' for x in g['chs']),'expect',num,nxt))
print('signs reached',k)
for l in log[:80]: print(l)
print(len(log))
pickle.dump(groups,open('groups.pkl','wb'))

import sys; sys.path.insert(0,'/home/koskenni/ai/indus/work/work')
import os; os.chdir('/home/koskenni/ai/indus/work/work')
from common import *
import pickle,json,csv,collections,difflib
exec(open('review.py').read().split("items=[]")[0])   # loaders + crop(), crow, ctok
C='/home/koskenni/ai/indus/work/concord/'; O='/home/koskenni/ai/indus/work/xreview/'
E,ours=pickle.load(open(C+'data.pkl','rb')); match,cnt=pickle.load(open(C+'match.pkl','rb'))
OK=set()
for x,c in cnt.items():
    t=sum(c.values())
    for y,n in c.items():
        if n>=2 and n/t>=0.05: OK.add((x,y))
MAJ={k:c.most_common(1)[0][0] for k,c in cnt.items()}
rev=collections.defaultdict(collections.Counter)
for x,c in cnt.items():
    for y,n in c.items(): rev[y][x]+=n
REV={y:c.most_common(1)[0][0] for y,c in rev.items()}
Oo={o['id']:o for v in ours.values() for o in v}
R={r['inscription']:r for r in csv.DictReader(open('/home/koskenni/ai/indus/digitized/corpus_inscriptions.tsv'),delimiter='\t')}
X=collections.defaultdict(list)
for r in csv.DictReader(open(C+'crosscheck_1995.tsv'),delimiter='\t'): X[r['inscription']].append(r)
def lab(im,text):
    h=34; top=np.full((h,im.shape[1]),255,np.uint8)
    cv2.putText(top,text,(6,24),cv2.FONT_HERSHEY_SIMPLEX,0.6,90,1,cv2.LINE_AA)
    return np.vstack([top,im])
items=[]
for n in sorted(X,key=lambda s:(int(''.join(c for c in s if c.isdigit())),s)):
    sc,k,mode,how=match[n]; o=Oo[n]; e=E[k]; r=R[n]
    a=o['flat']; ma=[MAJ.get(x,-1) for x in a]
    def diff(L):
        blines=[l[::-1] for l in L]; b=[s for l in blines for s in l]; bn=[s[0] for s in b]
        ha=set(); hb=set()
        for op,i1,i2,j1,j2 in difflib.SequenceMatcher(None,ma,bn,autojunk=False).get_opcodes():
            if op=='equal': continue
            if op=='replace' and i2-i1==j2-j1:
                for i,j in zip(range(i1,i2),range(j1,j2)):
                    if (a[i],bn[j]) not in OK: ha.add(i); hb.add(j)
            else: ha.update(range(i1,i2)); hb.update(range(j1,j2))
        return (len(ha)+len(hb),[len(l) for l in blines]!=[len(g) for g in o['segs']]),blines,ha,hb
    _,blines,ha,hb=min(diff(e['lines']),diff(e['lines'][::-1]),key=lambda t:t[0])
    # our tokens with '/', highlight index mapping flat->token
    T=r['text'].split(); ours_t=[]; fi=0
    for t in T:
        if t=='/': ours_t.append(['/',0,'']); continue
        ours_t.append([t,1 if fi in ha else 0,f"{MAJ[t.rstrip('*')]:03d}" if t.rstrip('*') in MAJ else '?']); fi+=1
    b_t=[]; j=0
    for li,l in enumerate(blines):
        if li: b_t.append(['/',0,''])
        for s in l:
            b_t.append([f'{s[0]:03d}{s[1]}',1 if j in hb else 0,str(REV.get(s[0],'?'))]); j+=1
    kinds=sorted({x['kind'] for x in X[n]})
    img=None
    if n in crow:
        xs=[(t['pdf_page'],t['column']-1,t['y'],t['x_left'],t['x_right']) for t in ctok.get(n,[])]
        im=lab(crop(crow[n],xs,'corpus'),f'CORPUS  p.{crow[n][0][0]}')
        cv2.imwrite(O+f'scans/{n}.png',im,[cv2.IMWRITE_PNG_COMPRESSION,9]); img=f'scans/{n}.png'
    else: print('no scan',n,r['pdf_page'])
    items.append(dict(n=n,how=how,score=round(sc,2),e95=e['key'],kinds=kinds,
        code=f"{r['type_code']} {r['lines_code'] or '_'} {r['icon_code']}",text=r['text'],ours=ours_t,c95=b_t,
        page=crow[n][0][0] if n in crow else r['pdf_page'],img=img))
json.dump(items,open(O+'items.json','w'))
print(len(items),collections.Counter(i['how'] for i in items),collections.Counter(k for i in items for k in i['kinds']))

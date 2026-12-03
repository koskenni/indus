import json,pickle,cv2,numpy as np,collections
meta=json.load(open('glyphs/index.json')); C=pickle.load(open('cells.pkl','rb'))
imgs={}
def ring_at(p,r,cx):
    if p not in imgs: imgs[p]=cv2.imread(f'norm{p}.png',0)
    n=imgs[p]; y0=C[p]['rows'][r]['y0']
    xa=int(max(0,cx-175)); xb=int(cx-15)
    sub=(n[max(0,y0-15):y0+95,xa:xb]<150).astype(np.uint8)
    nc,lab,st,_=cv2.connectedComponentsWithStats(sub)
    best=0
    for k in range(1,nc):
        x,y,w,h,a=st[k]
        if 36<=w<=85 and 36<=h<=85 and 0.7<=w/h<=1.45 and a/(w*h)<0.45:
            # ring: centre region mostly not this component
            m=(lab[y:y+h,x:x+w]==k)
            inner=m[h//4:3*h//4,w//4:3*w//4]
            if inner.mean()<0.35: best=max(best,1)
    return best
for m in meta: m['circled']=bool(ring_at(m['page'],m['row'],m['cx']))
cs=collections.Counter(m['sign'] for m in meta if m['circled'])
multi=sorted(set(m['sign'] for m in meta if m['let']!='_'))
print('circled cells',sum(m['circled'] for m in meta),'multi',len(multi),'one',sum(1 for s in multi if cs[s]==1),'none',[s for s in multi if cs[s]==0][:80],'more',[s for s in multi if cs[s]>1])
json.dump(meta,open('glyphs/index.json','w'))

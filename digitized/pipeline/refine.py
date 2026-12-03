import sys; sys.path.insert(0,'/tmp/claude-1000/-home-koskenni-ai-indus/9b5180f3-e622-40d5-aabe-c02d518af172/scratchpad/work')
from g2 import *
from multiprocessing import Pool
F0=pickle.load(open(S+'/work/g_results.pkl','rb'))
R2=2; PAD=12; TOL=2.0
def ds2(img):
    h,w=img.shape
    s=cv2.resize(img.astype(np.float32),(max(1,(w+1)//2),max(1,(h+1)//2)),interpolation=cv2.INTER_AREA)
    return (s>0.2).astype(np.uint8)
def dtpad(b):
    P=np.zeros((b.shape[0]+2*PAD,b.shape[1]+2*PAD),np.uint8); P[PAD:-PAD,PAD:-PAD]=b
    return cv2.distanceTransform((1-P).astype(np.uint8),cv2.DIST_L2,3)
TD=[]
for t in T:
    b=ds2(t['img']); ys,xs=np.nonzero(b)
    TD.append(dict(b=b,dt=dtpad(b),ys=ys,xs=xs,top=t['top']/2.0,gap=0))
for i,t in enumerate(T):
    col=t['img'].sum(0)>0; runs=[0];r=0
    for v in col:
        if not v: r+=1
        else:
            if r: runs.append(r)
            r=0
    TD[i]['gap']=max(runs)
def fine(sb,sdt,stop,k):
    """sb: seg binary (ds2), sdt padded DT, stop: seg top rel ytop (ds2 units). returns unmatched px count"""
    td=TD[k]; best=1e9
    oy=int(round(td['top']-stop))  # template top relative to seg top
    for dy in range(oy-3,oy+4):
        for dx in range(-3,4):
            ty=td['ys']+dy+PAD; tx=td['xs']+dx+PAD
            ok=(ty>=0)&(ty<sdt.shape[0])&(tx>=0)&(tx<sdt.shape[1])
            u1=(~ok).sum()+(sdt[ty[ok],tx[ok]]>TOL).sum()
            if u1>=best: continue
            sy,sx=np.nonzero(sb); sy=sy-dy+PAD; sx=sx-dx+PAD
            ok2=(sy>=0)&(sy<td['dt'].shape[0])&(sx>=0)&(sx<td['dt'].shape[1])
            u2=(~ok2).sum()+(td['dt'][sy[ok2],sx[ok2]]>TOL).sum()
            best=min(best,u1+u2)
    return int(best)
def coarse_top(vec,w,top,h,K=12):
    v=vec.ravel(); vn=(v**2).sum()
    ok=np.where((np.abs(TW-w)<=np.maximum(20,0.25*np.maximum(TW,w)))&(np.abs(TT-top)<=26)&(np.abs(TH-h)<=30))[0]
    if len(ok)==0: return []
    d=np.min([(TN[ok]+vn-2*M[ok]@v)/(TN[ok]+vn+1e-6) for M in TVs],0)+0.3*np.abs(TW[ok]-w)/np.maximum(TW[ok],w)
    o=np.argsort(d)[:K]
    return [(float(d[i]),int(ok[i])) for i in o]
def evaluate(lab,st,ids,yt):
    img,bb=render(lab,st,ids)
    top=bb[1]-yt; w=bb[2]-bb[0]; h=bb[3]-bb[1]
    cand=coarse_top(canvas(img,top),w,top,h)
    if hatchlike(st,ids):
        d2,k2=match_hatch(canvas(img,top),w); cand=cand+[(d2,k2)]
    sb=ds2(img); sdt=dtpad(sb); stop=top/2.0
    res=[]
    for d,k in cand:
        if d>0.6: continue
        res.append((fine(sb,sdt,stop,k),d,k))
    if not res: 
        return dict(x0=bb[0],x1=bb[2],y0=bb[1],y1=bb[3],d=cand[0][0] if cand else 9.0,t=cand[0][1] if cand else -1,fs=-1,ink=int(sb.sum()),ids=ids)
    res.sort(key=lambda r:(r[0],r[1]))
    f,d,k=res[0]
    return dict(x0=bb[0],x1=bb[2],y0=bb[1],y1=bb[3],d=d,t=k,fs=f,ink=int(sb.sum()),ids=ids,alts=res[:4])
def seg_ids(st,s,yt):
    m=(st[:,0]>=s['x0'])&(st[:,0]+st[:,2]<=s['x1'])&(st[:,1]>=s['y0'])&(st[:,1]+st[:,3]<=s['y1'])&(st[:,4]>=12)
    return list(np.where(m)[0])
def job(p):
    a,lab,st=load(p)
    out={}
    for key,(segs,ul,left) in F0.items():
        if key[0]!=p: continue
        yt=key[2]
        S2=[]
        for s in segs:
            if s['d']>=5 or s['x1']<160:
                S2.append(dict(s,fs=-1,ids=[],keep=False)); continue
            ids=seg_ids(st,s,yt)
            if not ids: S2.append(dict(s,fs=-1,ids=[],keep=False)); continue
            e=evaluate(lab,st,ids,yt); e['keep']=True; S2.append(e)
        # merge adjacent kept segments with small gaps if a template explains both better
        kept=sorted([s for s in S2 if s['keep']],key=lambda s:s['x0'])
        i=0
        while i<len(kept)-1:
            A,B=kept[i],kept[i+1]; g=B['x0']-A['x1']
            if g<=36 and A['fs']>=0 and B['fs']>=0:
                M=evaluate(lab,st,A['ids']+B['ids'],yt)
                tg=TD[M['t']]['gap'] if M['t']>=0 else 0
                if M['fs']>=0 and M['fs']<=A['fs']+B['fs']+10 and abs(tg-g)<=7:
                    M['keep']=True; M['merged']=True; kept[i:i+2]=[M]; continue
            i+=1
        out[key]=(kept,ul,left)
    return out
if __name__=='__main__':
    pages=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else list(range(22,79))
    with Pool(8) as pool: res=pool.map(job,pages)
    F={}
    for r in res: F.update(r)
    pickle.dump(F,open(S+f"/work/g_refined{'_test' if len(sys.argv)>1 else ''}.pkl",'wb'))
    print('rows',len(F))

import pickle,cv2,numpy as np,collections,json
cells=pickle.load(open('cells_final.pkl','rb')); C=pickle.load(open('cells.pkl','rb'))
comps=pickle.load(open('lcomps_named.pkl','rb'))
rings=collections.defaultdict(list)
for c in comps:
    if c['name']=='O': rings[(c['page'],c['row'])].append(c)
def ns(k): return f'{k:03d}' if k<=386 else f'{k-386}x'
# cells where a circled label survived into the crop (checked by eye 2026-12-03); erasing elsewhere hit the sign itself
LABEL_LEFT={'039a','043a','101g','105f','236b','324b','382a'}
byrow=collections.defaultdict(list)
for c in cells: byrow[(c['page'],c['row'])].append(c)
imgs={}; meta=[]
for (p,r),rc in sorted(byrow.items()):
    if p not in imgs:
        im=cv2.imread(f'norm{p}.png',0); H=im.shape[0]
        colmed=np.median(im[H//5:H*4//5],axis=0); im[:,colmed<170]=255
        imgs[p]=im
    n=imgs[p]; R=C[p]['rows'][r]; y0,y1=R['y0'],R['y1']
    rc=sorted(rc,key=lambda c:c['cx'])
    for j,c in enumerate(rc):
        cx=c['cx']
        xl=int((rc[j-1]['cx']+cx)/2) if j>0 else int(cx-130)
        xr=int((rc[j+1]['cx']+cx)/2) if j+1<len(rc) else int(cx+130)
        xl=max(xl,int(cx-135)); xr=min(xr,int(cx+135))
        ya=y0+6; yb=y1-52
        sub=n[ya:yb,xl:xr].copy()
        lo_=np.percentile(sub,0.5); pap=np.percentile(sub,60)
        if pap-lo_>20 and lo_>60:   # faded: stretch
            sub=np.clip((sub.astype(float)-lo_)/(pap-lo_)*235,0,255).astype(np.uint8)
        # erase circled variant letters in the label corner
        zone=sub[0:110,0:max(1,int(cx-xl-5))]
        if zone.shape[1]>40 and f"{ns(c['sign'])}{c['let'] if c['let']!='_' else ''}" in LABEL_LEFT:
            cs=cv2.HoughCircles(cv2.GaussianBlur(zone,(5,5),1),cv2.HOUGH_GRADIENT,dp=1,minDist=40,param1=120,param2=22,minRadius=17,maxRadius=34)
            if cs is not None:
                for (a,b,rr) in cs[0][:1]:
                    cv2.circle(sub,(int(a),int(b)),int(rr),255,9)
                    cv2.rectangle(sub,(int(a-rr*.7),int(b-rr*.7)),(int(a+rr*.7),int(b+rr*.7)),255,-1)
        ink=(sub<150).astype(np.uint8)
        nc,lab,st,cen=cv2.connectedComponentsWithStats(ink,connectivity=8)
        keep=np.zeros_like(ink)
        W=xr-xl
        for k in range(1,nc):
            x,y,w,h,a=st[k]
            if a<12: continue
            ccx=xl+x+w/2
            big = h>=45 or w>=45
            # label marks: small marks in the top band, left of centre
            if h<=80 and w<=90 and y+h<85 and (xl+x+w)<cx-8 and x<W*0.45: continue   # variant label / circle
            if w>120 and h<14: continue                                  # rule fragment
            if y<4 and h<20 and w>40: continue
            if not big and abs(ccx-cx)>110: continue
            keep[lab==k]=1
        if keep.sum()==0: continue
        ys,xs=np.where(keep)
        # drop isolated far fragments: keep within the main body's extent + margin
        bx0,bx1,by0,by1=xs.min(),xs.max(),ys.min(),ys.max()
        m=cv2.dilate(keep,np.ones((7,7),np.uint8))
        out=np.where(m>0,sub,255).astype(np.uint8)[max(0,by0-8):by1+9,max(0,bx0-8):bx1+9]
        circ=any(g['x']+g['w']<cx-10 and g['x']>cx-170 and g['y']<y0+80 for g in rings[(p,r)])
        name=f"{ns(c['sign'])}{c['let'] if c['let']!='_' else ''}"
        cv2.imwrite(f'glyphs/{name}.png',out)
        meta.append(dict(sign=c['sign'],let=c['let'],file=f'{name}.png',page=p,row=r,cx=int(cx),circled=bool(circ),w=int(out.shape[1]),h=int(out.shape[0])))
json.dump(meta,open('glyphs/index.json','w'))
print(len(meta),'circled',sum(m['circled'] for m in meta))
cs=collections.Counter(m['sign'] for m in meta if m['circled'])
multi=collections.Counter(m['sign'] for m in meta if m['let']!='_')
print('multi-variant signs',len(multi),'with exactly one circle',sum(1 for s in multi if cs[s]==1),'none',sum(1 for s in multi if cs[s]==0),'more',sum(1 for s in multi if cs[s]>1))

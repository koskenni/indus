import pickle,cv2,numpy as np,collections,json,os
CT={}
def captop(n,y0,y1):
    import cv2,numpy as np,collections
    k=(id(n),y1)
    if k in CT: return CT[k]
    z=y1-130; st=(n[z:y1]<150).astype(np.uint8)
    nc,lab,S,_=cv2.connectedComponentsWithStats(st,8)
    tops=[S[i,1] for i in range(1,nc) if 14<=S[i,3]<=45 and S[i,2]<=45 and S[i,4]>=25 and S[i,1]>=55]
    if len(tops)<6: CT[k]=y1-52; return CT[k]
    c=collections.Counter(t//6 for t in tops)
    cand=[b for b in c if c[b]+c[b-1]+c[b+1]>=4]
    if not cand: CT[k]=y1-52; return CT[k]
    m=max(cand); band=[t for t in tops if m-2<=t//6<=m+1]
    CT[k]=z+min(band); return CT[k]
# hand-edited or hand-recut glyphs (see ../gedit/applied_*): never overwritten
PROTECT=set(open('protected.txt').read().split()) if os.path.exists('protected.txt') else set()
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
        ya=y0+2; yb=y1-4; ct=min(captop(n,y0,y1),y1-52)-ya-2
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
        rr=(n[ya:yb,max(0,xl-400):xr+400]<150).mean(axis=1); band=np.r_[0:min(28,len(rr)),max(0,len(rr)-28):len(rr)]; sub[band[rr[band]>0.6]]=255
        ink=(sub<150).astype(np.uint8)
        nc,lab,st,cen=cv2.connectedComponentsWithStats(ink,connectivity=8)
        keep=np.zeros_like(ink)
        W=xr-xl
        # dotted lines above/below a sign mark its vertical place in the text line: keep them.
        # a dotted row = at least 3 short flat dashes at the same height
        dash=[k for k in range(1,nc) if st[k][3]<=6 and 2<=st[k][2]<=45 and st[k][4]>=3 and 15<=st[k][1]<=sub.shape[0]-20]  # not ruled-line remnants at the edges
        dotted=set()
        for k in dash:
            row=[j for j in dash if abs(st[j][1]-st[k][1])<=4]
            if len(row)>=3: dotted.update(row)
        for k in range(1,nc):
            x,y,w,h,a=st[k]
            if k in dotted: keep[lab==k]=1; continue
            if a<12: continue
            ccx=xl+x+w/2
            big = h>=45 or w>=45
            # label marks: small marks in the top band, left of centre
            if h<=80 and w<=90 and y+h<85 and (xl+x+w)<cx-8 and x<W*0.45: continue   # variant label / circle
            if w>120 and h<14: continue                                  # rule fragment
            if y<4 and h<20 and w>40: continue
            if not big and abs(ccx-cx)>110: continue
            if y>=ct and h<50 and not big: continue
            if h<=4 and a<45: continue
            if h<=14 and w>=2*h and (y<30 or y+h>sub.shape[0]-30): continue
            keep[lab==k]=1
        if keep.sum()==0: continue
        bigb=[st[k][1]+st[k][3] for k in range(1,nc) if keep[lab==k].any() and (st[k][3]>=45 or st[k][2]>=45)]
        if bigb:
            bb=max(bigb)
            for k in range(1,nc):
                x,y,w,h,a=st[k]
                if y>bb-2 and y>sub.shape[0]-75 and k not in dotted and h<45 and w<45: keep[lab==k]=0
        ys,xs=np.where(keep)
        # drop isolated far fragments: keep within the main body's extent + margin
        bx0,bx1,by0,by1=xs.min(),xs.max(),ys.min(),ys.max()
        m=cv2.dilate(keep,np.ones((7,7),np.uint8))
        out=np.where(m>0,sub,255).astype(np.uint8)[max(0,by0-8):by1+9,max(0,bx0-8):bx1+9]
        circ=any(g['x']+g['w']<cx-10 and g['x']>cx-170 and g['y']<y0+80 for g in rings[(p,r)])
        name=f"{ns(c['sign'])}{c['let'] if c['let']!='_' else ''}"
        if name not in PROTECT: cv2.imwrite(f'glyphs/{name}.png',out)
        out=cv2.imread(f'glyphs/{name}.png',0)
        meta.append(dict(sign=c['sign'],let=c['let'],file=f'{name}.png',page=p,row=r,cx=int(cx),circled=bool(circ),w=int(out.shape[1]),h=int(out.shape[0])))

json.dump(meta,open('glyphs/index.json','w'))
print(len(meta),'glyphs;',len(PROTECT),'protected')

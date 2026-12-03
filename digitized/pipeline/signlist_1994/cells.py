import numpy as np, cv2, pickle
R=pickle.load(open('rows.pkl','rb'))
P=262
res={}
for i in range(1,10):
    n=cv2.imread(f'norm{i}.png',0); H,W=n.shape
    ys=[r[0] for r in R[i]['rules'] if r[2]-r[1]>1500]
    # drop header/edge rules: keep the longest run with gaps that are ~k*P
    best=[]
    for s0 in range(len(ys)):
        ch=[ys[s0]]
        for y in ys[s0+1:]:
            d=y-ch[-1]; k=round(d/P)
            if k>=1 and abs(d-k*P)<35:
                for j in range(1,k): ch.append(ch[-1]+P)
                ch.append(y)
            elif d<200: continue
            else: break
        if len(ch)>len(best): best=ch
    chain=best
    hp=cv2.morphologyEx((n<140).astype(np.uint8),cv2.MORPH_OPEN,np.ones((1,80),np.uint8)).sum(1)
    def refine(y):
        lo,hi=max(0,y-30),min(H,y+30); k=int(np.argmax(hp[lo:hi])); return lo+k if hp[lo+k]>300 else y
    while chain[-1]+P<H-150:
        y=refine(chain[-1]+P)
        if (n[y-180:y-10,300:W-300]<140).mean()<0.004: break
        chain.append(y)
    while chain[0]-P>150:
        y=refine(chain[0]-P)
        if (n[y-180:y-10,300:W-300]<140).mean()<0.004: break
        chain.insert(0,y)
    bands=[(chain[0]-P,chain[0])]+list(zip(chain,chain[1:]))+[(chain[-1],min(H-1,chain[-1]+P))]
    ink=(n<140).astype(np.uint8)
    # remove rules
    hl=cv2.morphologyEx(ink,cv2.MORPH_OPEN,np.ones((1,120),np.uint8)); hl=cv2.dilate(hl,np.ones((5,1),np.uint8))
    ink2=ink&(1-hl)
    inkr=((n<175).astype(np.uint8))&(1-hl)
    rows=[]
    ext=[(r[1],r[2]) for r in R[i]['rules'] if r[2]-r[1]>3000]
    XL=int(np.median([e[0] for e in ext]))-40; XR=int(np.median([e[1] for e in ext]))+40
    hlw=cv2.morphologyEx(ink,cv2.MORPH_OPEN,np.ones((1,60),np.uint8))
    def ruley(y,x0,x1):
        lo=max(0,y-45); col=hlw[lo:y+45,x0:x1].sum(1)
        return lo+int(np.argmax(col)) if col.max()>40 else None
    for (y0,y1) in bands:
        xs=list(range(XL,XR,250)); ry=[]
        for x in xs:
            v=ruley(y1,x,min(x+250,XR)); ry.append(v)
        good=[(x+125,v) for x,v in zip(xs,ry) if v is not None]
        if len(good)>=5:
            gx,gy=zip(*good); fit=np.polyfit(gx,gy,1); rl=lambda x: int(np.polyval(fit,x))
        else: rl=None
        lo=y1-130; zone=inkr[lo:y1+80]
        nc,lab,st,cen=cv2.connectedComponentsWithStats(zone)
        if rl is None:
            bots=[lo+st[k,1]+st[k,3] for k in range(1,nc) if 10<=st[k,3]<=40 and st[k,2]<90 and st[k,4]>=15]
            if not bots: continue
            hist=np.bincount(np.array(bots)-lo); sm=np.convolve(hist,np.ones(15),'same'); yb=lo+int(np.argmax(sm))
            rl=(lambda yb: (lambda x: yb+12))(yb)
        comps=[]
        for k in range(1,nc):
            x,y,w,h,a=st[k]
            if a<8 or h>50 or w>90 or x<XL or x+w>XR: continue
            bot=lo+y+h; r_=rl(x+w/2)
            if 0<=r_-bot<=45 and h<=34 and (h>=10 or (w>=6 and h<=4 and w>=2*h)): comps.append((x,x+w,lo+y,h,r_-bot))
        def mode_of(ds):
            hist=np.bincount(ds,minlength=50); sm=np.convolve(hist,np.ones(5),'same'); return int(np.argmax(sm))
        keep=[]
        for c in comps:
            ds=[d[4] for d in comps if d[3]>=14 and abs(d[0]-c[0])<500]
            if len(ds)<4: ds=[d[4] for d in comps if d[3]>=14 and abs(d[0]-c[0])<1000]
            if not ds: continue
            md=mode_of(ds)
            if (c[3]>=10 and abs(c[4]-md)<=7) or (c[3]<10 and md+4<=c[4]<=md+20): keep.append(c)
        comps=keep
        comps=[c[:4] for c in comps]
        comps.sort()
        refs=[]
        for c in comps:
            if refs and c[0]-refs[-1][1]<32: refs[-1][1]=max(refs[-1][1],c[1]); refs[-1][2]+=1; refs[-1][3].append(c)
            else: refs.append([c[0],c[1],1,[c]])
        # split over-wide clusters at the largest internal gap
        out=[]
        for r in refs:
            if r[1]-r[0]<=40 or r[2]<2: continue
            cs=sorted(r[3]); 
            while cs and cs[-1][1]-cs[0][0]>185 and len(cs)>2:
                gaps=[(cs[j+1][0]-max(cc[1] for cc in cs[:j+1]),j) for j in range(len(cs)-1)]
                g,j=max(gaps)
                if g<14: break
                out.append([cs[0][0],max(cc[1] for cc in cs[:j+1]),j+1]); cs=cs[j+1:]
            if cs: out.append([cs[0][0],max(cc[1] for cc in cs),len(cs)])
        refs=[o for o in out if o[1]-o[0]>25]
        gz=ink2[max(0,y0-20):y1-30]
        ncg,lg,sg,_=cv2.connectedComponentsWithStats(gz)
        gl=[(sg[k,0],sg[k,0]+sg[k,2]) for k in range(1,ncg) if (sg[k,3]>=28 and sg[k,1]+sg[k,3]<(y1-30-max(0,y0-20))-8) or sg[k,3]>=45]
        refs=[r for r in refs if any(a<r[1]+20 and b>r[0]-20 for a,b in gl)]
        # glyph groups without a caption -> add a cell
        big=sorted((sg[k,0],sg[k,0]+sg[k,2]) for k in range(1,ncg) if sg[k,3]>=60 and sg[k,1]>15)
        grp=[]
        for a,b in big:
            if grp and a-grp[-1][1]<35: grp[-1][1]=max(grp[-1][1],b)
            else: grp.append([a,b])
        for a,b in grp:
            if b-a<40 or a<XL or b>XR: continue
            if not any(a-30<=(r[0]+r[1])/2<=b+30 for r in refs):
                cxg=(a+b)//2; refs.append([cxg-40,cxg+40,0])
        refs.sort()
        if not refs or (len(good)<5 and len(refs)<2): continue
        rows.append(dict(y0=y0,y1=y1,refs=[(a,b) for a,b,_ in refs],rule=[(gx_,gy_) for gx_,gy_ in good]))
    while rows and len(rows[0]['refs'])<=4: rows.pop(0)
    while i!=9 and rows and len(rows[-1]['refs'])<=3: rows.pop()
    if i==1: rows.pop()   # figure caption line on page 1
    if i==2:   # faded first column next to the spine: one cell per row from row 1 on
        for r in rows[1:]:
            if not any((a+b)/2<420 for a,b in r['refs']): r['refs'].insert(0,(170,320))
    res[i]=dict(bands=bands,rows=rows)
    print(i,len(rows),[len(r['refs']) for r in rows])
pickle.dump(res,open('cells.pkl','wb'))

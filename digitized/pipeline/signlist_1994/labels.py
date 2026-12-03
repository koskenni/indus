import numpy as np, cv2, pickle
C=pickle.load(open('cells.pkl','rb'))
comps=[]
for i in range(1,10):
    n=cv2.imread(f'norm{i}.png',0); H,W=n.shape
    ink=(n<140).astype(np.uint8)
    hl=cv2.morphologyEx(ink,cv2.MORPH_OPEN,np.ones((1,120),np.uint8)); hl=cv2.dilate(hl,np.ones((5,1),np.uint8))
    ink&=(1-hl)
    for ri,r in enumerate(C[i]['rows']):
        y0=r['y0']; y1=r['y1']; band=ink[y0-5:y1-70]
        nc,lab,st,cen=cv2.connectedComponentsWithStats(band)
        big=[(st[k,0]-6,st[k,1]-6,st[k,0]+st[k,2]+6,st[k,1]+st[k,3]+6) for k in range(1,nc) if st[k,3]>75 or st[k,2]>80]
        for k in range(1,nc):
            x,y,w,h,a=st[k]
            if a<25 or h<14 or h>75 or w>80 or y>115: continue
            if x<W*0.04 or x+w>W*0.97: continue
            cx,cy=x+w/2,y+h/2
            if any(b[0]<cx<b[2] and b[1]<cy<b[3] for b in big): continue
            comps.append(dict(page=i,row=ri,x=int(x),y=int(y+y0-5),w=int(w),h=int(h),area=int(a),
                              img=(lab[y:y+h,x:x+w]==k).astype(np.uint8)))
print(len(comps))
import collections
print(collections.Counter((c['h']//10*10) for c in comps).most_common())
pickle.dump(comps,open('lcomps.pkl','wb'))

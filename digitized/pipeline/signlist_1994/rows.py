import numpy as np, cv2, pickle
from PIL import Image
out={}
for i in range(1,10):
    a=np.asarray(Image.open(f'/home/koskenni/ai/indus/signs/signs-1995-{i}.tif'))
    if i==4: a=np.ascontiguousarray(a[::-1,::-1])
    bg=cv2.morphologyEx(a,cv2.MORPH_CLOSE,np.ones((41,41),np.uint8))
    bg=cv2.GaussianBlur(bg,(0,0),25)
    n=np.clip(a.astype(float)/np.maximum(bg,1)*255,0,255).astype(np.uint8)
    H,W=a.shape
    ink=(n<150).astype(np.uint8); ink[:, :int(W*.08)]=0; ink[:, int(W*.95):]=0
    hl=cv2.morphologyEx(ink,cv2.MORPH_OPEN,np.ones((1,100),np.uint8))
    small=cv2.resize(hl*255,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA)
    best=None
    for ang in np.arange(-3,3.01,.05):
        M=cv2.getRotationMatrix2D((small.shape[1]/2,small.shape[0]/2),ang,1)
        r=cv2.warpAffine(small,M,small.shape[::-1])
        s=np.var(r.sum(1).astype(float))
        if best is None or s>best[0]: best=(s,ang)
    ang=best[1]
    M=cv2.getRotationMatrix2D((W/2,H/2),ang,1)
    n=cv2.warpAffine(n,M,(W,H),flags=cv2.INTER_LINEAR,borderValue=255)
    # column-wise ink stretch for faded areas near the spine
    inkl=np.percentile(n[H//6:H*5//6],0.5,axis=0).astype(float)
    inkl=cv2.GaussianBlur(inkl.reshape(1,-1),(0,0),60).ravel()
    f=np.clip(215/np.maximum(255-inkl,1),1,3.5)
    n=np.clip(255-(255-n.astype(float))*f[None,:],0,255).astype(np.uint8)
    ink=(n<150).astype(np.uint8)
    hl=cv2.morphologyEx(ink,cv2.MORPH_OPEN,np.ones((1,250),np.uint8))
    hl=cv2.dilate(hl,np.ones((9,1),np.uint8))
    prof=hl.sum(1)
    ys=np.where(prof>W*0.3)[0]
    rules=[]
    for y in ys:
        if rules and y-rules[-1][-1]<=12: rules[-1].append(y)
        else: rules.append([y])
    R=[]
    for r in rules:
        y=int(np.mean(r)); xs=np.where(hl[y])[0]; R.append((y,int(xs.min()),int(xs.max())))
    cv2.imwrite(f'norm{i}.png',n)
    out[i]=dict(angle=float(ang),rules=R)
    print(i,round(ang,2),len(R),[r[0] for r in R],[r[2]-r[1] for r in R])
pickle.dump(out,open('rows.pkl','wb'))

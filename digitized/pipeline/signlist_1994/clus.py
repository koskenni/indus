import numpy as np, cv2, pickle
from sklearn.cluster import KMeans
comps=pickle.load(open('lcomps.pkl','rb'))
def feat(c):
    im=c['img']*255; h,w=im.shape; s=max(h,w)
    pad=np.zeros((s,s),np.uint8); pad[(s-h)//2:(s-h)//2+h,(s-w)//2:(s-w)//2+w]=im
    v=cv2.resize(pad,(24,24),interpolation=cv2.INTER_AREA).astype(float).ravel()/255
    return np.concatenate([v,[c['h']/12,c['w']/12,c['h']/max(c['w'],1)*2]])
X=np.array([feat(c) for c in comps])
km=KMeans(140,n_init=4,random_state=0).fit(X)
for c,l in zip(comps,km.labels_): c['cl']=int(l)
pickle.dump(comps,open('lcomps.pkl','wb'))
# montage: each cluster a row of up to 16 examples, 60x60 each
K=140; rowsper=35
for part in range(4):
    canvas=np.full((rowsper*64,80+16*64),255,np.uint8)
    for j,k in enumerate(range(part*rowsper,min(K,(part+1)*rowsper))):
        ex=[c for c in comps if c['cl']==k]
        cv2.putText(canvas,f'{k}:{len(ex)}',(2,j*64+38),cv2.FONT_HERSHEY_SIMPLEX,.55,0,1)
        idx=np.linspace(0,len(ex)-1,min(16,len(ex))).astype(int) if ex else []
        for q,e in enumerate([ex[t] for t in idx]):
            im=255-e['img']*255; h,w=im.shape; f=min(1,58/max(h,w))
            im=cv2.resize(im,(max(1,int(w*f)),max(1,int(h*f))))
            canvas[j*64+3:j*64+3+im.shape[0],80+q*64:80+q*64+im.shape[1]]=im
    cv2.imwrite(f'prev/clus{part}.png',canvas)

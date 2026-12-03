import pickle,numpy as np,cv2
old=pickle.load(open('lcomps_named.pkl','rb')); new=pickle.load(open('lcomps.pkl','rb'))
def feat(c):
    im=c['img']*255; h,w=im.shape; s=max(h,w)
    pad=np.zeros((s,s),np.uint8); pad[(s-h)//2:(s-h)//2+h,(s-w)//2:(s-w)//2+w]=im
    v=cv2.resize(pad,(24,24),interpolation=cv2.INTER_AREA).astype(float).ravel()/255
    return np.concatenate([v,[c['h']/12,c['w']/12,c['h']/max(c['w'],1)*2]])
key=lambda c:(c['page'],c['x'],c['y'],c['w'],c['h'])
od={key(c):c['name'] for c in old}
X=np.array([feat(c) for c in old]); names=[c['name'] for c in old]; hit=0
for c in new:
    k=key(c)
    if k in od: c['name']=od[k]; hit+=1
    else: c['name']=names[int(np.argmin(((X-feat(c))**2).sum(1)))]
print('reused',hit,'of',len(new)); pickle.dump(new,open('lcomps_named.pkl','wb'))

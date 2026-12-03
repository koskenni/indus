# Build the glyph editor's files from signs95/glyphs: atlas{p}.png, page{p}.jpg, thumbs.png, glyphs.json, index.html
import json,pickle,cv2,numpy as np,os
os.chdir('/home/koskenni/ai/indus/work/signs95'); import sys; sys.path.insert(0,'.'); from recut import BOX
ix=json.load(open('glyphs/index.json')); C=pickle.load(open('cells_final.pkl','rb'))
geo={(c['sign'],c['let']):c for c in C}
F=json.load(open('../browse95/data.json'))['F']
prin={}
for c,n in F.items():
    if c[3].isalpha(): prin.setdefault(int(c[:3]),[]).append((n,c[3].lower()))
prin={k:max(v)[1] for k,v in prin.items()}
def geo_of(f,g):
    if f in BOX: p,x0,y0,x1,y1=BOX[f]; return dict(cx=(x0+x1)//2,y0=y0-40,y1=y1+50)
    return dict(cx=int(g['cx']),y0=int(g['y0']),y1=int(g['y1']))
O='../gedit/'; out=[]; W=2400
for p in range(1,10):
    items=[m for m in ix if m['page']==p]; ims=[cv2.imread('glyphs/'+m['file'],0) for m in items]
    x=y=sh=0; pos=[]
    for im in ims:
        h,w=im.shape
        if x+w>W: x=0; y+=sh+2; sh=0
        pos.append((x,y)); x+=w+2; sh=max(sh,h)
    A=np.full((y+sh,W),255,np.uint8)
    for (x,y),im,m in zip(pos,ims,items):
        h,w=im.shape; A[y:y+h,x:x+w]=im; g=geo[(m['sign'],m['let'])]
        out.append(dict(f=m['file'][:-4],s=m['sign'],v=m['let'],p=p,x=x,y=y,w=w,h=h,**geo_of(m['file'][:-4],g),pr=1 if prin.get(m['sign'])==m['let'] else 0))
    cv2.imwrite(O+f'atlas{p}.png',A,[cv2.IMWRITE_PNG_COMPRESSION,9])
    if not os.path.exists(O+f'page{p}.jpg'):
        N=cv2.resize(cv2.imread(f'norm{p}.png',0),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); cv2.imwrite(O+f'page{p}.jpg',N,[cv2.IMWRITE_JPEG_QUALITY,72])
out.sort(key=lambda d:(d['s'],len(d['v']),d['v']))
S=.4; TW=2000; x=y=sh=0; tiles=[]; At={p:cv2.imread(O+f'atlas{p}.png',0) for p in range(1,10)}
for d in out:
    im=At[d['p']][d['y']:d['y']+d['h'],d['x']:d['x']+d['w']]
    im=cv2.resize(im,(max(1,round(d['w']*S)),max(1,round(d['h']*S))),interpolation=cv2.INTER_AREA); h,w=im.shape
    if x+w>TW: x=0; y+=sh+1; sh=0
    d['t']=[x,y,w,h]; tiles.append((x,y,im)); x+=w+1; sh=max(sh,h)
T=np.full((y+sh,TW),255,np.uint8)
for x,y,im in tiles: T[y:y+im.shape[0],x:x+im.shape[1]]=im
cv2.imwrite(O+'thumbs.png',T,[cv2.IMWRITE_PNG_COMPRESSION,9])
js=json.dumps(out,separators=(',',':'))
open(O+'glyphs.json','w').write(js)
s=open(O+'body.html').read(); a='<script>\nconst G='; assert s.count(a)==1
open(O+'index.html','w').write(s.replace(a,'<script type="application/json" id="gdata">'+js.replace('<','\\u003c')+'</script>\n'+a))
print(len(out))

import json,pickle,collections,cv2,numpy as np
E,ours=pickle.load(open('../concord/data.pkl','rb'))
meta=json.load(open('glyphs/index.json'))
have={(m['sign'],m['let']):m for m in meta}
lets=collections.defaultdict(list)
for m in meta: lets[m['sign']].append(m['let'])
use=collections.Counter((s[0],s[1]) for e in E for l in e['lines'] for s in l)
pref={}
for (k,v),n in use.most_common():
    if v.isalpha() and len(v)==1 and k not in pref: pref[k]=v.lower()
code={}
for (k,v),n in use.items():
    key=f'{k:03d}{v}'
    if v==':' and k<=7: code[key]=None; continue      # class codes, not glyphs
    l=v.lower() if (v.isalpha() and len(v)==1) else None
    if l and (k,l) in have: code[key]=have[(k,l)]['file']; continue
    if (k,'_') in have: code[key]=have[(k,'_')]['file']; continue
    l=pref.get(k,'a')
    code[key]=have[(k,l)]['file'] if (k,l) in have else (have[(k,'a')]['file'] if (k,'a') in have else None)
json.dump(code,open('glyphs/code_map.json','w'),indent=0)
print('codes',len(code),'unmapped',[k for k,v in code.items() if v is None])
# contact sheet of used glyphs
keys=sorted(k for k,v in code.items() if v)
cell=110; cols=20; rows=(len(keys)+cols-1)//cols
sheet=np.full((rows*(cell+22),cols*cell),255,np.uint8)
for i,k in enumerate(keys):
    im=cv2.imread('glyphs/'+code[k],0); h,w=im.shape; f=min((cell-8)/w,(cell-8)/h,1.0)
    im=cv2.resize(im,(max(1,int(w*f)),max(1,int(h*f))),interpolation=cv2.INTER_AREA)
    r,c=divmod(i,cols); y=r*(cell+22); x=c*cell
    sheet[y+2:y+2+im.shape[0],x+4:x+4+im.shape[1]]=im
    cv2.putText(sheet,k,(x+4,y+cell+16),cv2.FONT_HERSHEY_SIMPLEX,.45,0,1)
for part in range(0,rows,7):
    cv2.imwrite(f'prev/sheet{part//7}.png',sheet[part*(cell+22):(part+7)*(cell+22)])
print(rows)

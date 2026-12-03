import json,cv2,numpy as np
code=json.load(open('glyphs/code_map.json'))
S=0.4; H=96; keys=sorted(k for k,v in code.items() if v)
ims={}
for k in keys:
    im=cv2.imread('glyphs/'+code[k],0)
    f=min(S,(H-4)/im.shape[0],(H*1.6)/im.shape[1])
    ims[k]=cv2.resize(im,(max(1,round(im.shape[1]*f)),max(1,round(im.shape[0]*f))),interpolation=cv2.INTER_AREA)
W=2000; x=y=0; pos={}; rows=[]
for k in keys:
    w=ims[k].shape[1]+6
    if x+w>W: x=0; y+=H
    pos[k]=[x,y,w,H]; x+=w
sheet=np.full((y+H,W),255,np.uint8)
for k,(x,y,w,h) in pos.items():
    im=ims[k]; yy=y+(H-im.shape[0])//2
    sheet[yy:yy+im.shape[0],x+3:x+3+im.shape[1]]=im
# transparent PNG: ink as alpha
rgba=np.zeros((*sheet.shape,4),np.uint8); rgba[...,3]=255-sheet
cv2.imwrite('/home/koskenni/ai/indus/work/xreview/glyphs95.png',rgba,[cv2.IMWRITE_PNG_COMPRESSION,9])
json.dump(pos,open('sprite.json','w'))
print(sheet.shape,len(pos))

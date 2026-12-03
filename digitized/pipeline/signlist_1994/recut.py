# Recut glyphs from hand-picked page boxes (page, x0, y0, x1, y1 in norm{p}.png coords).
# Used for cells the automatic grid clipped or mis-assigned (checked 2026-12-03 from the editor's recut marks).
import sys,cv2,numpy as np
BOX={
 '271': (6,2630,4280,2850,4452),   # grid split the box between 271 and 272a
 '272a':(6,3170,4270,3310,4458),
 '312a':(7,3580,5066,3750,5298),   # bottoms of the U were cut
 '312b':(7,3850,5066,3990,5298),
 '312c':(7,4097,5066,4262,5298),
 '315b':(8,3888,972,4132,1112),    # left stroke was cut
 '355c':(8,370,4136,548,4315),     # faint column by the spine: the cell had picked up the number 356
 '366b':(8,370,4925,545,5100),     #   ... and 367
 '370b':(8,368,5185,548,5372),     #   ... and 371
 '373c':(8,3378,5168,3520,5374),   # bottoms were cut
 '373d':(8,3635,5168,3762,5374),
 '373e':(8,3888,5168,4027,5374),
 '373h':(9,1163,643,1292,853),
 '272b':(6,3420,4265,3562,4458),  # cell had picked up 272a's grid
 '272d':(6,3930,4265,4092,4458),  # keep the caption "74" out
 '315a':(8,3645,968,3832,1150),   # cell was shifted onto 315b's label
}
def main():
  out=sys.argv[1:] and sys.argv[1:] or ['glyphs','/home/koskenni/ai/indus/digitized/signlist_1994/glyphs']
  pages={}
  for f,(p,x0,y0,x1,y1) in BOX.items():
      if p not in pages: pages[p]=cv2.imread(f'norm{p}.png',0)
      sub=pages[p][y0:y1,x0:x1].copy()
      lo_=np.percentile(sub,0.5); pap=np.percentile(sub,60)
      if pap-lo_>20 and lo_>60: sub=np.clip((sub.astype(float)-lo_)/(pap-lo_)*235,0,255).astype(np.uint8)
      thr=150 if sub.min()<90 else 175
      ink=(sub<thr).astype(np.uint8)
      nc,lab,st,_=cv2.connectedComponentsWithStats(ink,connectivity=8)
      keep=np.zeros_like(ink)
      for k in range(1,nc):
          if st[k,4]>=12: keep[lab==k]=1
      ys,xs=np.where(keep)
      m=cv2.dilate(keep,np.ones((7,7),np.uint8))
      g=np.where(m>0,sub,255).astype(np.uint8)[max(0,ys.min()-8):ys.max()+9,max(0,xs.min()-8):xs.max()+9]
      for d in out: cv2.imwrite(f'{d}/{f}.png',g)
      print(f,g.shape)

if __name__=='__main__': main()

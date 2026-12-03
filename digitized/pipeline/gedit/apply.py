# Apply saved glyph edits: python apply.py <asset_dir> f=assetid ...
# copies each edited PNG over glyphs/<f>.png (work + digitized), then rebuilds the sprite and the browser data
import sys,os,shutil,subprocess,cv2
W='/home/koskenni/ai/indus/work'; D='/home/koskenni/ai/indus/digitized/signlist_1994/glyphs'
src=sys.argv[1]
for a in sys.argv[2:]:
    f,aid=a.split('=')
    im=cv2.imread(os.path.join(src,aid+'.png'),cv2.IMREAD_GRAYSCALE); assert im is not None,a
    for d in (W+'/signs95/glyphs',D): cv2.imwrite(f'{d}/{f}.png',im)
    print('applied',f)
subprocess.run([W+'/venv/bin/python','sprite.py'],cwd=W+'/signs95',check=True)
shutil.copy(W+'/xreview/glyphs95.png',W+'/browse95/glyphs95.png')
subprocess.run(['python3','data.py'],cwd=W+'/browse95',check=True,stdout=subprocess.DEVNULL)
subprocess.run(['python3','build.py'],cwd=W+'/browse95',check=True)

import json
items=json.load(open('items.json'))
sp=json.load(open('/home/koskenni/ai/indus/work/signs95/sprite.json'))
for it in items: it['sp']=1
data=json.dumps(dict(items=items,sprite=sp),separators=(',',':')).replace('</','<\\/')
body=open('body.html').read()
body=body.replace('<script>\nconst DATA','<script type="application/json" id="data">'+data+'</script>\n<script>\nconst DATA',1)
assert 'id="data"' in body
open('index.html','w').write(open('head.html').read()+body)
print(len(items))

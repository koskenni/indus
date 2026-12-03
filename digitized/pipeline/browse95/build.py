import json
s=open('body.html').read(); d=open('data.json').read().replace('<','\\u003c')
a='<script>\nconst D='; assert s.count(a)==1
open('index.html','w').write(s.replace(a,'<script type="application/json" id="data">'+d+'</script>\n'+a))

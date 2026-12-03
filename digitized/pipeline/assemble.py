import sys; sys.path.insert(0,'/tmp/claude-1000/-home-koskenni-ai-indus/9b5180f3-e622-40d5-aabe-c02d518af172/scratchpad/work')
from common import *
import pickle,csv,os
OUT=sys.argv[1]
T=pickle.load(open(S+'/work/templates.pkl','rb'))
F=pickle.load(open(S+'/work/g_refined.pkl','rb'))
R=pickle.load(open(S+'/work/c_rows4.pkl','rb'))
TV=np.array([t['vec'].ravel() for t in T])
twin={}
for i,t in enumerate(T):
    for flag in (False,True):
        c=[j for j,u in enumerate(T) if u['rank']==t['rank'] and u['ul']==flag]
        twin[(i,flag)]=min(c,key=lambda j:np.linalg.norm(TV[j]-TV[i])) if c else None
BOUND=115; LOWC=0.3
code2t={(t['rank'],t['code']):t for t in T}
rows=sorted(R,key=lambda r:(r['page'],r['col'],r['ytop']))
insc=[]
for r in rows:
    if r['hascode']: insc.append(dict(head=r,rows=[r]))
    elif insc and insc[-1]['head']['page']==r['page'] and insc[-1]['head']['col']==r['col']:
        insc[-1]['rows'].append(r)
out=[];longrows=[]
for I in insc:
    h=I['head']; code=h['code_fixed']
    tokens=[]  # reading order
    for li,r in enumerate(I['rows']):
        segs,ul,left=F[(r['page'],r['col'],r['ytop'])]
        segs=[s for s in segs if s['d']<5 and s['x1']>=160]
        segs=sorted(segs,key=lambda s:s['x0'])
        while len(segs)>1 and segs[1]['x0']-segs[0]['x1']>300: segs=segs[1:]
        if not segs: continue
        if tokens: tokens.append('/')
        segs=sorted(segs,key=lambda s:-s['x1'])
        prev=None
        for s in segs:
            if prev is not None and prev['x0']-s['x1']>BOUND: tokens.append('/')
            w=s['x1']-s['x0']
            cov=np.zeros(w,bool)
            for u0,u1 in ul:
                a0=max(u0,s['x0'])-s['x0']; a1=min(u1,s['x1'])-s['x0']
                if a1>a0: cov[a0:a1]=True
            isul=cov.mean()>=0.3 if w>0 else False
            j=twin[(s['t'],isul)]
            tt=T[j] if j is not None else T[s['t']]
            # user decision: long strokes are 144, 145, 147 (not the long variants of 121-123)
            LONG={(121,False):(144,8),(121,True):(144,501),(122,False):(145,9),(122,True):(145,543),(123,False):(147,10),(123,True):(147,424)}
            if tt['rank'] in (121,122,123) and tt['h']>100:
                tt=code2t[LONG[(tt['rank'],isul)]]
            if tt['rank'] in (124,150) and tt['h']>100:   # four long strokes -> 150 (user decision)
                tt=code2t[(150,294)] if isul else dict(code2t[(124,767)],rank=150,code='')
            amb=[r for r in (s.get('alts') and sorted(set(T[k]['rank'] for f,d_,k in s['alts'] if f==s['alts'][0][0])) or [])]
            if set(amb) in ({121,144},{122,145},{123,147},{124,150}): amb=[]
            if len(amb)<2: amb=[]
            lowc=s['d']>LOWC or (s.get('fs',-1)>=0 and s['fs']/max(s.get('ink',1),1)>0.1)
            tokens.append(dict(amb=amb,lowc=lowc,fs=s.get('fs',-1),rank=tt['rank'],code=tt['code'],ul=isul,d=s['d'],x0=s['x0'],x1=s['x1'],ytop=r['ytop'],page=r['page'],col=r['col']))
            prev=s
    # strip leading/trailing boundaries
    while tokens and tokens[0]=='/': tokens.pop(0)
    while tokens and tokens[-1]=='/': tokens.pop()
    # user decision: narrow hatching = 397 at the beginning, 398 at the end (per line/side segment)
    HV={(397,False):597,(397,True):13,(398,False):598,(398,True):542}
    segs_=[[]]
    for t in tokens:
        if t=='/': segs_.append([])
        else: segs_[-1].append(t)
    ntext=sum(len(g) for g in segs_)
    for gi,g in enumerate(segs_):
        for k,t in enumerate(g):
            if t['rank'] not in (397,398): continue
            first=(k==0); last=(k==len(g)-1)
            if first and not last: r=397
            elif last and not first: r=398
            elif first and last and ntext>1:
                # lone hatch in its own line/side: judge by position in whole text
                r=397 if gi==0 else (398 if gi==len(segs_)-1 else None)
            else: r=None
            if r is None: t['amb']=[397,398]; continue
            t['rank']=r; t['code']=HV[(r,t['ul'])]; t['amb']=[]
    signs=[t for t in tokens if t!='/']
    text=' '.join('/' if t=='/' else f"{t['rank']}{'*' if t['ul'] else ''}" for t in tokens)
    var=' '.join('/' if t=='/' else f"{t['rank']}.{t['code']}" for t in tokens)
    low=[str(k+1) for k,t in enumerate(signs) if t['lowc']]
    ambp=[f"{k+1}:{'|'.join(map(str,t['amb']))}" for k,t in enumerate(signs) if t['amb']]
    m=__import__('re').fullmatch(r'(\d+)([A-F]?)',h['num_fixed'])
    rec=dict(inscription=h['num_fixed'],number=int(m.group(1)),suffix=m.group(2),
             type_code=code[0:2],lines_code=code[2].strip(),icon_code=code[3:5].strip(),
             n_signs=len(signs),text=text,text_variants=var,low_confidence_positions=','.join(low),ambiguous_positions=' '.join(ambp),
             max_match_distance=round(max([t['d'] for t in signs]),3) if signs else '',
             printed_page=h['page']-1,pdf_page=h['page'],column=h['col']+1,list_lines=len(I['rows']),
             number_corrected=int(h['num_changed']))
    out.append(rec)
    pos=0; seg_no=1
    for t in tokens:
        if t=='/': seg_no+=1; continue
        pos+=1
        longrows.append(dict(inscription=h['num_fixed'],position=pos,segment=seg_no,sign=t['rank'],variant_code=t['code'],
            underlined=int(t['ul']),match_distance=round(t['d'],3),fine_mismatch=t['fs'],low_confidence=int(t['lowc']),ambiguous_with='|'.join(str(r) for r in t['amb'] if r!=t['rank']),
            pdf_page=t['page'],column=t['col']+1,y=t['ytop'],x_left=t['x0'],x_right=t['x1']))
os.makedirs(OUT,exist_ok=True)
def wr(name,L):
    with open(os.path.join(OUT,name),'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(L[0].keys()),delimiter='\t'); w.writeheader(); w.writerows(L)
wr('corpus_inscriptions.tsv',out); wr('corpus_signs_long.tsv',longrows)
G=pickle.load(open(S+'/work/sl_final.pkl','rb'))
wr('sign_list.tsv',[dict(sign=e['rank'],variant_code=e['code'],underlined=int(e['ul']),pdf_page=e['page'],column=e['col']+1,row=e['row']+1) for e in sorted(G,key=lambda e:(e['rank'],e['page'],e['col'],e['row']))])
pickle.dump((out,longrows,insc),open(S+'/work/assembled.pkl','wb'))
import collections
print('inscriptions',len(out),'sign tokens',len(longrows),'empty',sum(1 for o in out if o['n_signs']==0))
print('low-conf tokens',sum(l['low_confidence'] for l in longrows),'inscriptions with any',sum(1 for o in out if o['low_confidence_positions']))
print('underlined',sum(l['underlined'] for l in longrows))
print('distinct signs used',len(set(l['sign'] for l in longrows)))
print(collections.Counter(l['sign'] for l in longrows).most_common(12))

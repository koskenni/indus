# Apply the suspect-readings review (artifact SJbkiR7KhxsyKBKuUfFHnc, db collection "suspects")
import csv,json,glob,os,re
S='/home/koskenni/ai/indus/work'; D='/home/koskenni/ai/indus/digitized'
SEQ=re.compile(r'^\s*(\d+\*?|/)(\s+(\d+\*?|/))*\s*$')
norm=lambda s:' '.join((s or '').split())
items={i['n']:i for i in json.load(open(S+'/suspects/items.json'))}
V={os.path.basename(f)[:-5]:json.load(open(f)) for f in glob.glob(S+'/suspects/verdicts/suspects/*.json')}
SL={}
for r in csv.DictReader(open(D+'/sign_list.tsv'),delimiter='\t'):
    SL.setdefault((r['sign'],r['underlined']=='1'),r['variant_code'])
rd=lambda p: list(csv.DictReader(open(p),delimiter='\t'))
ins=rd(D+'/v3_before_suspects/corpus_inscriptions.tsv'); lng=rd(D+'/v3_before_suspects/corpus_signs_long.tsv')
IF=list(ins[0].keys())+(['suspect_review'] if 'suspect_review' not in ins[0] else []); LF=list(lng[0].keys())
byins={}
for r in lng: byins.setdefault(r['inscription'],[]).append(r)
# splits: old inscription -> [(number, type, lines, icon, text)]
SPLIT={'1531':[('1531','81','','99','92 50 217 98'),('1532','81','','99','147 310 15 1')],
       '3323':[('3323','67','','70','186 364 4 395*'),('3324','67','6','70','50 50 114 217 / 145 310')]}
final={}
for n,v in V.items():
    d=v.get('data',v); it=items[n]; rdg=norm(d.get('reading')); note=(d.get('note') or '').strip()
    if n in SPLIT: final[n]=('split',note); continue
    txt=None
    if rdg and rdg!=it['text']: txt=rdg
    elif note and SEQ.match(note) and norm(note)!=it['text']: txt=norm(note)
    if txt: final[n]=('corrected',txt,'' if SEQ.match(note) else note)
    elif d.get('ok') is True or (note and SEQ.match(note)): final[n]=('ok',None,'' if SEQ.match(note) else note)
def rebuild(n,old,txt,meta):
    toks=txt.split(); seg=1; pos=0; rows=[]; tv=[]
    sig=[t for t in toks if t!='/']
    if len(old)==len(sig): amap=dict(enumerate(old))
    else:
        import difflib
        sm=difflib.SequenceMatcher(None,[x['sign'] for x in old],[t.rstrip('*') for t in sig],autojunk=False)
        amap={b0+k:old[a0+k] for a0,b0,sz in sm.get_matching_blocks() for k in range(sz)}
    for t in toks:
        if t=='/': seg+=1; tv.append('/'); continue
        s=t.rstrip('*'); ul=t.endswith('*')
        o=amap.get(pos)
        pos+=1
        if o is not None:
            nr=dict(o)
            if o['sign']!=s or o['underlined']!=('1' if ul else '0'):
                nr.update(sign=s,underlined='1' if ul else '0',variant_code=SL.get((s,ul),SL.get((s,not ul),'')),
                          match_distance='',fine_mismatch='',low_confidence='0',ambiguous_with='',source='manual')
        else:
            nr={k:'' for k in LF}; nr.update(sign=s,underlined='1' if ul else '0',variant_code=SL.get((s,ul),SL.get((s,not ul),'')),
                low_confidence='0',pdf_page=meta['pdf_page'],column=meta['column'],source='manual')
        nr.update(inscription=n,position=str(pos),segment=str(seg)); rows.append(nr); tv.append(f"{s}.{nr['variant_code']}")
    return rows,' '.join(tv)
def settext(r,rows,tv,txt):
    r['text']=txt; r['text_variants']=tv; r['n_signs']=str(len(rows))
    r['low_confidence_positions']=','.join(x['position'] for x in rows if x['low_confidence']=='1')
    r['ambiguous_positions']=','.join(x['position'] for x in rows if x['ambiguous_with'])
    md=[float(x['match_distance']) for x in rows if x['match_distance']]
    r['max_match_distance']=f"{max(md):.3f}" if md else ''
out=[];changed=[]
for r in ins:
    n=r['inscription']; r.setdefault('suspect_review','')
    f=final.get(n)
    if f and f[0]=='split':
        old=byins[n]; k=0
        for num,ty,li,ic,txt in SPLIT[n]:
            cnt=len([t for t in txt.split() if t!='/'])
            nr=dict(r,inscription=num,number=num,suffix='',type_code=ty,lines_code=li,icon_code=ic,list_lines='1',
                    crosscheck='',review_note=f'split from {n} (two texts combined)',suspect_review='corrected')
            rows,tv=rebuild(num,old[k:k+cnt],txt,r); k+=cnt
            for x in rows:
                if x['source']=='corpus': pass
            settext(nr,rows,tv,txt); byins[num]=rows; out.append(nr); changed.append((num,r['text'],txt))
        continue
    if f:
        r['suspect_review']=f[0]
        if f[2]: r['review_note']=(r['review_note']+' | ' if r['review_note'] else '')+f[2]
        if f[0]=='corrected':
            rows,tv=rebuild(n,byins[n],f[1],r); changed.append((n,r['text'],f[1])); settext(r,rows,tv,f[1]); byins[n]=rows
    # sign 401 (uninscribed seal) is never underlined (reviewer's rule)
    if any(x['sign']=='401' and x['underlined']=='1' for x in byins.get(n,[])):
        txt=' '.join('401' if t=='401*' else t for t in r['text'].split())
        rows,tv=rebuild(n,byins[n],txt,r); changed.append((n,r['text'],txt+'  [401 rule]')); settext(r,rows,tv,txt); byins[n]=rows
    out.append(r)
def wr(p,rows,f):
    with open(p,'w',newline='') as fh:
        w=csv.DictWriter(fh,f,delimiter='\t',lineterminator='\n'); w.writeheader(); w.writerows(rows)
wr(D+'/corpus_inscriptions.tsv',out,IF)
allrows=[x for r in out for x in byins.get(r['inscription'],[])]
wr(D+'/corpus_signs_long.tsv',allrows,LF)
print('inscriptions',len(out),'tokens',len(allrows),'changed',len(changed))
for c in changed: print('\t'.join(c))
print('undecided:',sorted(set(items)-set(V)))

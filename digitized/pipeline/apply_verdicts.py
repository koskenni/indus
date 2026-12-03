import csv,json,glob,os,re,sys
S='/tmp/claude-1000/-home-koskenni-ai-indus/9b5180f3-e622-40d5-aabe-c02d518af172/scratchpad'
D='/home/koskenni/ai/indus/digitized'
data={x['n']:x for x in json.load(open(S+'/review/data.json'))}
V={os.path.basename(f)[:-5]:json.load(open(f)) for f in glob.glob(S+'/verdicts/verdicts/*.json')}
SEQ=re.compile(r'^\s*(\d+\*?|/)(\s+(\d+\*?|/))*\s*$')
# sign list variants: (rank, underlined) -> first variant code
SL={}
for r in csv.DictReader(open(D+'/sign_list.tsv'),delimiter='\t'):
    SL.setdefault((r['sign'],r['underlined']=='1'),r['variant_code'])
rd=lambda p: list(csv.DictReader(open(p),delimiter='\t'))
ins=rd(D+'/v2_before_review/corpus_inscriptions.tsv'); lng=rd(D+'/v2_before_review/corpus_signs_long.tsv')
cmp_src={}
import pickle
final={}
for n,v in V.items():
    ch=v.get('choice'); note=(v.get('note') or '').strip()
    if note and SEQ.match(note): txt,src=' '.join(note.split()),'manual'
    elif ch in ('corpus','end','begin'): txt,src=' '.join(t for t,_ in data[n]['toks'][ch]),ch
    else: print('UNRESOLVED',n,v); continue
    final[n]=(txt,src,note if src!='manual' else '')
byins={}
for r in lng: byins.setdefault(r['inscription'],[]).append(r)
newlong=[];changed=[]
for r in ins:
    n=r['inscription']; r['crosscheck']=''; r['review_note']=''
    if n in final:
        txt,src,note=final[n]; r['crosscheck']='verdict:'+src; r['review_note']=note
        if txt!=r['text']:
            changed.append((n,r['text'],txt,src))
            old=[x for x in byins.get(n,[])]
            toks=txt.split(); seg=1; pos=0; rows=[]; tv=[]
            for t in toks:
                if t=='/': seg+=1; tv.append('/'); continue
                pos+=1; s=t.rstrip('*'); ul=t.endswith('*')
                o=old[pos-1] if pos-1<len(old) else None
                if o and o['sign']==s and o['underlined']==('1' if ul else '0'):
                    nr=dict(o); nr['position']=str(pos); nr['segment']=str(seg)
                else:
                    nr={k:'' for k in lng[0]}; nr.update(inscription=n,position=str(pos),segment=str(seg),sign=s,
                        variant_code=SL.get((s,ul),SL.get((s,not ul),'')),underlined='1' if ul else '0',
                        low_confidence='0',pdf_page=r['pdf_page'],column=r['column'])
                nr['source']='corpus' if (o and o['sign']==s and o['underlined']==('1' if ul else '0')) else src; rows.append(nr); tv.append(f"{s}.{nr['variant_code']}")
            byins[n]=rows
            r['text']=txt; r['text_variants']=' '.join(tv); r['n_signs']=str(pos)
            r['low_confidence_positions']=','.join(x['position'] for x in rows if x['low_confidence']=='1')
            r['ambiguous_positions']=','.join(x['position'] for x in rows if x['ambiguous_with'])
    for x in byins.get(n,[]): x.setdefault('source','corpus')
st={x['inscription']:x['status'] for x in pickle.load(open(S+'/work/cmp.pkl','rb'))['rows']}
def wr(p,rows,f):
    with open(p,'w',newline='') as fh:
        w=csv.DictWriter(fh,f,delimiter='\t',lineterminator='\n'); w.writeheader(); w.writerows(rows)
for r in ins:
    if not r['crosscheck']: r['crosscheck']=st.get(r['inscription'],'')
wr(D+'/corpus_inscriptions.tsv',ins,list(ins[0].keys()))
allrows=[x for r in ins for x in byins.get(r['inscription'],[])]
wr(D+'/corpus_signs_long.tsv',allrows,list(lng[0].keys())+['source'])
print('changed',len(changed),'tokens',len(allrows))
for c in changed: print('\t'.join(c))

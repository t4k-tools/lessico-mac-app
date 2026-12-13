"""Seleziona estratti per forma intera. Le corrispondenze restano da verificare nel contesto."""
import collections,re,sqlite3,sys
from genera import key,OUT,ROOT
db=sqlite3.connect(OUT/'dizionario.sqlite')
idx=collections.defaultdict(set)
for term,k in db.execute("SELECT chiave,voce FROM indice WHERE lingua='la'"):idx[term].add(k)
choices=collections.defaultdict(list)
for l in open(sys.argv[1]):
    base,score,head,ref,orth,author,text,direct,token=l.rstrip('\n').split('\t')
    choices[base].append((int(score),head,ref,orth,author,text,int(direct)))
out=[]
# I suffissi degli omografi nei due dizionari non coincidono.
equiv={'liber':'liber1','liber2':'liber4','os':'os2','os2':'os1','amicus':'amicus2','amicus2':'amicus1','cum':'cum1','cum2':'cum2','qui':'qui2','qui2':'qui1','malum':'malum1','malum2':'malum2','volo':'volo1','volo2':'volo2','sum':'sum1','in':'in1','fides':'fides1','fides2':'fides2'}
allkeys=collections.defaultdict(list)
for k,lemma in db.execute("select id,lemma from voci"):allkeys[key(lemma)].append(k)
for k,lemma in db.execute("select id,lemma from voci order by id"):
    base=key(re.sub('[0-9]+','',k))
    options=[]
    for score,head,ref,orth,author,text,direct in choices[base]:
        if direct and k in equiv and head!=equiv[k]:continue
        if not direct and len(allkeys[key(lemma)])>1:continue
        if direct and len(allkeys[key(lemma)])>1 and k not in equiv:continue
        tokens=re.findall(r'[^\W\d_]+',text)
        if re.search(r'\b(etc|for|and|the|of|that|with|this|only|also|usu|English|from|lit|syn|opp)\b',text,re.I):continue
        hits=[w for w in tokens if k in idx[key(w)] and (len(idx[key(w)])==1 or (direct and (k in equiv or key(w)==key(lemma))))]
        if not hits:continue
        focus=min(hits,key=lambda w:len(idx[key(w)]))
        if not direct and key(focus)!=key(lemma) and len(focus)<5:continue
        known=sum(1 for w in tokens if idx[key(w)])
        options.append((score+2*(len(tokens)-known)+len(idx[key(focus)])-1,ref,head,author,text,focus,direct))
    if options:
        _,ref,head,author,text,focus,direct=min(options)
        out.append((k,ref,head,author,text,focus,direct))
with (ROOT/'fonti/perseus/passi.tsv').open('w') as f:
    for row in out:print(*row,sep='\t',file=f)
print('Passi',len(out),'diretti',sum(row[-1] for row in out))
selected={r[0] for r in out}
missing=[(i,cat) for i,cat in db.execute('select id,categoria from voci order by frequenza desc') if i not in selected]
print(len(missing),collections.Counter(cat for i,cat in missing))
for typ in ('verbo','sostantivo','aggettivo','altro'):
    print(typ,' '.join(i for i,cat in missing if (cat.startswith(typ) if typ!='altro' else not cat.startswith(('verbo','sostantivo','aggettivo')))))

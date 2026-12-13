"""Audit indipendente. Non modifica Lessico. Python 3.9 o successivo."""
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'strumenti'))
from genera import key

UD={'train':'a68e546dc62054d75b1c88b5a08d9838204f8f4d','test':'1d39422956aa5959d4a78c9959b6992e9f5ad24b'}

def save(path,columns,lines):
    with path.open('w',encoding='utf-8-sig',newline='') as fp:
        out=csv.writer(fp)
        out.writerow(columns)
        for row in lines:
            out.writerow(["'"+s if isinstance(s,str) and s.startswith(('=','+','-','@')) else s for s in row])

def italian(db,folder):
    q=db.execute
    it={k:json.loads(s) for k,s in q('SELECT lemma,contenuto FROM italiano')}
    links=defaultdict(list)
    for t,k,d in q('SELECT testo,lemma,diretta FROM traduzioni ORDER BY testo,posizione'):
        links[t].append((k,d))
    idx=sorted({k for k, in q("SELECT chiave FROM indice WHERE lingua='it' AND tipo=0")})
    alias={t for t, in q("SELECT testo FROM indice WHERE lingua='it' AND tipo=2")}
    def reach(w):
        a=key(w,'it')
        i=bisect_left(idx,a)
        if w.lower() in alias or (i<len(idx) and idx[i]==a):return 'Esatta'
        if i<len(idx) and idx[i].startswith(a):return 'Solo prefisso'
        return 'Nessun risultato'
    counts=Counter()
    terms=defaultdict(list)
    origins=defaultdict(list)
    previews=[]
    for k,l,pos,g,f,s in q('SELECT id,lemma,categoria,italiano,frequenza,contenuto FROM voci JOIN schede ON id=voce ORDER BY frequenza DESC,id'):
        c=json.loads(s)
        if not c['examples']:counts['Solo estratto']+=1
        if pos=='verbo':
            counts['Verbi']+=1
            if not c['paradigm']:counts['Senza paradigma']+=1
            if not c['sections']:counts['Senza tabelle verbali']+=1
        labels=g.split(', ')
        if all(not links[t] for t in labels):counts['Nessun collegamento']+=1
        if any(not links[t] for t in labels):counts['Almeno una traduzione scoperta']+=1
        if not any(d for t in labels for _,d in links[t]):counts['Nessuna diretta']+=1
        if all(any(d for _,d in links[t]) for t in labels):counts['Tutte dirette']+=1
        for t in labels:
            terms[t].append((k,f))
            for w,d in links[t]:
                origins[w].append((k,f,t))
                if not d:continue
                cat={'verbo':'Verbo','aggettivo':'Aggettivo','sostantivo':'Sostantivo'}.get(pos.split()[0])
                senses=[v['label'] for v in it[w]['senses']]
                if cat and cat in senses and cat!=senses[0]:
                    previews.append((k,l,pos,t,w,senses[0],senses.index(cat)+1,f))
    assert set(origins)<=set(it)
    titles={k:n for k,n in q("SELECT lemma,chiave FROM titoli_it")}
    assert titles=={k:key(k,'it') for k in it}
    print('Titoli indicizzati',len(titles),'di cui senza collegamento da glosse',len(it)-len(origins))
    print('Voci latine',dict(counts))
    print('Titoli cercati nel solo indice delle traduzioni latine',Counter(map(reach,it)))
    print('Etimologia vuota',sum(not a['origin'] for a in it.values()),
          'Rinvio vedi',sum(bool(re.match(r"^vedi\s",a['origin'],re.I)) for a in it.values()),
          'Senza esempio',sum(not any(s['example'] for s in a['senses']) for a in it.values()),
          'Solo forme',sum(all(s['label'].startswith('Forma') for s in a['senses']) for a in it.values()))
    print('Associazioni con categoria compatibile successiva',len(previews),len(set(r[0] for r in previews)))
    print('Traduzioni distinte',len(terms),'senza voce',sum(not links[t] for t in terms),
          'dirette',sum(any(d for _,d in links[t]) for t in terms))
    save(folder/'traduzioni-scoperte.csv',['traduzione','id_principale','frequenza_massima','numero_voci','id_latini'],
        ((t,items[0][0],items[0][1],len(items),' '.join(k for k,_ in items)) for t,items in terms.items() if not links[t]))
    save(folder/'titoli-italiani.csv',['titolo','ricerca_italiana','id_esempio','frequenza_esempio','traduzione_di_accesso'],
        ((w,reach(w),*origins.get(w,[('',0,'')])[0]) for w in it if reach(w)!='Esatta'))
    save(folder/'ordine-significati.csv',['id','lemma','categoria','traduzione','titolo','prima_categoria','posizione_categoria_compatibile','frequenza'],previews)
    # La presenza di un titolo nell'indice delle glosse non assicura un accesso diretto alla scheda.
    print('Titoli collegati solo come componenti nelle glosse',len(origins)-len({w for t in terms for w,d in links[t] if d}))

def examples(db,folder):
    rows=db.execute('SELECT id,lemma,frequenza,contenuto FROM voci JOIN schede ON id=voce ORDER BY frequenza DESC,id').fetchall()
    forms=defaultdict(set)
    for w,k in db.execute("SELECT chiave,voce FROM indice WHERE lingua='la'"):forms[w].add(k)
    examples={}
    for k,l,f,c in rows:
        for e in json.loads(c)['examples']:
            examples.setdefault(e['latin'],(k,e['italian']))
    candidates=defaultdict(list)
    for sentence,(src,translation) in examples.items():
        seen=set()
        for w in re.findall(r'[^\W\d_]+',sentence):
            keys=forms[key(w)]
            if len(keys)!=1:continue
            k=next(iter(keys))
            if k not in seen:
                candidates[k].append((w,src,sentence,translation))
                seen.add(k)
    missing=[]
    recoverable=[]
    for i,(k,l,f,c) in enumerate(rows,1):
        if json.loads(c)['examples']:continue
        if candidates[k]:
            w,src,sentence,translation=candidates[k][0]
            recoverable.append((i,k,l,f,w,src,sentence,translation))
        if i<=1000:missing.append((i,k,l,f,len(candidates[k])))
    print('Prime mille senza frase',len(missing),'con candidato',sum(r[-1]>0 for r in missing))
    print('Totale recuperabili da esaminare',len(recoverable))
    save(folder/'frasi-candidate.csv',['posizione','id','lemma','frequenza','forma','id_fonte','frase_esistente','traduzione_esistente'],recoverable)
    save(folder/'priorita-esempi.csv',['posizione','id','lemma','frequenza','frasi_candidate'],missing)

def corpus(db,folder,source):
    forms=defaultdict(set)
    heads={k:key(l) for k,l in db.execute('SELECT id,lemma FROM voci')}
    for w,k in db.execute("SELECT chiave,voce FROM indice WHERE lingua='la'"):forms[w].add(heads[k])
    known=set(heads.values())
    counts=Counter()
    missing=Counter()
    tagged=Counter()
    verbs=defaultdict(Counter)
    for part,sha in UD.items():
        path=source/('la_perseus-ud-'+part+'.conllu')
        raw=path.read_bytes()
        if hashlib.sha1(b'blob %d\0'%len(raw)+raw).hexdigest()!=sha:
            raise ValueError(f'Versione inattesa di {path}')
        for line in raw.decode().splitlines():
            if not line or line.startswith('#'):continue
            i,w,h,pos,_,features,*_=line.split('\t')
            if not i.isdigit() or pos in ('PROPN','PUNCT','X','_') or not (w.isalpha() and h.isalpha()):continue
            targets=forms.get(key(w),set())
            # Confronto di grafie normalizzate. Non si presume che gli omografi coincidano.
            result='coincide' if key(h) in targets else 'altro' if targets else 'assente'
            counts[pos,result]+=1
            if result=='assente':
                missing[h,w.lower(),pos,key(h) in known]+=1
            if pos=='VERB':
                tag=next((x for x in features.split('|') if x.startswith('VerbForm=')),'senza tag')
                if result=='assente':
                    tagged[tag]+=1
                status='multipla' if result=='coincide' and len(targets)>1 else result
                verbs[tag][status]+=1
    save(folder/'copertura-verbi.csv',['tipo_UD','occorrenze','grafia_attesa_sola','grafia_attesa_con_altre','solo_altre','assente'],
         ((tag,sum(c.values()),c['coincide'],c['multipla'],c['altro'],c['assente']) for tag,c in sorted(verbs.items())))
    print('Corpus',Counter({status:sum(n for (_,s),n in counts.items() if s==status) for status in ('coincide','altro','assente')}))
    print('Verbi assenti',tagged)
    print('Assenze con lemma presente',sum(n for (_,_,_,hit),n in missing.items() if hit))
    by_pos=[]
    for pos in sorted({p for p,_ in counts}):
        totals=[counts[pos,s] for s in ('coincide','altro','assente')]
        by_pos.append((pos,sum(totals),*totals))
    save(folder/'copertura-ud.csv',['categoria_UD','occorrenze','stessa_grafia_lemma','altra_grafia_lemma','forma_assente'],by_pos)
    save(folder/'forme-ud.csv',['lemma_UD','forma','categoria_UD','grafia_lemma_presente','occorrenze'],
         ((h,w,p,'sì' if present else 'no',n) for (h,w,p,present),n in missing.most_common()))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('destinazione',type=Path)
    parser.add_argument('--ud',type=Path,help='Cartella con i due file CoNLL-U di UD Latin Perseus')
    args=parser.parse_args()
    args.destinazione.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect((ROOT/'dati/dizionario.sqlite').as_uri()+'?mode=ro',uri=True)
    try:
        italian(db,args.destinazione)
        examples(db,args.destinazione)
        if args.ud:corpus(db,args.destinazione,args.ud)
    finally:db.close()

if __name__=='__main__':main()

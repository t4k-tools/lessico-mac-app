"""Schede italiane condivise fra app e HTML. La rigenerazione ordinaria è offline."""
import gzip
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import sys
import unicodedata
from urllib.parse import quote

ROOT=Path(__file__).resolve().parents[1]
FILE=ROOT/'fonti/wikizionario/estratto.json'
BLOB='a1bf3e913880c9a2f37a7f0c9214c4a76540cbcd'
POS={'sost':'Sostantivo','agg':'Aggettivo','verb':'Verbo','avv':'Avverbio',
     'cong':'Congiunzione','pronome':'Pronome','prep':'Preposizione',
     'inter':'Interiezione','art':'Articolo','espr':'Espressione','lett':'Lettera',
     'agg num':'Aggettivo numerale','card':'Numerale cardinale','ord':'Numerale ordinale',
     'agg poss':'Aggettivo possessivo','pron poss':'Pronome possessivo',
     'agg dim':'Aggettivo dimostrativo','pron dim':'Pronome dimostrativo',
     'pron interrog':'Pronome interrogativo','loc nom':'Locuzione nominale',
     'loc avv':'Locuzione avverbiale','loc prep':'Locuzione prepositiva',
     'loc verb':'Locuzione verbale','loc cong':'Locuzione congiuntiva','acron':'Acronimo',
     'sost form':'Forma nominale','agg form':'Forma aggettivale','verb form':'Forma verbale'}
STOP=set('il lo la i gli le un una uno di da in a su per con fra tra che come e o al allo ai agli alle alla del dello della dei degli delle dal dalla ad sul sulla nel negli nella nelle si non'.split())

def compact(value):
    return json.dumps(value,ensure_ascii=False,separators=(',',':'))

def glosses(rows):
    return sorted({part for gloss in rows for part in gloss.split(', ') if part.strip()})

def target(text):
    # La distinzione fra e/è, da/dà e altre forme accentate è significativa.
    return unicodedata.normalize('NFC',text.strip().replace('’',"'"))

def resolve(label,articles):
    term=target(label)
    bare=re.sub(r"^(?:(?:il|lo|la|i|gli|le|un|una|uno) |(?:l|un)')",'',term,flags=re.I)
    for t in (term,bare):
        if t in articles: return [t],True
        if t.lower() in articles: return [t.lower()],True
    parts=[]
    for token in re.findall(r"[^\W\d_]+",bare):
        if len(token)<2 or token.lower() in STOP:continue
        word=token if token in articles else token.lower()
        if word in articles and word not in parts:parts.append(word)
    return parts,False

def clean(raw):
    s=re.sub(r'##([^#]+)##',r'(\1)',raw).replace('**','').replace("'''","").replace("''","")
    s=re.sub(r'\s+',' ',s).strip(' #\t')
    if re.search('definizione mancante|etimologia mancante|aggiungila|\\( *citazioni *\\)|\\( *approfondimento *\\)',s,re.I):return ''
    if re.search(r'[{}\[\]<>|]|https?://|ESEMPIO:|^#|^[-?]$',s):return ''
    return s if any(ch.isalpha() for ch in s) else ''

def convert(word,record):
    senses=[]
    for code,meaning in record.get('meanings',{}).items():
        pos=code.split('_')[0]
        for line in (meaning.get('glossa') or '').splitlines():
            definition=clean(line.split('[ESEMPIO:')[0])
            if not definition:continue
            examples=[clean(x) for x in re.findall(r'\[ESEMPIO:\s*([^\]]+)\]',line)]
            sense=dict(label=POS.get(pos,'Significato'),text=definition,example=next(filter(bool,examples),''))
            if sense not in senses:senses.append(sense)
    if not senses:return None
    senses.sort(key=lambda i:i['label'].startswith('Forma '))
    meta=record.get('meta',{})
    origin=clean(meta.get('etim') or '')
    return dict(word=word,origin=origin,senses=senses,notes=[],wiki=True,
                url='https://it.wiktionary.org/wiki/'+quote(word.replace(' ','_'),safe='')+'#Italiano')

def supplement(path,labels,articles):
    # Integra le sole lacune del primo estratto. Non si carica tutto il JSONL in memoria.
    sha='78385b6229d19ed990ada6f6f33930585701c3bdc146fb1c849818df72a3e8d4'
    if hashlib.sha256(Path(path).read_bytes()).hexdigest()!=sha:
        raise ValueError('Controllare la versione di Kaikki')
    missing={target(t).lower() for t in labels if not resolve(t,articles)[1]}
    wanted=missing|{w for t in missing for w in re.findall(r"[^\W\d_]+",t) if w not in STOP}
    wanted.update(k for k,a in articles.items() if not a['origin'])
    wanted.discard('nessuno')
    def usable(s):
        if re.search(r'mancante|aggiungila|approfondimento|citazioni|da verificare|da completare|inserisci',s,re.I):return ''
        return clean(s.replace('[','').replace(']',''))
    added={}
    with gzip.open(path,'rt',encoding='utf-8') as f:
        for line in f:
            rec=json.loads(line)
            word=rec.get('word')
            if word not in wanted or rec.get('lang_code')!='it':continue
            origins=[usable(t) for t in rec.get('etymology_texts',[]) if t]
            if word in articles:
                if not articles[word]['origin']:articles[word]['origin']=next(filter(bool,origins),'')
                continue
            a=added.setdefault(word,dict(word=word,origin='',senses=[],notes=[],wiki=True,
                url='https://it.wiktionary.org/wiki/'+quote(word.replace(' ','_'),safe='')+'#Italiano'))
            if not a['origin']:a['origin']=next(filter(bool,origins),'')
            for sense in rec.get('senses',[]):
                if not sense.get('glosses'):continue
                text=usable(sense['glosses'][-1])
                if not text or text==word:continue
                examples=[usable(e.get('text','')) for e in sense.get('examples',[])]
                item=dict(label=rec.get('pos_title') or 'Significato',text=text,example=next(filter(bool,examples),''))
                if item not in a['senses']:a['senses'].append(item)
    articles.update({k:v for k,v in added.items() if v['senses']})

def extract(source,kaikki):
    raw=Path(source).read_bytes()
    if hashlib.sha1(b'blob %d\0'%len(raw)+raw).hexdigest()!=BLOB:
        raise ValueError('Controllare la versione del dizionario italiano')
    records=json.loads(gzip.decompress(raw))
    source_db=ROOT/'dati/dizionario.sqlite'
    with sqlite3.connect(source_db.as_uri()+'?mode=ro',uri=True) as db:
        labels=glosses(row[0] for row in db.execute('SELECT italiano FROM voci'))
    keys={w for t in labels for w in resolve(t,records)[0]}-{'nessuno'}
    articles={}
    for word in sorted(keys):
        article=convert(word,records[word])
        if article:articles[word]=article
    supplement(kaikki,labels,articles)
    FILE.write_text('{\n'+',\n'.join(compact(k)+':'+compact(v) for k,v in articles.items())+'\n}\n',encoding='utf-8')
    print(len(articles),'voci estratte')

def vocabulary():
    # Le integrazioni redazionali prevalgono sugli estratti senza alterarli.
    folder=ROOT/'dati'
    articles=json.loads(FILE.read_text(encoding='utf-8'))
    extra=json.loads(FILE.with_name('integrazioni.json').read_text(encoding='utf-8'))
    articles.update(extra['articles'])
    articles.update(json.loads((folder/'italiano.json').read_text(encoding='utf-8')))
    labels={'s':'Sostantivo','a':'Aggettivo','v':'Verbo','l':'Locuzione',
            'p':'Nome proprio','i':'Interiezione','r':'Avverbio','prep':'Preposizione','num':'Numerale'}
    for line in (folder/'integrazioni-it.txt').read_text(encoding='utf-8').splitlines():
        word,gloss,*rest=line.split('|')
        if word in articles or len(rest)>2:raise ValueError('Controllare '+word)
        origin,example=(rest+['',''])[:2]
        code,text=gloss.split(' ',1)
        articles[word]=dict(word=word,origin=origin,notes=[],wiki=False,
            senses=[dict(label=labels[code],text=text,example=example)],
            url='https://www.treccani.it/vocabolario/ricerca/'+quote(word,safe='')+'/')
    for word,(origin,url) in extra['origins'].items():
        articles[word].update(origin=origin,originURL=url)
    seen=set()
    for line in (folder/'origini.txt').read_text(encoding='utf-8').splitlines():
        word,origin=line.split('|')
        if word in seen or not origin.strip():raise ValueError('Origine non valida '+word)
        seen.add(word)
        articles[word]['origin']=origin
        articles[word].pop('originURL',None)
    return articles

def install(db,normalize,variants):
    articles=vocabulary()
    labels=glosses(r[0] for r in db.execute('SELECT italiano FROM voci'))
    links={t:resolve(t,articles) for t in labels}
    selected=dict(sorted(articles.items()))
    spellings={k:[target(t).lower() for t in variants(g)] for k,g in db.execute('SELECT id,italiano FROM voci')}
    db.executescript("""
      CREATE TABLE italiano(lemma TEXT PRIMARY KEY, contenuto TEXT NOT NULL) WITHOUT ROWID;
      CREATE TABLE titoli_it(chiave TEXT, grafia TEXT, lemma TEXT REFERENCES italiano(lemma),
                             PRIMARY KEY(chiave,lemma)) WITHOUT ROWID;
      CREATE TABLE traduzioni(testo TEXT, posizione INTEGER, lemma TEXT REFERENCES italiano(lemma),
                              diretta INTEGER NOT NULL, PRIMARY KEY(testo,posizione)) WITHOUT ROWID;
    """)
    db.executemany('INSERT INTO italiano VALUES(?,?)',[(k,compact(a)) for k,a in selected.items()])
    db.executemany('INSERT INTO titoli_it VALUES(?,?,?)',[(normalize(k,'it'),target(k).lower(),k) for k in selected])
    db.executemany('INSERT INTO traduzioni VALUES(?,?,?,?)',
                   [(t,i,k,int(direct)) for t,(keys,direct) in links.items() for i,k in enumerate(keys)])
    print('Italiano. Schede, etimologie, traduzioni distinte, dirette, per componenti, senza voce:',
          len(selected),sum(bool(a['origin']) for a in selected.values()),len(labels),
          sum(exact for _,exact in links.values()),sum(bool(keys) and not exact for keys,exact in links.values()),
          sum(not keys for keys,_ in links.values()))
    return compact(dict(articles=selected,links=links,spellings=spellings)).replace('<','\\u003c')

if __name__=='__main__':extract(sys.argv[1],sys.argv[2])

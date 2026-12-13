"""Costruisce il prototipo dai file locali. Python 3.9+, nessuna dipendenza esterna."""
import csv
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import unicodedata as ud
from collections import defaultdict
from italiano import install as install_italian
from grammatica import load_lessons, lessons_for
from morfologia import scheda, words
from forme import enrich
from flessione import coniuga
from letture import letture, QUANTITA, ITALIANE, AGGIUNTE, NOMI_PROPRI
from didattica import passage_alternatives,load_examples,load_passages,help_for,CASI_PRATICI

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'dati'
SRC = ROOT / 'fonti/collatinus'
HASH = {'lemmes.la':'1983252c8764f941513b8cf5635d0ccc3d0eb3bd',
        'lemmes.it':'2771d226e75e32d7ecc5a577d49a566bd1477fbc',
        'LICENSE':'9cecc1d4669ee8af2ca727a5d8cde10cd8b2d7cc'}

def source(name):
    data = (SRC/name).read_bytes()
    header = ('blob %d\0' % len(data)).encode()
    if hashlib.sha1(header + data).hexdigest() != HASH[name]:
        raise ValueError(f'Fonte modificata: {name}')
    return data.decode().splitlines()

def plain(s):
    return ''.join(c for c in ud.normalize('NFD',s) if not ud.combining(c)).replace('у','y')

def key(s,lang='la'):
    s = plain(s.lower()).replace('æ','ae').replace('œ','oe').replace('’',"'").strip()
    return s.replace('j','i').replace('v','u') if lang=='la' else s

def clean(s):
    s = re.sub(r'(?:[IVX]+\.)?\d+\s*[.-]\s*',', ',s)
    s = re.sub(r'\([^()]*\)','',s).split('(')[0].split('[')[0]
    parts = []
    for p in re.split('[,;]',s):
        p = ' '.join(p.strip(" .-:").split())
        if re.search(r'[(){}\[\]<>:=+?/]|\d|\b(?:qqn|qqch|prép|adj|subst|abl|acc|adv|subj|gén|plur|conj|avec|pour|être|dans|sans|des|une|les|vtr|sing|sup|comp)\b',p,re.I):
            continue
        if len(p)<3 and p not in ('là','lì','ma','su','sì','né','se','da','re','in','di'): continue
        if re.search(r'[çêâîûœ]|\b(?:ha|um|qq|tr|pl|scil|ecc|cf|indecl|fr|conj|lat|gall|impers|dat|masc|gen|nom|suppl|ind|plur|sg|neutr)\b',p,re.I): continue
        if not re.search('[a-zA-Z]',p) or len(p)>55 or re.search(r' (?:a|di|il|per|e|o|la|al|del|dal|della|in|su|da|un|che)$',p):
            continue
        if p.casefold() not in [a.casefold() for a in parts]:
            parts.append(p)
    return ', '.join(parts[:5])

def italiano(g):
    for p in g.split(', '):
        yield p
        bare = re.sub(r"^(?:(?:il|lo|la|i|gli|le|un|uno|una) |l['’]|un['’])",'',p,flags=re.I)
        if bare and bare!=p:
            yield bare

def tipo(m,g):
    if m in 'amo audio capio dico do eo facio fero fio lego moneo sum malo nolo uolo scio possum patior sequor imitor morior aio prosum absum potior uereor licet edo'.split():
        return 'verbo'
    if m in 'qui hic is ego ille quis tu se ipse meus nos uos quidam quisque quisquam uterque nemo idem quisquis quicumque quiuis quinam quisnam quilibet uter quispiam nihil'.split():
        return 'pronome / aggettivo' if m not in ('ego','tu','nos','uos','se','nemo','nihil') else 'pronome'
    if m in 'doctus aureus miser pulcher fortis infans facilis uetus diues acer multus alter unus solus deterior nonus'.split():
        return 'aggettivo'
    if m in 'duo mille deni'.split():
        return 'numerale'
    if m=='inv':
        return ' / '.join(k for s,k in [('prép','preposizione'),('conj','congiunzione'),('adv','avverbio'),('interj','interiezione')] if s in g) or 'invariabile'
    if m in 'adve advr facile fortiter acriter misere humiliter'.split():
        return 'avverbio'
    gender = re.search(r'\b([mfn])\.',g)
    return 'sostantivo' + (' '+gender[1]+'.' if gender and 'et' not in g and 'comm.' not in g else '')

# Forme supplementari puntuali. Ogni chiave distingue gli omografi di Collatinus.
EXTRA = {
'a':'ab abs','ex':'e','sum':'esse es est sumus estis sunt eram eras erat eramus eratis erant ero eris erit erimus eritis erunt fui fuisti fuit fuimus fuistis fuerunt fueram fuerat fuerant fuisse sim sis sit simus sitis sint essem esses esset essemus essetis essent fore futurus',
'possum':'posse potes potest possumus potestis possunt poterat potuerunt potui potuit possit posset',
'fero':'ferre fers fert ferimus fertis ferunt tuli tulisti tulit tulimus tulistis tulerunt latum latus lata',
'volo':'velle vis vult volumus vultis volunt volui voluit','nolo':'nolle noli nolite noluit nolunt',
'eo':'ire is it imus itis eunt ibat ibant ii ivi iit ivit ierunt itum',
'facio':'facere facis facit facimus facitis faciunt feci fecisti fecit fecimus fecistis fecerunt factum factus facta',
'do':'dare das dat damus datis dant dedi dedit dederunt datum',
'venio':'venire venis venit venimus venitis veniunt veni venerunt ventum',
'video':'videre vides videt videmus videtis vident vidi vidit viderunt visum',
'vinco':'vincere vincit vici vicit vicerunt victum victus','dico2':'dicere dicis dicit dicimus dicitis dicunt dixi dixit dixerunt dictum',
'lego':'legere legis legit legimus legitis legunt legi legerunt lectum','scribo':'scribere scripsi scripsit scripserunt scriptum',
'duco':'ducere ducit duxi duxit ductum','mitto':'mittere misit misi missum','habeo':'habere habet habent habui habuit habitum',
'audio':'audire audis audit audimus auditis audiunt audivi audivit auditum','capio':'capere cepi cepit captum captos',
'amo':'amavissent amaveram amaverat amaverunt amatus amata amatum amati amari amabat amabant amans amantem',
'qui2':'quae quod cuius cui quem quam quo qua quos quas quorum quarum quibus','quis':'quid cuius cui quem quo quibus',
'ego':'me mei mihi','tu':'te tui tibi','nos':'nobis nostrum nostri','vos':'vobis vestrum vestri',
'is':'ea id eum eam eius ei eo eos eas eis iis eorum earum','hic':'haec hoc huius huic hunc hanc hac hos has horum harum his',
'licet':'licere licuit','oporteo':'oportet oportere','coepio':'coepi coepit coeperunt','servus':'servos',
'liber2':'libri librum libro libros libris librorum','puer':'pueri puerum puero pueros pueris puerorum',
'ager':'agri agro agrum agros agris agrorum','castra':'castris castrorum','arma':'armis armorum',
'domus':'domi domo domum domos domibus domuum','res':'rei rem re rerum rebus','dies':'diei die diem dies dierum diebus',
'mare':'maris mari maria marium maribus','deus':'dei deo deum di dis deos deorum deis',
'bonus':'bona bonum boni bono bonam bonorum bonis bonos melior melius optimus optimum',
'magnus':'magna magnum magni magno magnam magnorum magnis magnos maior maius maximus maximum',
'malus':'mala malum mali malo peior pessimus','omnis':'omne omnes omnia omnium omnibus','vis':'vim vi vires viribus virium',
'vir':'viri virum viro viros virorum viris','filius':'filii fili filio filium filios filiis filiorum',
'liber':'libera liberum liberi liberam libero liberis','pax':'pacem pacis pace paci',
}
def build():
    source('LICENSE')
    it=dict(x.split(':',1) for x in source('lemmes.it') if ':' in x and not x.startswith('!'))
    fixes=dict(x.split(' ',1) for x in (OUT/'glosse.txt').read_text().splitlines() if x)
    assert len(fixes)==len((OUT/'glosse.txt').read_text().splitlines()), 'Glosse duplicate'
    base=set((OUT/'indice-base.txt').read_text().splitlines())
    originali=base | {'moenia','potior','fruor'} | AGGIUNTE
    wanted=originali.copy()
    # Il prefisso + autorizza un altro significato con la stessa grafia.
    omografi=set()
    for line in (OUT/'estensione.txt').read_text(encoding='utf-8').splitlines():
        k,_,gloss=line.partition(' ')
        if k.startswith('+'):
            k=k[1:]
            omografi.add(k)
        if not k or k in wanted or k in fixes:
            raise ValueError(f'ID duplicato o vuoto in estensione.txt: {k}')
        wanted.add(k)
        if gloss.strip():
            fixes[k]=gloss.strip()
    specific=load_lessons(wanted)
    examples=load_examples()
    passages=load_passages()
    editorial={'fruor':'godere di, beneficiare di','moenia':'mura, fortificazioni','potior':'impadronirsi di, ottenere',
        'pullus':'pulcino, piccolo di animale','pullus2':'scuro, bruno','edo2':'pubblicare, produrre, dare alla luce',
        'exero':'tirare fuori, mostrare','coram':'davanti a, in presenza di','incido':'cadere in, imbattersi in, accadere',
        'praefor':'dire prima, premettere','gravor':'essere gravato, rifiutarsi','adgero':'ammassare, accumulare',
        'turpe':'vergognoso, vergognosamente','cavo':'scavare, incavare','comptus2':'acconciatura, ornamento',
        'praesto2':'a disposizione, presente','liceo':'valere, costare, essere in vendita','fides2':'corde, lira',
        'incesso':'assalire, attaccare','parens':'genitore','ferus':'animale selvatico, belva','gratus':'gradito, grato, riconoscente',
        'situs2':'posizione, luogo, stato di abbandono','mala':'mascella, guancia','senectus2':'vecchio, anziano',
        'consterno2':'ricoprire, lastricare','verso':'girare, rivolgere, esaminare'}
    fixes.update(editorial)
    revised=set()
    for line in (OUT/'revisioni.txt').read_text(encoding='utf-8').splitlines():
        name,gloss=line.split(' ',1)
        if name in revised or name not in wanted or not gloss.strip():
            raise ValueError(f'Revisione non valida o duplicata {name}')
        revised.add(name)
        fixes[name]=gloss
    groups=defaultdict(list)
    cards={}
    # Grammatica è integrata localmente. Zero segnala la frequenza non disponibile.
    for line in source('lemmes.la')+['grammatica|uita|||ae, f.|0']:
        if line.startswith('!') or line.count('|')!=5: continue
        raw,m,stem,supine,g,n=line.split('|')
        k=plain(raw.split('=')[0])
        if k in NOMI_PROPRI: k=k.lower()
        if k not in wanted: continue
        if not re.fullmatch('[a-z]+[0-9]*',k) or 'npr' in g or not n.isdigit() or (not int(n) and k!='grammatica'): continue
        gloss=fixes.get(k) or clean(it.get(k,''))
        if not gloss or (k not in fixes and gloss.startswith(('=', 'vedi ', 'cf. '))): continue
        lemma=re.sub('[0-9]+$','',k).replace('j','i')
        if k.capitalize() in NOMI_PROPRI: lemma=lemma.capitalize()
        if m=='roma' and k in ('roma','julia'):m='uita'
        if k=='oporteo': lemma='oportet'
        if k=='coepio': lemma='coepi'
        stem=plain(stem).replace('j','i')
        forms=set(EXTRA.get(k,'').split())
        card=scheda(k,lemma,m,stem,g)
        pos={'conjunx':'sostantivo m. e f.','plus':'comparativo','en':'interiezione','necesse':'aggettivo indeclinabile'}.get(k,tipo(m,g))
        if k in ('quisque','quisquam','quisquis'):pos='pronome / aggettivo'
        if k in ('tuus','noster','vester','meus','suus'):pos='aggettivo possessivo'
        if k in ('duo','tres','centum','quattuor','quinque','sex','septem','octo','novem','decem','mille'):pos='numerale'
        if k in ('circa','intra'):pos='preposizione / avverbio'
        if k=='dispensator':pos='sostantivo m.'
        if k=='parens':pos='sostantivo m. e f.'
        if k=='plerique':pos='pronome / aggettivo'
        if k=='quantuluscumque':pos='aggettivo'
        if m=='templum' or k=='holus':pos='sostantivo n.'
        if k in ('gratulatio','rubigo'):pos='sostantivo f.'
        if k in ('inquam','quaeso'):pos='verbo'
        if k=='pluo':m='licet'
        if k=='testis':pos='sostantivo m. e f.'
        card=enrich(k,lemma,m,stem,g,pos,card)
        if k in ('roma','julia','lucius','marcus','caesar','titus'):
            for r in card['sections'][0]['rows']:
                r['plural']='—'
                if k=='lucius' and r['label']=='Vocativo':r['singular']='Luci'
        card['examples']=examples.get(k,[])
        card['guide']=help_for(k,pos,card)
        card['grammar']=lessons_for(k,lemma,m,pos,card,specific)
        forms.update(letture(k,card))
        if pos=='verbo':
            forms.update(coniuga(k,lemma,m,stem,plain(supine).replace('j','i'),int(n),card))
        forms.update(w for w in words(card) if w!='—')
        if card.get('infinitive'):forms.add(card['infinitive'])
        known={key(w) for w in forms | {lemma}}
        for example in card['examples']:
            if key(example['focus']) not in known:
                raise ValueError(f"{k} · la forma {example['focus']} richiede una lettura indipendente")
        cards[k]=card
        groups[key(lemma)].append((k,lemma,pos,gloss,int(n),int(k in fixes),sorted(forms-{lemma})))
    # Le nuove analisi possono rendere ambiguo un vecchio rinvio automatico.
    by_form=defaultdict(set)
    for group in groups.values():
        for k,lemma,_,_,_,_,forms in group:
            for term in [lemma,*forms]:by_form[key(term)].add(k)
    lemmas = {row[0]:row[1] for group in groups.values() for row in group}
    for k, alternatives in passage_alternatives(passages,by_form,key,lemmas).items():
        cards[k]['passageAlternatives'] = alternatives
    ranked=sorted(groups,key=lambda a:(-max(r[4] for r in groups[a]),a))
    data=[r for a in ranked for r in sorted(groups[a],key=lambda r:(-r[4],r[0])) if r[0] in wanted]
    included={r[0] for r in data}
    assert included==wanted, wanted-included
    assert not set(examples)-included, set(examples)-included
    chosen={key(r[1]) for r in data}
    for spelling,group in groups.items():
        additions={r[0] for r in group if r[0] not in originali}
        # Ogni nuova grafia ha una sola voce principale, salvo voci storiche.
        expected=1 if len(additions)==len(group) else 0
        if len(additions-omografi)!=expected:
            raise ValueError(f'Controllare omografi in estensione.txt per {spelling}: {sorted(additions)}')
    assert len(chosen)>=10000, 'Archivio incompleto'
    missing=included-set(examples)-set(passages)
    print('Esempi italiani',len(examples),'Passi',len(passages),'Senza esempi',len(missing),sorted(missing)[:20])
    assert not missing, 'Esempi mancanti'
    assert set(passages)<=included
    ranked_data=sorted(data,key=lambda r:(-r[4],r[0]))
    frequent=set(list(dict.fromkeys(key(r[1]) for r in ranked_data))[:1000])
    for k,lemma,pos,*_ in ranked_data:
        if key(lemma) not in frequent:continue
        if not examples.get(k) or (pos=='verbo' and not specific.get(k)):
            raise ValueError(f'Primi mille, esempio o costrutto mancante per {k}')
    print('Gruppi candidati',len(ranked),'scelti',len(chosen),'record',len(data),'glosse locali',sum(r[5] for r in data))
    db=sqlite3.connect(':memory:')
    db.executescript("""
    CREATE TABLE voci(id TEXT PRIMARY KEY, lemma TEXT NOT NULL, categoria TEXT, italiano TEXT NOT NULL,
                      frequenza INTEGER, glossa_locale INTEGER, chiave TEXT NOT NULL,
                      prima_it TEXT NOT NULL, marcata TEXT NOT NULL);
    CREATE TABLE indice(lingua TEXT, chiave TEXT, tipo INTEGER, voce TEXT REFERENCES voci(id),
                        testo TEXT, PRIMARY KEY(lingua,chiave,tipo,voce)) WITHOUT ROWID;
    CREATE INDEX per_voce ON indice(voce,lingua,tipo);
    CREATE TABLE schede(voce TEXT PRIMARY KEY REFERENCES voci(id), contenuto TEXT NOT NULL);
    CREATE TABLE metadati(nome TEXT PRIMARY KEY, valore TEXT);
    """)
    db.executemany('INSERT INTO metadati VALUES (?,?)',[
      ('lemmi',str(len(chosen))),
      ('fonte','Collatinus, Yves Ouvrard 2011–2017, lemmes.la e lemmes.it, v1, 2017-04-04'),
      ('url','https://github.com/biblissima/collatinus/tree/master/bin/data'),
      ('licenza','GPL-3.0, adattamento locale 2026-12-13. Vedi fonti/collatinus/LICENSE'),
      ('stato','Bozza, nessuna validazione filologica completa')])
    with (OUT/'lemmi.csv').open('w',newline='',encoding='utf-8-sig') as f:
        csvout=csv.writer(f)
        csvout.writerow(['id','lemma','categoria','italiano','frequenza','glossa_locale','chiave','forme_sperimentali','guida','frasi_italiane','passo_ls','grammatica'])
        for k,lemma,pos,g,n,local,forms in data:
            row=(k,lemma,pos,g,n,local,key(lemma))
            csvout.writerow([*row,' '.join(forms),cards[k]['guide'],len(cards[k]['examples']),passages.get(k,{}).get('ref',''),' / '.join(n['title'] for n in cards[k]['grammar'])])
            db.execute('INSERT INTO voci VALUES(?,?,?,?,?,?,?,?,?)',(*row,key(g.split(', ')[0],'it'),QUANTITA.get(k,'')))
            if k in cards:
                db.execute('INSERT INTO schede VALUES(?,?)',(k,json.dumps(cards[k],ensure_ascii=False,separators=(',',':'))))
            for lang,t,terms in [('la',0,[lemma]),('la',1,forms),('it',0,italiano(g)),('it',2,ITALIANE.get(k,'').split())]:
                db.executemany('INSERT OR IGNORE INTO indice VALUES(?,?,?,?,?)',[(lang,key(x,lang),t,k,x) for x in terms])
    print(db.execute('SELECT lingua,tipo,count(distinct chiave) FROM indice GROUP BY lingua,tipo').fetchall())
    casi=[dict(label=k,why=q,latin=la,italian=it,focus=token) for k,q,la,it,token in CASI_PRATICI]
    cases_json=json.dumps(casi,ensure_ascii=False,separators=(',',':'))
    db.execute("INSERT INTO metadati VALUES (?,?)",('casi',cases_json))
    # Senza statistiche SQLite può scorrere tutte le forme latine a ogni apertura.
    db.execute('ANALYZE indice')
    italian_json=install_italian(db,key,italiano)
    db.commit()
    with sqlite3.connect(OUT/'dizionario.sqlite') as disk: db.backup(disk)
    disk.close()
    if (ROOT/'strumenti/modello.html').exists():
        template=(ROOT/'strumenti/modello.html').read_text().replace('/*ITALIANO*/',italian_json)
        web=[[*row,list(dict.fromkeys(key(x,'it') for x in italiano(row[3]))),
               ITALIANE.get(row[0],'').split(),QUANTITA.get(row[0],'')] for row in data]
        payload=json.dumps(web,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
        (ROOT/'Dizionario.html').write_text(template.replace('/*TOTALE*/',format(len(chosen), ',').replace(',', '.')).replace('/*CASI*/',cases_json).replace('/*DATI*/',payload).replace('/*SCHEDE*/',json.dumps({r[0]:cards[r[0]] for r in data},ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')).replace('/*PASSI*/',json.dumps(passages,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')))
    db.close()

if __name__=='__main__': build()

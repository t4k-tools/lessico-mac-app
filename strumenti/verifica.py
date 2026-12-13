"""Verifica il conteggio e i collegamenti del dizionario ricostruito."""
import csv
import json
import sqlite3
from genera import OUT, ROOT, key

db=sqlite3.connect((OUT/'dizionario.sqlite').as_uri()+'?mode=ro',uri=True)
q=db.execute
assert q('PRAGMA integrity_check').fetchall()==[('ok',)]
assert not q('PRAGMA foreign_key_check').fetchall()
assert q('SELECT count(DISTINCT chiave) FROM voci').fetchone()[0]>=10000
assert not q("SELECT id FROM voci WHERE trim(italiano)='' OR trim(lemma)=''").fetchall()
assert not q("SELECT id FROM voci EXCEPT SELECT voce FROM indice WHERE lingua='it'").fetchall()
assert not q("SELECT id FROM voci EXCEPT SELECT voce FROM indice WHERE lingua='la' AND tipo=0").fetchall()
assert q("SELECT 1 FROM sqlite_stat1 WHERE tbl='indice' AND idx='per_voce'").fetchone()
def cerca(s,lang):
    return {r[0] for r in q('SELECT voce FROM indice WHERE lingua=? AND chiave=?',(lang,key(s,lang)))}
for lang,pairs in [
    ('la','amāvī:amo sum:sum tuli:fero ROSAE:rosa fuerunt:sum est:sum amavissent:amo fecit:facio puellae:puella regis:rex urbibus:urbs jus:jus ius:jus uideo:video vīdeo:video liber:liber liber:liber2 malum:malum malum:malum2 bibliothecae:bibliotheca careo:careo'),
    ('it','città:urbs citta:civitas amare:amo amare:diligo libro:liber2 ragazza:puella guerra:bellum morte:mors essere:sum cavallo:equus re:rex virtù:virtus casa:domus pace:pax acqua:aqua alleanza:foedus2 nove:novem biblioteca:bibliotheca')]:
    for test in pairs.split():
        w,k=test.split(':')
        assert k in cerca(w,lang),(lang,w,cerca(w,lang))
assert 'oppugno' not in cerca('città','it')
assert 'libra' not in cerca('libro','it')
with (OUT/'lemmi.csv').open(encoding='utf-8-sig',newline='') as f:
    rows=list(csv.DictReader(f))
page=(ROOT/'Dizionario.html').read_text()
data=json.loads(page.split('const data=',1)[1].split(';\nconst $=',1)[0])
assert len(data)==len(rows)==q('SELECT count(*) FROM voci').fetchone()[0]
assert {(r[0],r[1],r[3]) for r in data}=={(r['id'],r['lemma'],r['italiano']) for r in rows}==set(q('SELECT id,lemma,italiano FROM voci'))
print('OK. Lemmi, omografi inclusi, glosse locali:', q('SELECT count(distinct chiave),count(*),sum(glossa_locale) FROM voci').fetchone())
print('Chiavi distinte per lingua e tipo:',q('SELECT lingua,tipo,count(distinct chiave) FROM indice GROUP BY lingua,tipo').fetchall())

from didattica import load_passages, passage_alternatives
from collections import defaultdict
import re
passages=load_passages()
cards={k:json.loads(c) for k,c in q('SELECT voce,contenuto FROM schede')}
assert set(cards)=={r[0] for r in data}
assert set(passages)<=set(cards)
def embedded(name):
    return json.loads(page.split('const '+name+'=',1)[1].split(';\n',1)[0])
assert embedded('cards')==cards and embedded('passages')==passages
assert embedded('cases')==json.loads(q("SELECT valore FROM metadati WHERE nome='casi'").fetchone()[0])
assert len(embedded('cases'))==6
index=defaultdict(set)
for k,f in q("SELECT voce,chiave FROM indice WHERE lingua='la'"):index[k].add(f)
for k,c in cards.items():
    assert c['guide'].strip() and (c['examples'] or k in passages),k
    assert len({t['title'] for t in c['sections']})==len(c['sections']),k
    for ex in c['examples']:
        assert ex['italian'] and ex['why'] and ex['label'],k
    for ex in c['examples']+([passages[k]] if k in passages else []):
        assert key(ex['focus']) in index[k],(k,ex['focus'])
        assert key(ex['focus']) in {key(w) for w in re.findall(r'[^\W\d_]+',ex['latin'])},k
    for table in c['sections']:
        for row in table['rows']:
            for word in (row['singular'],row['plural']):
                assert word=='—' or key(word) in index[k],(k,word)
assert all(cards[k]['examples'] for k, in q('SELECT id FROM voci ORDER BY frequenza DESC,id LIMIT 200'))
assert all(cards[k]['sections'] for k, in q("SELECT id FROM voci WHERE categoria LIKE 'sostantivo%'"))
assert cards['qui2']['sections'][0]['rows'][3]['singular']=='quem'
assert cards['hic']['sections'][1]['rows'][2]['singular']=='huic'
assert cards['insidiae']['sections'][0]['rows'][1]['plural']=='insidiarum'
assert cards['utor']['infinitive']=='uti'
print('Schede con tabelle, paradigmi, esempi tradotti, frasi distinte, passi, passi diretti:',
      sum(bool(c['sections']) for c in cards.values()),sum(bool(c['paradigm']) for c in cards.values()),
      sum(bool(c['examples']) for c in cards.values()),len({e['latin'] for c in cards.values() for e in c['examples']}),
      len(passages),sum(p['direct'] for p in passages.values()))

# Gli omografi di Collatinus devono mantenere note separate anche a parità di grafia.
from grammatica import load_lessons, BASE, CHAPTERS, BOLOGNA
specific=load_lessons(set(cards))
links={BASE+path for path in CHAPTERS.values()}|{BOLOGNA,'https://logeion.org/insuper','https://www.alatius.com/ls/index.php?l=jussus'}
for row in rows:
    k=row['id']
    lessons=cards[k]['grammar']
    assert lessons and len({n['title'] for n in lessons})==len(lessons),k
    assert row['grammatica']==' / '.join(n['title'] for n in lessons),k
    for n in lessons:
        assert n['rule'].strip() and n['title'].strip() and n['source'] and n['url'] in links,k
        assert '—' not in n['rule'] and bool(n['latin'])==bool(n['italian']),k
for k,pos in q("SELECT id,categoria FROM voci WHERE categoria LIKE 'sostantivo%'"):
    rows=cards[k]['sections'][0]['rows']
    if pos=='sostantivo n.':
        for number in ('singular','plural'):
            assert rows[0][number]==rows[3][number]==rows[4][number],(k,number)
    if any(n['title'].endswith(' · il neutro') for n in cards[k]['grammar']):
        assert pos=='sostantivo n.',k
assert 'holus' in cerca('ortaggio','it')
assert q("SELECT categoria FROM voci WHERE id='gratulatio'").fetchone()==('sostantivo f.',)
def refs(k):
    return {n['source'].split('§ ')[-1] for n in cards[k]['grammar']}
assert '413' in refs('cum') and '546' not in refs('cum')
assert '546' in refs('cum2') and '413' not in refs('cum2')
assert '580' in refs('dico2') and '580' not in refs('dico')
assert '305' in refs('qui2') and '305' not in refs('qui')
assert '410' in refs('utor') and '564' in refs('timeo') and '373' in refs('sum')
assert any('regem' in item['rule'] for item in cards['rex']['grammar'])
assert any(n['url']==BOLOGNA for n in cards['ut']['grammar'])
print('Grammatica. Voci, voci con note specifiche, approfondimenti, fonti distinte:',
      len(cards),len(specific),sum(len(c['grammar']) for c in cards.values()),
      len({n['url'] for c in cards.values() for n in c['grammar']}))

# Verifica nel verso della ricerca. Le voci negli esempi non alimentano l'indice.
from letture import ITALIANE, QUANTITA, PASSIVO
from genera import italiano
terms=defaultdict(set)
for word, name in q("SELECT chiave,voce FROM indice WHERE lingua='la'"):
    terms[word].add(name)
alternatives=passage_alternatives(passages,terms,key,{r[0]:r[1] for r in data})
assert {k:c['passageAlternatives'] for k,c in cards.items() if 'passageAlternatives' in c}==alternatives
print('Passi con avviso di ambiguità:',len(alternatives))
# Un passo senza traduzione deve offrire un aiuto anche oltre la forma cercata.
for name, passage in passages.items():
    if cards[name]['examples']:
        continue
    tokens={key(w) for w in re.findall(r'[^\W\d_]+',passage['latin'])}
    tokens.discard(key(passage['focus']))
    assert any(terms.get(w,set())-{name} for w in tokens), (name,'glossario vuoto')
for name, lemma, _, gloss, _, _, forms, it, aliases, marked in data:
    c=cards[name]
    available={key(r[n]) for t in c['sections'] for r in t['rows'] for n in ('singular','plural') if r[n]!='—'}
    if c.get('infinitive'):available.add(key(c['infinitive']))
    available.update(c.get('additional',{}))
    assert {key(w) for w in forms} <= available,(name,set(map(key,forms))-available)
    assert name in terms[key(lemma)]
    assert set(it)=={key(t,'it') for t in italiano(gloss)}
    assert aliases==ITALIANE.get(name,'').split() and marked==QUANTITA.get(name,'')
    for item in c['examples']+c['grammar']:
        unknown=[w for w in re.findall(r'[^\W\d_]+',item['latin']) if not terms.get(key(w))]
        assert not unknown,(name,unknown,item['latin'])
    if name in passages and not passages[name]['direct']:
        assert (terms[key(passages[name]['focus'])]=={name}) == (name not in alternatives)
    if name in PASSIVO:
        expected=c['sections'][0]['rows'][1]['plural'][:-2]+'e'
        assert 'Imperativo presente · 2ª persona plurale' in c['additional'][key(expected)]
assert terms[key('victis')]=={'vinco'} and 'imperatum' not in passages
assert not terms.get(key('auditie')) and 'audio' in terms[key('audite')]
assert not terms.get('ossum') and not terms.get('cordum')
assert 'ego' in terms['mecum'] and 'inquam' in terms['inquit']
assert 'non è forse' in q("SELECT italiano FROM voci WHERE id='nonne'").fetchone()[0]
assert q("SELECT valore FROM metadati WHERE nome='lemmi'").fetchone()[0]==str(len({key(r[1]) for r in data}))
assert '/*TOTALE*/' not in page
print('OK. Indice inverso, forme delle frasi, collegamenti dei passi e omografi.')

# Gli stessi collegamenti devono aprire le stesse accezioni in entrambe le versioni.
it_data=embedded('italian')
articles={k:json.loads(s) for k,s in q('SELECT lemma,contenuto FROM italiano')}
assert articles==it_data['articles']
assert all(a['word']==k and a['senses'] and a['url'].startswith('https://') and
           all(s['text'] and s['label'] for s in a['senses']) for k,a in articles.items())
glosses={part for row in data for part in row[3].split(', ')}
assert set(it_data['links'])==glosses
links={g:[[],False] for g in glosses}
for label,k,exact in q('SELECT testo,lemma,diretta FROM traduzioni ORDER BY testo,posizione'):
    links[label][0].append(k)
    links[label][1]=bool(exact)
assert links==it_data['links']
assert all(len(keys)==1 for keys,exact in links.values() if exact)
assert links['nessuno']==[['nessuno'],True] and 'ne ipse unus' in articles['nessuno']['origin']
assert {'nemo','nullus'}<=cerca('nessuno','it')
assert links['voler bene']==[['voler bene'],True]
assert links['e']!=links.get('è')
print('OK. Italiano, schede e collegamenti verificati:',len(articles),len(links))

from italiano import target
from tempfile import TemporaryDirectory
from pathlib import Path
assert set(q('SELECT chiave,grafia,lemma FROM titoli_it'))=={(key(w,'it'),target(w).lower(),w) for w in articles}
assert it_data['spellings']=={r[0]:[target(w).lower() for w in italiano(r[3])] for r in data}
for w in ('questore','si','sì','se','sé','alquanto','gravido','prole','sradicare','vitreo'):
    assert links[w]==[[w],True],w
for w in ('si','se'):
    assert articles[w]['senses'][-1]['origin'] and articles[w]['senses'][-1]['url'].startswith('https://')
with TemporaryDirectory() as folder:
    file=Path(folder)/'passi.tsv'
    line='fero\tn1\tfero\tAutore\tauxilium fero\tfero\t1\n'
    for invalid in [line,'errore\n',line.replace('fero','dico').replace('n1','nn'),
                    'dico\tn2\tdico\tAutore\tdicunt\tdic\t0\n','dico\tn2\tdico\tAutore\tdico\tdico\t2\n']:
        file.write_text(line+invalid,encoding='utf-8')
        try: load_passages(file)
        except ValueError as e: assert ':2 ' in str(e)
        else: raise AssertionError(invalid)
print('OK. Titoli e grafie, omografi e rifiuto dei passi corrotti o duplicati.')

# Distinguere le schede omografe e il numero di grafie latine effettivamente coperte.
ranked=list(q("SELECT id,chiave,categoria FROM voci ORDER BY frequenza DESC,id"))
frequent=set(list(dict.fromkeys(t for _,t,_ in ranked))[:1000])
priority=[(k,pos) for k,t,pos in ranked if t in frequent]
assert len(frequent)==1000
for k,pos in priority:
    assert cards[k]['examples'] and cards[k]['grammar'],k
    if pos=='verbo':assert specific.get(k),k
assert all(keys for keys,direct in links.values()),'Traduzione senza collegamento'
assert all(a['origin'].strip() and not re.match(r'^vedi\b',a['origin'].strip(),re.I)
           for a in articles.values()),'Etimologia mancante o rinvio isolato'
assert all(not a.get('originURL') or a['originURL'].startswith('https://it.wiktionary.org/wiki/')
           for a in articles.values())
for text in ['fornire','sistemare','invece','recarsi a','calamità','e non','tribunato','a malincuore']:
    assert links.get(text)==[[text],True] or (text=='calamità' and links.get('la calamità')==[[text],True]),text
assert 'tribunat' not in glosses and 'manipolalo' not in glosses
print('Prime grafie, schede, verbi, esempi distinti:',len(frequent),len(priority),
      sum(pos=='verbo' for _,pos in priority),len({e['latin'] for k,_ in priority for e in cards[k]['examples']}))


# La scheda non deve perdere una lettura quando due tempi o funzioni coincidono.
for name,c in cards.items():
    for form, labels in c.get('additional',{}).items():
        assert form in index[name] and labels and len(set(labels))==len(labels),(name,form)
def readings(name,form):
    c=cards[name]
    titles={t['title'] for t in c['sections'] for r in t['rows']
            if key(form) in (key(r['singular']),key(r['plural']))}
    return titles | {s.split(' · ')[0] for s in c.get('additional',{}).get(key(form),[])}
assert readings('amo','amaverit')=={'Indicativo futuro anteriore','Congiuntivo perfetto'}
assert readings('lego','legendum')=={'Gerundio','Gerundivo'}
assert readings('amo','amatum')=={'Supino in -um','Participio perfetto passivo'}
assert readings('capio','capiam')=={'Indicativo futuro','Congiuntivo presente'}
assert readings('proficiscor','proficiscere')=={'Imperativo presente deponente'}
for pair in ('datur:do diceretur:dico2 aperuisset:aperio stabat:sto sedentem:sedeo '
             'legentibus:lego lectarum:lego allata:adfero attulisset:adfero referret:refero '
             'euntium:eo abisse:abeo adesset:adsum abessent:absum profuerit:prosum '
             'morituri:morior moreretur:morior secutis:sequor ausi:audeo cubuit:cubo '
             'praestitit:praesto nosse:nosco audierat:audio audisti:audio scitote:scio '
             'quicquid:quisquis millia:mille nil:nihil seu:sive dein:deinde').split():
    word,name=pair.split(':')
    assert name in terms[key(word)],pair
for word,name in [('sumens','sum'),('mortuurus','morior'),('facitur','facio'),('sequebat','sequor'),
                  ('vincetur','vivo'),('cubavit','cubo'),('fuerit','fero'),('poturus','possum')]:
    assert name not in terms[key(word)],(word,name)
print('OK. Flessione, omografie e forme escluse.')

# Il conteggio delle grafie è indipendente dal numero di schede.
assert cerca('acer','la')=={'acer','acer2'}
assert 'acer' in cerca('acris','la') and 'acer2' not in cerca('acris','la')
assert 'acer2' in cerca('aceris','la') and 'acer' not in cerca('aceris','la')
assert cerca('acero','it')=={'acer2'}
assert {'intra','intro'}<=cerca('intra','la')
assert all(cards[k]['cases']==['ACC'] for k in ('circa','prope','intra','erga'))
assert cards['jussus']['sections'][0]['rows'][-1]['singular']=='iussu'
assert {key('iussus'),key('iussu')}==index['jussus']
for pair in 'interfuit:intersum inest:insum iniit:ineo introire:introeo ambabus:ambo binos:bini trecentas:trecenti quingenta:quingenti octingentis:octingenti aceris:acer2'.split():
    word,k=pair.split(':')
    assert k in cerca(word,'la'),pair
assert all(links[w]==[[w],True] for w in ('acero','entro','frequente','partecipare','chiesa','trecento'))
total=q('SELECT count(DISTINCT chiave) FROM voci').fetchone()[0]
assert format(total,',').replace(',','.')+' lemmi · Latino e italiano' in page
print('OK. Crescita del lessico, omografi e totale dinamico.')

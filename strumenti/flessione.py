"""Forme verbali per i due indici offline. I temi provengono dal lessico, mai dagli esempi."""
from forme import end, norm, verb
from letture import IRREGOLARI, PASSIVO, SCUOLA

PERSONE = 'm s t mus tis nt'
PASSIVE = 'r ris tur mur mini ntur'
CLASSI = {'amo':1, 'imitor':1, 'do':1, 'moneo':2, 'uereor':2,
          'lego':3, 'dico':3, 'edo':3, 'sequor':3, 'capio':5, 'facio':5,
          'patior':5, 'morior':5, 'audio':4, 'scio':4, 'potior':4}
DEPONENTI = {'imitor','uereor','sequor','patior','morior','potior'}
SEMIDEPONENTI = {'soleo','audeo','gaudeo','fido','confido','diffido'}
# Anche verbi con più costruzioni, per i quali WORDS non dà un tipo univoco.
TRANSITIVI = PASSIVO | set("""
ago peto credo quaero relinquo gero reddo trado ostendo traho constituo sumo premo verto perdo
solvo concedo metuo statuo emo impono fallo exigo posco vendo consulo committo tego decerno
frango tango promitto jungo permitto omitto sino cano laedo remitto divido repeto opprimo
tribuo tendo claudo spargo converto instituo fundo2 rumpo bibo gigno propono restituo instruo veho
judico nego muto juvo adjuvo specto postulo spero opto occupo curo tempto exspecto oro accuso
supero jacto revoco agito excito recito vito recuso libero ignoro memoro nomino habeo debeo
timeo moveo retineo prohibeo misceo sustineo exerceo possideo impleo torqueo obtineo recipio
rapio eripio excipio efficio interficio suscipio respicio excutio sentio invenio impedio scio
nescio do facio conscribo intellego diligo plecto jubeo circumdo oppugno nuntio flecto
praesto spolio vestio permoveo interpono exploro saluto exorno monstro lacero impingo
colloco nudo offundo adgnosco cognosco agnosco despicio percipio propono censeo pono
depono appello nomino trado impero diligo comedo edo exedo servo aestimo existimo
""".split())

PRESENTE = {
    'ns':'nominativo o vocativo singolare, anche accusativo neutro singolare',
    'ntis':'genitivo singolare o accusativo plurale maschile o femminile',
    'nti':'dativo singolare o ablativo singolare con valore aggettivale',
    'ntem':'accusativo singolare maschile o femminile',
    'nte':'ablativo singolare',
    'ntes':'nominativo, accusativo o vocativo plurale maschile o femminile',
    'ntia':'nominativo, accusativo o vocativo plurale neutro',
    'ntium':'genitivo plurale',
    'ntibus':'dativo o ablativo plurale',
}
AGGETTIVO = {
    'us':'nominativo maschile singolare', 'e':'vocativo maschile singolare',
    'a':'nominativo, vocativo o ablativo femminile singolare oppure nominativo, accusativo o vocativo neutro plurale',
    'um':'accusativo maschile singolare o nominativo, accusativo o vocativo neutro singolare',
    'i':'genitivo singolare maschile o neutro oppure nominativo o vocativo plurale maschile',
    'ae':'genitivo o dativo singolare femminile oppure nominativo o vocativo plurale femminile',
    'o':'dativo o ablativo singolare maschile o neutro', 'am':'accusativo femminile singolare',
    'orum':'genitivo plurale maschile o neutro', 'arum':'genitivo plurale femminile',
    'is':'dativo o ablativo plurale', 'os':'accusativo maschile plurale', 'as':'accusativo femminile plurale',
}
GERUNDIO = {'i':'genitivo', 'o':'dativo o ablativo', 'um':'accusativo'}


def coniuga(k, lemma, model, perfect, supine, frequency, card):
    tables = card['sections']
    additional = card.setdefault('additional', {})
    forms = set()
    dep = model in DEPONENTI
    trans = (card.get('kind')=='TRANS' or k in TRANSITIVI or model=='fero') and not dep and k not in SEMIDEPONENTI
    expanded = frequency>=100 or k in SCUOLA or model not in CLASSI or dep or trans

    def mark(word, label):
        forms.add(word)
        labels = additional.setdefault(norm(word), [])
        if label not in labels:
            labels.append(label)

    def nominal(base, title, endings=AGGETTIVO):
        for suffix, cases in endings.items():
            mark(base+suffix, title+' · '+cases)

    def table(title, words):
        if not any(t['title']==title for t in tables):
            tables.append(verb(title, words))

    def variants(title, words):
        for i, word in enumerate(words):
            mark(word, f'{title} · {i%3+1}ª persona '+('singolare' if i<3 else 'plurale'))

    def perfect_system(stem, alternate=False):
        emit = variants if alternate else table
        emit('Indicativo perfetto', end(stem,'i isti it imus istis erunt'))
        emit('Indicativo piuccheperfetto', end(stem+'era',PERSONE))
        emit('Indicativo futuro anteriore', end(stem,'ero eris erit erimus eritis erint'))
        emit('Congiuntivo perfetto', end(stem+'eri',PERSONE))
        emit('Congiuntivo piuccheperfetto', end(stem+'isse',PERSONE))
        mark(stem+'isse','Infinito perfetto attivo')
        mark(stem+'ere','Indicativo perfetto · 3ª persona plurale, variante di '+stem+'erunt')
        # Allen & Greenough §181. Con -īv- si perde v, davanti a st/ss si contrae anche ii.
        if alternate or model=='eo' or k in ('odi','memini','coepio') or not expanded:
            return
        if stem.endswith(('av','ev','iv','nov')) or stem+'v' in perfect.split(','):
            short=stem[:-1] if stem.endswith('v') else stem
            mark(short+'sti','Indicativo perfetto · 2ª persona singolare, forma contratta')
            mark(short+'stis','Indicativo perfetto · 2ª persona plurale, forma contratta')
            mark(short+'sse','Infinito perfetto attivo · forma contratta')
            variants('Congiuntivo piuccheperfetto',end(short+'sse',PERSONE))
            if stem==short:
                # Le forme in -ieram, -ierunt ecc. sono già nella tabella.
                return
            link=short+'e' if short.endswith('i') else short
            mark(link+'runt','Indicativo perfetto · 3ª persona plurale, forma ridotta')
            variants('Indicativo piuccheperfetto',end(link+'ra',PERSONE))
            variants('Indicativo futuro anteriore',end(link,'ro ris rit rimus ritis rint'))
            variants('Congiuntivo perfetto',end(link+'ri',PERSONE))
            if stem.endswith('iv'):
                mark(short+'isse','Infinito perfetto attivo')
                variants('Congiuntivo piuccheperfetto',end(short+'isse',PERSONE))
                for suffix,person in [('i','1ª persona singolare'),('it','3ª persona singolare'),('imus','1ª persona plurale')]:
                    mark(short+suffix,'Indicativo perfetto · '+person)

    def system(imp, future, sub, imperfect_sub, voice='', current=None, alternate=False):
        emit = variants if alternate else table
        endings = PASSIVE if voice else PERSONE
        if current:
            emit('Indicativo presente'+voice,current)
        emit('Indicativo imperfetto'+voice,end(imp,endings))
        emit('Indicativo futuro'+voice,future)
        emit('Congiuntivo presente'+voice,end(sub,endings))
        emit('Congiuntivo imperfetto'+voice,end(imperfect_sub,endings))

    def generate():
        if k in ('odi','memini','coepio'):
            perfect_system({'odi':'od','memini':'memin','coepio':'coep'}[k])
            return
        if k=='aio':
            variants('Indicativo imperfetto',end('aieba',PERSONE))
            mark('ais','Indicativo presente · 2ª persona singolare')
            return
        if model=='licet' or k=='oporteo':
            for tense, suffix in [('Indicativo presente','t'),('Indicativo imperfetto','bat'),
                                  ('Indicativo futuro','bit'),('Congiuntivo presente','at'),
                                  ('Congiuntivo imperfetto','ret')]:
                if k!='pluo':
                    mark(lemma[:-1]+suffix,tense+' impersonale · 3ª persona singolare')
            if perfect and k!='pluo':
                mark(perfect+'it','Indicativo perfetto impersonale · 3ª persona singolare')
            return
        if model=='inv':
            return
        if k=='prosum':
            card['infinitive']='prodesse'
            table('Indicativo presente','prosum prodes prodest prosumus prodestis prosunt'.split())
        inf = card.get('infinitive')
        perf = next((t for t in tables if t['title']=='Indicativo perfetto'),None)
        if not dep and k not in SEMIDEPONENTI:
            if perf:
                perfect_system(perf['rows'][0]['singular'][:-1])
            elif perfect:
                perfect_system(perfect.split(',')[0])
        if model in ('sum','absum','prosum'):
            prefix = lemma[:-3]
            base = 'prod' if k=='prosum' else prefix
            system(base+'era',end(base,'ero eris erit erimus eritis erunt'),prefix+'si',base+'esse')
            nominal(prefix+'futur','Participio futuro')
            mark(base+'esto','Imperativo futuro · 2ª o 3ª persona singolare')
            mark(base+'estote','Imperativo futuro · 2ª persona plurale')
            mark(prefix+'sunto','Imperativo futuro · 3ª persona plurale')
            if k=='sum':
                variants('Congiuntivo imperfetto',end('fore',PERSONE))
            if k in ('adsum','absum'):
                perfect_system('affu' if k=='adsum' else 'abfu',True)
            return
        if k in ('possum','volo','nolo','malo'):
            imp, fut, sub = IRREGOLARI[k]
            system(imp,fut.split(),sub,inf)
            if k in ('volo','nolo'):
                nominal('vole' if k=='volo' else 'nole','Participio presente',PRESENTE)
            return
        if model=='fio':
            r=lemma[:-1]
            system(r+'eba',end(r,'am es et emus etis ent'),r+'a',r+'ere')
            return
        if model=='eo':
            r=lemma[:-2]
            system(r+'iba',end(r,'ibo ibis ibit ibimus ibitis ibunt'),r+'ea',inf)
            if k in ('queo','nequeo'):
                return
            main=perf['rows'][0]['singular'][:-1]
            for stem in perfect.split(','):
                if stem!=main:
                    perfect_system(stem,True)
            mark(r+'isse','Infinito perfetto attivo')
            variants('Congiuntivo piuccheperfetto',end(r+'isse',PERSONE))
            mark(r+'isti','Indicativo perfetto · 2ª persona singolare')
            mark(r+'istis','Indicativo perfetto · 2ª persona plurale')
            mark(r+'iens','Participio presente · '+PRESENTE['ns'])
            nominal(r+'eu','Participio presente',{s:c for s,c in PRESENTE.items() if s!='ns'})
            nominal(r+'eund','Gerundio',GERUNDIO)
        elif model=='fero':
            for r in ([lemma[:-1],'affer'] if k=='adfero' else [lemma[:-1]]):
                alt = r=='affer'
                system(r+'eba',end(r,'am es et emus etis ent'),r+'a',r+'re',alternate=alt)
                system(r+'eba',end(r,'ar eris etur emur emini entur'),r+'a',r+'re',' passivo',
                       end(r,'or ris tur imur imini untur'),alt)
                mark(r+'ri','Infinito presente passivo')
                mark(r,'Imperativo presente · 2ª persona singolare')
                mark(r+'te','Imperativo presente · 2ª persona plurale')
                nominal(r+'e','Participio presente',PRESENTE)
                nominal(r+'end','Gerundio',GERUNDIO)
                nominal(r+'end','Gerundivo')
            if k=='adfero':
                perfect_system('attul',True)
            if k=='refero':
                perfect_system('retul',True)
        elif model in CLASSI:
            cls=CLASSI[model]
            stem=lemma[:-2] if dep else lemma[:-1]
            if cls in (2,4,5):
                stem=stem[:-1]
            base=stem+{1:'a',2:'e',3:'e',4:'ie',5:'ie'}[cls]
            nominal(base,'Participio presente',PRESENTE)
            nominal(base+'nd','Gerundio',GERUNDIO)
            if trans or k in ('utor','fruor','fungor','potior','vescor'):
                nominal(base+'nd','Gerundivo')
            if model=='edo':
                short=stem[:-1]+'s'
                mark(short+'se','Infinito presente · variante di '+inf)
                variants('Congiuntivo imperfetto',end(short+'se',PERSONE))
                for suffix,person in [('','2ª persona singolare'),('t','3ª persona singolare'),('tis','2ª persona plurale')]:
                    mark(short+suffix,'Indicativo presente · '+person)
            if not inf and lemma.endswith('orior'):
                inf=stem+'iri'
                table('Indicativo presente deponente',end(stem,'ior eris itur imur imini iuntur'))
                card['infinitive']=inf
            if k=='reor':
                inf='reri'
                card['infinitive']=inf
                table('Indicativo presente deponente','reor reris retur remur remini rentur'.split())
            if inf:
                sub=stem+{1:'e',2:'ea',3:'a',4:'ia',5:'ia'}[cls]
                rad=stem+('i' if cls in (4,5) else '')
                long=cls in (1,2)
                active_inf=stem+{1:'are',2:'ere',3:'ere',4:'ire',5:'ere'}[cls]
                if lemma.endswith('orior') and k!='adorior':
                    active_inf=stem+'ere'
                if not dep:
                    future=end(base,'bo bis bit bimus bitis bunt') if long else end(rad,'am es et emus etis ent')
                    system(base+'ba',future,sub,active_inf)
                if dep or (trans and model!='facio'):
                    future=end(base,'bor beris bitur bimur bimini buntur') if long else end(rad,'ar eris etur emur emini entur')
                    if dep:
                        system(base+'ba',future,sub,active_inf,' deponente')
                    else:
                        pres=tables[0]['rows']
                        current=[pres[0]['singular']+'r',active_inf[:-2]+'ris',pres[2]['singular']+'ur',
                                 pres[0]['plural'][:-1]+'r',pres[1]['plural'][:-3]+'mini',pres[2]['plural']+'ur']
                        system(base+'ba',future,sub,active_inf,' passivo',current)
                        mark(stem+'i' if cls in (3,5) else active_inf[:-2]+'ri','Infinito presente passivo')
                if dep:
                    mark(active_inf,'Imperativo presente deponente · 2ª persona singolare')
                    mark(tables[0]['rows'][1]['plural'],'Imperativo presente deponente · 2ª persona plurale')
                elif model=='scio':
                    mark(stem+'ito','Imperativo futuro · 2ª o 3ª persona singolare')
                    mark(stem+'itote','Imperativo futuro · 2ª persona plurale')
                else:
                    singular=active_inf[:-2]
                    if model in ('dico','facio'):
                        singular=singular[:-1]
                    mark(singular,'Imperativo presente · 2ª persona singolare')
                    mark(tables[0]['rows'][1]['plural'][:-2]+'e','Imperativo presente · 2ª persona plurale')
        else:
            return

        stems = supine.split(',') if supine else []
        parts=card['paradigm'].split(' · ')
        if not stems and len(parts)==5:
            stems=[parts[3][:-2]]
        if not stems and model=='imitor':
            stems=[lemma[:-2]+'at']
        if k=='adfero':
            stems.append('allat')
        for root in dict.fromkeys(stems):
            if not root.isalpha():
                continue
            if dep or k in SEMIDEPONENTI:
                nominal(root,'Participio perfetto di un '+('deponente' if dep else 'semideponente'))
            elif trans:
                nominal(root,'Participio perfetto passivo')
            if expanded:
                future = root+'ur'
                if lemma.endswith('orior') and k!='adorior':
                    future=lemma[:-2]+'tur'
                nominal(future,'Participio futuro')

    generate()
    # Le annotazioni isolate precedenti non devono duplicare le letture delle tabelle.
    for t in tables:
        for row in t['rows']:
            for number in ('singular','plural'):
                word=norm(row[number])
                if word in additional:
                    label=t['title']+' · '+row['label']+' '+('singolare' if number=='singular' else 'plurale')
                    additional[word]=[s for s in additional[word] if s!=label]
                    if not additional[word]:
                        del additional[word]
    if not additional:
        del card['additional']
    return forms

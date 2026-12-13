"""Forme verificate a parte e tempi di verbi scolastici. Nessuna derivazione dagli esempi."""
from collections import defaultdict
from forme import norm
from morfologia import VERBI

# La quantità indicata dall'utente serve per ordinare gli omografi.
QUANTITA = {
    'acer': 'ācer', 'acer2': 'ăcer', 'malum': 'mălum', 'malum2': 'mālum', 'os': 'ŏs', 'os2': 'ōs',
    'dico': 'dĭco', 'dico2': 'dīco', 'liber': 'līber', 'liber2': 'lĭber',
}
# Corrispondenze italiane esatte, separate dalle traduzioni e dalla ricerca per prefisso.
ITALIANE = {
    'sum': 'sono sei è siamo siete ero eri era eravamo eravate erano fui fosti fu furono sarò sarai sarà saremo sarete saranno',
    'habeo': 'ho hai ha abbiamo avete hanno avevo avevi aveva avevamo avevate avevano',
    'possum': 'posso puoi può possiamo potete possono',
    'amo': 'amo ami ama amiamo amate amano amava amavano',
    'facio': 'faccio fai fa facciamo fate fanno',
    'do': 'do dai dà diamo date danno',
    'dico2': 'dico dici dice diciamo dite dicono disse dissero',
    'eo': 'vado vai va andiamo andate vanno',
    'venio': 'vengo vieni viene veniamo venite vengono',
    'video': 'vedo vedi vede vediamo vedete vedono',
    'volo': 'voglio vuoi vuole vogliamo volete vogliono',
}

NOTE = {
    'a': {'ab abs':'Variante di a · preposizione con ablativo'},
    'ex': {'e':'Variante di ex · preposizione con ablativo'},
    'is': {'iis':'Dativo o ablativo plurale · variante di eis'},
    'ego': {'mecum':'Me (ablativo singolare di ego) + cum · con me'},
    'tu': {'tecum':'Te (ablativo singolare di tu) + cum · con te'},
    'nos': {'nostrum':'Genitivo partitivo plurale · di noi', 'nobiscum':'Nobis (ablativo plurale) + cum · con noi'},
    'vos': {'vestrum':'Genitivo partitivo plurale · di voi', 'vobiscum':'Vobis (ablativo plurale) + cum · con voi'},
    'se': {'secum':'Se (ablativo riflessivo) + cum · con sé'},
    'deus': {'di':'Nominativo o vocativo plurale · variante di dei', 'dis diis':'Dativo o ablativo plurale · varianti di deis'},
    'domus': {'domi':'Locativo singolare · a casa'},
    'sum': {'fore':'Infinito futuro · variante di futurum esse'},
    'possum': {'potesne':'Potes (indicativo presente, 2ª persona singolare) + -ne interrogativo · puoi?'},
    'nolo': {'noli':'Imperativo presente · 2ª persona singolare', 'nolite':'Imperativo presente · 2ª persona plurale'},
    'inquam': {'inquam':'Indicativo presente · 1ª persona singolare', 'inquis':'Indicativo presente · 2ª persona singolare',
               'inquit':'3ª persona singolare · dice o disse', 'inquiunt':'Indicativo presente · 3ª persona plurale',
               'inquies':'Indicativo futuro · 2ª persona singolare', 'inquiet':'Indicativo futuro · 3ª persona singolare'},
    'licet': {'licere':'Infinito presente'},
    'oporteo': {'oportere':'Infinito presente'},
    'plecto': {'plectitur':'Indicativo presente passivo · 3ª persona singolare'},
    'vito': {'vita':'Imperativo presente · 2ª persona singolare'},
    'pauper': {'pauperis':'Genitivo singolare · tutti i generi'},
    'circumjicio': {'circumicit':'Indicativo presente · 3ª persona singolare'},
    'oborior': {'oboriuntur':'Indicativo presente deponente · 3ª persona plurale'},
    'quotiens': {'quoties':'Variante di quotiens · quante volte'},
    'totiens': {'toties':'Variante di totiens · tante volte'},
}
for lemma in ('orior','adorior','exorior','coorior'):
    NOTE[lemma] = {lemma[:-2]+'tur':'Indicativo presente deponente · 3ª persona singolare'}
for lemma, comp, neutro, superl in [('bonus','melior','melius','optim'),('magnus','maior','maius','maxim'),('malus','peior','peius','pessim')]:
    NOTE[lemma] = {comp:'Comparativo · nominativo singolare maschile o femminile',
                   neutro:'Comparativo · nominativo o accusativo singolare neutro',
                   superl+'us':'Superlativo · nominativo maschile singolare',
                   superl+'um':'Superlativo · accusativo maschile o nominativo e accusativo neutro singolare'}

# Imperfetto, futuro, congiuntivo presente. Le basi sono esplicite per i verbi irregolari.
IRREGOLARI = {
    'possum': ('potera','potero poteris poterit poterimus poteritis poterunt','possi'),
    'volo': ('voleba','volam voles volet volemus voletis volent','veli'),
    'nolo': ('noleba','nolam noles nolet nolemus noletis nolent','noli'),
    'malo': ('maleba','malam males malet malemus maletis malent','mali'),
}
SCUOLA = set(VERBI) | {'amo','laudo','porto','voco','narro','rogo','nego','paro','laboro','ambulo',
                        'specto','pugno','dono','timeo','debeo','prosum','rego','curro','pello'}
PASSIVO = {'amo','laudo','porto','voco','narro','rogo','paro','dono','video','moneo','doceo',
           'lego','duco','mitto','scribo','vinco','capio','audio','rego','teneo','pono'}


def letture(k, card):
    data=defaultdict(list)
    def mark(form,text):
        if text not in data[form]:
            data[form].append(text)
    for forms,label in NOTE.get(k,{}).items():
        for word in forms.split():
            mark(word,label)
    paradigm=card['paradigm'].split(' · ')
    if len(paradigm)==5:
        sup=paradigm[3]
        mark(sup,'Supino in -um')
    if data:
        card['additional']={norm(w):labels for w,labels in data.items()}
    return set(data)

# Integrazioni raccolte dalle frasi dei due percorsi didattici.
NOMI_PROPRI = {'Caesar','Julia','Lucius','Marcus','Titus','Roma','Romanus'}
AGGIUNTE = set('ara committo egeo etiam fabula grammatica gutta jocor paro pila pluo rubigo salve super tam testis totus'.split())
AGGIUNTE.update(n.lower() for n in NOMI_PROPRI)

NOTE.update({
    'rubigo': {'robigo':'Variante di rubigo · nominativo o vocativo singolare'},
    'roma': {'Romae':'Locativo singolare · a Roma'},
    'pluo': {'pluit':'Indicativo presente o perfetto · 3ª persona singolare', 'pluebat':'Indicativo imperfetto · 3ª persona singolare'},
    'salve': {'salvete':'Saluto rivolto a più persone · salve a tutti'},
    'altus': {'altior':'Comparativo · nominativo singolare maschile o femminile'},
    'longus': {'longior':'Comparativo · nominativo singolare maschile o femminile',
               'longius':'Comparativo · nominativo o accusativo singolare neutro'},
    'plus': {'plura':'Comparativo · nominativo o accusativo neutro plurale'},
    'deni': {'denos':'Accusativo maschile plurale · dieci per ciascuno'},
    'mille': {'milia':'Nominativo o accusativo neutro plurale · migliaia'},
})
NOTE['sum']['esto']='Imperativo futuro · 2ª o 3ª persona singolare'
NOTE['venio']={'venisne':'Venis + -ne interrogativo · vieni?'}
SCUOLA.update('rideo accipio colo fugio intellego maneo respondeo servo terreo adjuvo ceno conficio discedo exspecto gaudeo taceo'.split())
PASSIVO.update('accipio colo dico2 servo terreo conficio'.split())

# Forme attestate che non seguono le tabelle regolari.
for lemma,sing,plur in [('facio','fac','facite'),('fero','fer','ferte'),('adfero','affer adfer','afferte adferte')]:
    NOTE.setdefault(lemma,{}).update({
        sing:'Imperativo presente · 2ª persona singolare',
        plur:'Imperativo presente · 2ª persona plurale'})
NOTE.setdefault('aio',{}).update({
    'ait':'Indicativo presente o perfetto · 3ª persona singolare',
    'aiunt':'Indicativo presente · 3ª persona plurale'})
NOTE['se']['sese']='Pronome riflessivo rafforzato · accusativo o ablativo, singolare o plurale'
for i,form in enumerate('affero affers affert afferimus affertis afferunt'.split()):
    NOTE['adfero'][form]=f'Variante di adfero · indicativo presente · {i%3+1}ª persona '+('singolare' if i<3 else 'plurale')
NOTE['adfero']['afferre']='Infinito presente · variante di adferre'
NOTE.setdefault('quisquam',{})['quicquam']='Variante di quidquam · nominativo o accusativo neutro singolare'
NOTE.setdefault('cum2',{})['quom']='Grafia arcaica della congiunzione cum'
NOTE['facio']['fecere']='Indicativo perfetto · 3ª persona plurale, variante di fecerunt'
NOTE.setdefault('senatus',{})['senatusque']='Senatus + -que · e il senato, o altra lettura di senatus secondo il contesto'

# Letture delle forme incontrate nelle frasi del primo migliaio.
for lemma,form,analysis in [
    ('impleo','impletur','Indicativo presente passivo · 3ª persona singolare'),
    ('video','vidistine','Vidisti + -ne interrogativo · indicativo perfetto, 2ª persona singolare'),
    ('doleo','doleam','Congiuntivo presente · 1ª persona singolare'),
    ('desino','desine','Imperativo presente · 2ª persona singolare'),
    ('carus','carior','Comparativo · nominativo singolare maschile o femminile'),
    ('adsum','adsint','Congiuntivo presente · 3ª persona plurale'),
    ('dormio','dormiebat','Indicativo imperfetto · 3ª persona singolare'),
    ('ludo','ludebat','Indicativo imperfetto · 3ª persona singolare'),
    ('sino','sine','Imperativo presente · 2ª persona singolare'),
    ('caveo','cave','Imperativo presente · 2ª persona singolare')]:
    NOTE.setdefault(lemma,{})[form]=analysis

NOTE['mille']['millia']='Variante di milia · nominativo o accusativo neutro plurale'
NOTE['nihil']={'nil':'Forma contratta di nihil · niente'}
NOTE['sive']={'seu':'Variante di sive · oppure, sia che'}
NOTE['deinde']={'dein':'Forma abbreviata di deinde · poi'}
NOTE['neu']={'neve':'Variante di neu · e non, né'}
NOTE['quisquis']={'quicquid quidquid':'Nominativo o accusativo singolare neutro · qualunque cosa'}

NOTE['sestertius']={'sestertium':'Genitivo plurale contratto · di sesterzi'}
NOTE['ambo']={'ambo':'Maschile · Accusativo plurale, variante di ambos'}
NOTE['bini']={'binorum':'Maschile o neutro · genitivo plurale, variante di binum'}

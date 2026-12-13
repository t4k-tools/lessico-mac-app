"""Schemi didattici parziali, senza quantità vocaliche. Nessuna chiamata di rete."""

# Presente, perfetto, supino, infinito. Trattino per una forma non proposta.
VERBI = dict(line.split(' ',1) for line in """
sum sum es est sumus estis sunt fui - esse
possum possum potes potest possumus potestis possunt potui - posse
fero fero fers fert ferimus fertis ferunt tuli latum ferre
volo volo vis vult volumus vultis volunt volui - velle
nolo nolo non_vis non_vult nolumus non_vultis nolunt nolui - nolle
malo malo mavis mavult malumus mavultis malunt malui - malle
eo eo is it imus itis eunt ivi itum ire
facio facio facis facit facimus facitis faciunt feci factum facere
do do das dat damus datis dant dedi datum dare
venio venio venis venit venimus venitis veniunt veni ventum venire
video video vides videt videmus videtis vident vidi visum videre
vinco vinco vincis vincit vincimus vincitis vincunt vici victum vincere
dico2 dico dicis dicit dicimus dicitis dicunt dixi dictum dicere
lego lego legis legit legimus legitis legunt legi lectum legere
scribo scribo scribis scribit scribimus scribitis scribunt scripsi scriptum scribere
duco duco ducis ducit ducimus ducitis ducunt duxi ductum ducere
mitto mitto mittis mittit mittimus mittitis mittunt misi missum mittere
habeo habeo habes habet habemus habetis habent habui habitum habere
audio audio audis audit audimus auditis audiunt audivi auditum audire
capio capio capis capit capimus capitis capiunt cepi captum capere
ago ago agis agit agimus agitis agunt egi actum agere
peto peto petis petit petimus petitis petunt petivi petitum petere
pono pono ponis ponit ponimus ponitis ponunt posui positum ponere
credo credo credis credit credimus creditis credunt credidi creditum credere
vivo vivo vivis vivit vivimus vivitis vivunt vixi victum vivere
scio scio scis scit scimus scitis sciunt scivi scitum scire
moneo moneo mones monet monemus monetis monent monui monitum monere
teneo teneo tenes tenet tenemus tenetis tenent tenui tentum tenere
cado cado cadis cadit cadimus caditis cadunt cecidi casum cadere
doceo doceo doces docet docemus docetis docent docui doctum docere
diligo diligo diligis diligit diligimus diligitis diligunt dilexi dilectum diligere
""".strip().splitlines())

NOTE = {
    'liber':'Aggettivo. Indica una persona libera o qualcosa che non è soggetto a vincoli.',
    'liber2':'Sostantivo. Il genitivo è libri. Distinguilo dall’aggettivo liber, libera, liberum.',
    'tempus':'Indica il tempo che passa, un periodo o un momento opportuno.',
    'tempestas':'Nel senso meteorologico indica le condizioni del tempo, spesso una burrasca.',
    'porto':'Per il trasporto di oggetti o persone da un luogo a un altro.',
    'fero':'Può indicare anche il sopportare una difficoltà o il riferire una notizia.',
    'domus':'Indica la casa come dimora o la famiglia. Domi significa «a casa».',
    'casa':'In latino designa soprattutto una capanna o un’abitazione modesta.',
    'urbs':'La città come luogo abitato, con i suoi edifici e le sue mura.',
    'civitas':'La comunità dei cittadini, lo Stato o il diritto di cittadinanza.',
    'os':'Ŏs, ossis significa «osso».',
    'os2':'Ōs, oris significa «bocca» o «volto».',
    'malum':'Mălum indica un male o una disgrazia.',
    'malum2':'Mālum, con la prima vocale lunga, indica una mela.',
    'dico':'Dĭco, dicare indica l’atto di dedicare o consacrare.',
    'dico2':'Dīco, dicere significa «dire». Il perfetto è dixi.',
    'volo':'Il verbo irregolare volo, velle esprime volontà.',
    'volo2':'Volo, volare indica il movimento nell’aria.',
    'amo':'Amare è l’infinito presente attivo. Nel contesto può anche essere una forma passiva.',
    'bellum':'Espressione frequente: bellum gerere significa «condurre una guerra».',
}
CASI='Nominativo Genitivo Dativo Accusativo Vocativo Ablativo'.split()

def scheda(k,lemma,m,stem,g):
    sections=[]
    title=''
    def add(name,labels,s,p):
        assert len(labels)==len(s)==len(p)
        sections.append(dict(title=name,rows=[dict(label=l,singular=a,plural=b) for l,a,b in zip(labels,s,p)]))
    def verb(name,words):
        add(name,['1ª persona','2ª persona','3ª persona'],words[:3],words[3:])
    def endings(root,s): return [root+t for t in s.split()]
    def noun(name,sg,pl): add(name+' declinazione',CASI,sg,pl)
    if k in VERBI or (m=='amo' and not stem and k not in ('stello','epoto') and lemma.endswith('o')):
        if k in VERBI:
            parts=VERBI[k].split()
            pres=[w.replace('_',' ') for w in parts[:6]]
            pf,sup,inf=parts[6:]
        else:
            root=lemma[:-1]
            pres=endings(root,'o as at amus atis ant')
            pf,sup,inf=endings(root,'avi atum are')
        title=' · '.join(w for w in [pres[0],pres[1],pf,sup,inf] if w!='-')
        verb('Indicativo presente',pres)
        verb('Indicativo perfetto',endings(pf[:-1],'i isti it imus istis erunt'))
        if k=='amo':
            verb('Congiuntivo piuccheperfetto',endings('amaviss','em es et emus etis ent'))
        if k=='sum':
            verb('Indicativo imperfetto','eram eras erat eramus eratis erant'.split())
            verb('Congiuntivo presente','sim sis sit simus sitis sint'.split())
    elif m=='uita' and lemma.endswith('a') and g in ('ae, f.','ae, m.'):
        root=lemma[:-1]
        noun('I',endings(root,'a ae ae am a a'),endings(root,'ae arum is as ae is'))
    elif m=='templum' and lemma.endswith('um') and g in ('i, n.','ii, n.'):
        root=lemma[:-2]
        noun('II',endings(root,'um i o um um o'),endings(root,'a orum is a a is'))
    elif m=='lupus' and lemma.endswith('us') and g=='i, m.':
        root=lemma[:-2]
        noun('II',endings(root,'us i o um e o'),endings(root,'i orum is os i is'))
    elif k in ('liber2','puer','ager','vir'):
        root={'liber2':'libr','puer':'puer','ager':'agr','vir':'vir'}[k]
        noun('II',[lemma,root+'i',root+'o',root+'um',lemma,root+'o'],endings(root,'i orum is os i is'))
    elif m in ('miles','ciuis','corpus','dos','honor') and stem.isascii() and stem.isalpha() and not any(w in g for w in ('pl.','sing.','cf.')):
        neuter=m=='corpus'
        gen='ium' if m in ('ciuis','dos') else 'um'
        noun('III',[lemma,stem+'is',stem+'i',lemma if neuter else stem+'em',lemma,stem+'e'],
             endings(stem,'a um ibus a a ibus' if neuter else f'es {gen} ibus es es ibus'))
    elif k=='mare':
        noun('III','mare maris mari mare mare mari'.split(),'maria marium maribus maria maria maribus'.split())
    if not (sections or k in NOTE): return None
    return dict(paradigm=title,note=NOTE.get(k,''),sections=sections)

def words(card):
    for section in card['sections']:
        for row in section['rows']:
            yield row['singular']
            yield row['plural']
    if card['paradigm']:
        yield from card['paradigm'].split(' · ')

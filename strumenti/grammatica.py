"""Note italiane di Lessico. I paragrafi rinviano ad Allen e Greenough, ed. M. Ayer."""
from collections import defaultdict
from pathlib import Path

BASE = 'https://dcc.dickinson.edu/grammar/latin/'
BOLOGNA = 'https://www2.classics.unibo.it/Didattica/Programs/20092010/BNanni/034_%20Lezione%2028%20consecutiva.pdf'
CHAPTERS = {
    '370':'dative-compounds', '349':'genitive-adjectives','351':'genitive-verbs','352':'genitive-verbs',
    '381':'dative-separation','384':'dative-adjective','395':'double-accusatives',
    '404':'ablative-cause','417':'ablative-price','558':'qu%C4%ABn-and-qu%C5%8Dminus',
    '568':'substantive-clauses-result','569':'substantive-clauses-result',
    '122':'irregularities-and-special-uses-adjectives','452':'infinitive-noun',
    '49':'2nd-declension-case-forms','137':'distributives','359':'peculiar-genitives',
    '35':'number-and-case', '37':'rules-noun-declension', '38':'rules-noun-declension',
    '39':'case-endings-five-declensions', '124':'comparison-adjectives',
    '134':'declension-cardinals-and-ordinals', '148':'relative-interrogative-and-indefinite-pronouns',
    '171':'four-conjugations', '172':'four-conjugations', '190':'deponent-verbs',
    '200':'irregular-verbs-fer%C5%8D-and-ed%C5%8D','205':'defective-verbs',
    '206':'defective-verbs','207':'impersonal-verbs','220':'uses-prepositions',
    '221':'uses-prepositions','223':'conjunctions','225':'interjections',
    '286':'agreement-adjectives','295':'personal-pronouns','297':'demonstrative-pronouns',
    '298':'demonstrative-pronouns','299':'reflexive-pronouns','305':'relative-pronouns',
    '310':'indefinite-pronouns','321':'adverbs','332':'questions','327':'negative-particles',
    '342':'genitive','362':'dative-indirect-object-transitive-verbs',
    '367':'dative-special-verbs','373':'dative-possession','382':'dative-purpose',
    '387':'accusative-direct-object','393':'double-accusatives','396':'double-accusatives',
    '401':'ablative-separation','405':'ablative-agent','407':'ablative-comparison',
    '409':'ablative-means','410':'ablative-means','411':'ablative-means',
    '413':'ablative-accompaniment','419':'ablative-absolute',
    '423':'expressions-time','426':'relations-space','427':'relations-space',
    '456':'complementary-infinitive','473':'perfect-tense','500':'gerund-and-gerundive',
    '515':'particular-conditions','517':'particular-conditions','531':'purpose-clauses',
    '537':'result-clauses','543':'temporal-clauses','546':'cum-clauses','549':'cum-clauses',
    '553':'dum-d%C5%8Dnec-and-quoad','556':'dum-d%C5%8Dnec-and-quoad',
    '563':'substantive-clauses-purpose','564':'substantive-clauses-purpose',
    '574':'indirect-questions','580':'declamatory-sentences-indirect-discourse'
}

def note(ref, title, rule, latin='', italian=''):
    if ref == 'LS':
        source, url = 'Lewis e Short · insuper', 'https://logeion.org/insuper'
    elif ref == 'LS-iussu':
        source, url = 'Lewis e Short · iussus, 2', 'https://www.alatius.com/ls/index.php?l=jussus'
    elif ref == 'BO':
        source, url = 'Università di Bologna · Lezione 28', BOLOGNA
    else:
        source, url = 'Allen e Greenough · § ' + ref, BASE + CHAPTERS[ref]
    if not title or not rule or bool(latin)!=bool(italian):
        raise ValueError(title)
    return dict(title=title, rule=rule, latin=latin, italian=italian, source=source, url=url)

def load_lessons(ids):
    path = Path(__file__).resolve().parents[1]/'dati/grammatica.txt'
    out = defaultdict(list)
    for i, line in enumerate(path.read_text(encoding='utf-8').splitlines(),1):
        if not line or line.startswith('#'): continue
        targets, ref, title, rule, la, it = line.split('|')
        item = note(ref,title,rule,la,it)
        for k in targets.split():
            if k not in ids or any(other['title']==title for other in out[k]):
                raise ValueError(f'{path.name}, riga {i}, controllare {k}')
            out[k].append(item)
    path=path.with_name('costrutti.txt')
    for i,line in enumerate(path.read_text(encoding='utf-8').splitlines(),1):
        if not line or line.startswith('#'):continue
        targets,ref,title,rule=line.split('|')
        item=note(ref,title,rule)
        for k in targets.split():
            if k not in ids or any(other['title']==title for other in out[k]):
                raise ValueError(f'{path.name}, riga {i}, controllare {k}')
            out[k].append(item)
    return out

def noun(card):
    table = card['sections'][0]
    nom,gen,dat,acc,voc,abl = table['rows']
    sg,pl = 'singular','plural'
    title = table['title']
    if nom[sg]=='—':
        text=f"La forma {nom[pl]} è plurale. Se fa da soggetto, cerca il verbo al plurale."
        if dat[pl]!='—' and dat[pl]==abl[pl]:
            text+=f" Per {dat[pl]} considera sia il dativo sia l’ablativo plurale."
        return note('35', title+' al plurale', text)
    if nom[sg]==acc[sg]:
        text=f"La forma {nom[sg]} può essere soggetto o oggetto. Cerca un altro nominativo e verifica la concordanza con il verbo."
        if nom[pl]!='—' and nom[pl]==acc[pl]:
            text+=f" Lo stesso vale al plurale per {nom[pl]}."
        return note('38',title+' · il neutro',text)
    if gen[sg]==dat[sg] and gen[sg]!='—':
        text=f"La forma {gen[sg]} può precisare un nome come genitivo o indicare il destinatario come dativo."
        if nom[pl]==gen[sg]: text+=' Con un verbo plurale considera anche il nominativo plurale. In un appello è possibile il vocativo plurale.'
        return note('39',title+' · forme coincidenti',text)
    if voc[sg]!=nom[sg] and voc[sg]!='—':
        return note('38',title+' · il vocativo',
                    f"Distingui il nominativo {nom[sg]} dall’accusativo {acc[sg]}. La forma {voc[sg]} è il vocativo, usato quando ci si rivolge direttamente a qualcuno o a qualcosa.")
    if gen[sg]==nom[sg] and title.startswith('IV'):
        return note('37',title+' · la quantità vocalica',
                    f"Senza segni di quantità, {nom[sg]} può essere nominativo o genitivo singolare. Il genitivo termina in -ūs. Se la parola dipende da un altro nome, prova a tradurre con «di».")
    if gen[sg].endswith('is') and title.startswith('III'):
        text=f"Dal genitivo {gen[sg]} togli -is. Ritrovi {gen[sg][:-2]}- nell’accusativo {acc[sg]} e nell’ablativo {abl[sg]}."
        if dat[pl]!='—' and dat[pl]==abl[pl]: text+=f" Al plurale {dat[pl]} vale sia come dativo sia come ablativo."
        return note('37',title+' · come risalire al nome',text)
    return note('35',title+' · soggetto e oggetto',
                f"Confronta il nominativo {nom[sg]} con l’accusativo {acc[sg]}. Il primo può essere soggetto, il secondo oggetto di un verbo transitivo o complemento dopo una preposizione.")

MODELS = {'amo':'I','moneo':'II','lego':'III','dico':'III','capio':'III in -io',
          'facio':'III in -io','audio':'IV','scio':'IV'}
DEPONENTS = {'imitor','uereor','sequor','patior','morior','potior'}

def verb(k,lemma,model,card):
    inf = card.get('infinitive')
    if model in DEPONENTS or card.get('kind')=='DEP':
        text='La desinenza ha forma passiva. Cerca il soggetto come in una frase attiva e scegli in italiano un verbo attivo o riflessivo.'
        if inf: text+=f" L’infinito presente di {lemma} è {inf}."
        return note('190','Come riconoscere un deponente',text,
                    'Puer patrem sequitur.','Il ragazzo segue il padre.')
    if not card['sections']: return None
    present=card['sections'][0]['rows']
    third=present[2]
    perfect=next((t for t in card['sections'] if t['title']=='Indicativo perfetto'),None)
    text=f"All’indicativo presente la terza persona cambia con il numero del soggetto. Al singolare trovi {third['singular']}, al plurale {third['plural']}."
    if perfect:
        form=perfect['rows'][2]['singular']
        if form==third['singular']:
            text+=f" Senza segni di quantità, {form} si legge anche come perfetto. Cerca indicazioni di tempo."
        else:
            text+=f" Confronta la terza persona singolare del perfetto, {form}, che presenta l’azione come compiuta."
    if model in MODELS and inf:
        title=MODELS[model]+' coniugazione · '+inf
        if model in ('moneo','lego','dico','capio','facio'):
            text+=(' Nella II la e di -ēre è lunga.' if model=='moneo' else ' Nella III la e di -ĕre è breve.')
        return note('171',title,text)
    return note('473' if perfect else '172','Le forme di '+lemma,text)

def adjective(card):
    tables=card['sections']
    if tables and len(tables)>=2:
        forms=[t['rows'][0]['singular'] for t in tables]
        if '—' not in forms:
            labels=['maschile','femminile','neutro'] if len(forms)==3 else ['maschile e femminile','neutro']
            group=', '.join(f'{a} ({b})' for a,b in zip(forms,labels))
            return note('286','Concordanza dell’aggettivo',
                f"Al nominativo singolare trovi {group}. Per individuare il nome a cui si riferisce l’aggettivo, confronta genere, numero e caso. Le desinenze possono essere diverse.",
                'Puella fortis urbem videt.','La ragazza coraggiosa vede la città.')
    return note('286','Attributo o parte del predicato',
                'Un aggettivo può accompagnare direttamente il nome oppure descriverlo attraverso un verbo come sum. In entrambi i casi controlla la concordanza.',
                'Via longa est.','La strada è lunga.')

def lessons_for(k,lemma,model,pos,card,specific):
    lessons=list(specific.get(k,[]))
    first={'sum':'373','se':'299','ne2':'564','quis':'148','rogo':'574','utor':'410','qui2':'305'}.get(k)
    if first:
        lessons.sort(key=lambda item:not item['source'].endswith('§ '+first))
    extra=None
    if pos.startswith('sostantivo') and k!='jussus':
        extra=noun(card)
    elif pos=='verbo':
        extra=verb(k,lemma,model,card)
    elif pos.startswith('aggettivo') and pos!='aggettivo indeclinabile':
        extra=adjective(card)
    if extra and k not in ('puella','rosa'): lessons.append(extra)
    if lessons: return lessons
    if pos=='avverbio' or pos=='invariabile':
        return [note('321','Che cosa modifica un avverbio?',
            f'Quando {lemma} è usato come avverbio, cerca la parola di cui precisa il senso. Può modificare un verbo, un aggettivo o un altro avverbio.',
            'Puer valde celeriter currit.','Il ragazzo corre molto velocemente. Valde precisa celeriter, che a sua volta modifica currit.')]
    if pos.startswith('congiunzione'):
        return [note('223','Come dividere il periodo',
             f'Individua gli elementi collegati da {lemma}. Se ci sono due verbi, cerca il soggetto di ciascuno e stabilisci se una proposizione dipende dall’altra.',
             'Manet quia pluit.','Resta perché piove. La seconda proposizione spiega il motivo della prima.')]
    if pos.startswith('pronome'):
        return [note('35','La funzione del pronome',
            f'Per interpretare {lemma}, ricostruisci il nome o il gruppo a cui rinvia. Determina poi la funzione che svolge nella sua frase.',
            'Puer venit. Eum video.','Il ragazzo arriva. Lo vedo. Eum riprende puer, ma è accusativo perché è oggetto di video.')]
    if pos=='interiezione':
        return [note('225','Una parola autonoma',
            f'Isola {lemma} dal resto della frase. L’interiezione può esprimere uno stato d’animo o richiamare l’attenzione. Per tradurla considera il tono di chi parla.',
            'Heus, Marce, audi!','Ehi, Marco, ascolta! Marce è il vocativo della persona chiamata.')]
    raise ValueError(f'Grammatica mancante per {k} ({pos})')

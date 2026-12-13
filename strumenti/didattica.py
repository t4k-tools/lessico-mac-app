"""Esempi redatti per il progetto e passi d'autore, con fonti distinte."""
import re
from collections import defaultdict
from pathlib import Path
from forme import norm

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'dati'
REGGENZE={
    'jussus':'Nell’uso classico il sostantivo si incontra in iussu, «per ordine». Cerca il genitivo o il possessivo che indica chi dà l’ordine.',
    'in':'In + ablativo per lo stato in luogo, in + accusativo per la direzione o l’ingresso.',
    'sub':'Sub + ablativo per la posizione, sub + accusativo per la direzione.',
    'cum':'Cum + ablativo esprime spesso compagnia o unione.',
    'cum2':'Come congiunzione, cum introduce una proposizione. Controlla il modo e il tempo del verbo.',
    'ne2':'Con un verbo di timore, ne introduce il fatto temuto. In una finale indica invece lo scopo negativo.',
    'ut':'Con il congiuntivo può indicare uno scopo o una conseguenza. Cerca nel testo indizi come tam, ita e adeo.',
    'res':'Distingui res publica (Stato), res gestae (imprese) e res familiaris (patrimonio).',
    'qui2':'Il relativo concorda con l’antecedente in genere e numero. Il caso dipende dalla funzione nella relativa.',
    'domus':'Domi indica stato, domum destinazione, domo provenienza.',
    'sum':'Sum con il dativo del possessore si rende spesso con avere.',
    'do':'Accusativo della cosa data e dativo del destinatario.',
    'fero':'Accusativo di ciò che si porta o si sopporta. Il destinatario può essere al dativo.',
    'impero':'Dativo della persona che riceve l’ordine. Il comando può essere espresso con ut o ne e il congiuntivo.',
    'credo':'Dativo della persona a cui si crede. Per esprimere ciò che si ritiene vero si può usare accusativo e infinito.',
    'doceo':'Si possono trovare due accusativi, uno per chi apprende e uno per la cosa insegnata.',
    'jubeo':'Accusativo della persona a cui si dà l’ordine e infinito dell’azione.',
    'dico2':'Con l’accusativo e l’infinito, traduci il soggetto in accusativo e introduci la dichiarazione con che.',
    'memini':'Il ricordo può essere espresso in genitivo o accusativo. Memini ha valore di presente.',
    'licet':'Il dativo indica a chi è permesso fare qualcosa. L’azione è di solito all’infinito.',
    'potior':'Spesso con ablativo. Si incontra anche il genitivo, soprattutto in rerum potiri.',
    'peto':'Accusativo della cosa richiesta, a o ab con ablativo della persona a cui ci si rivolge.',
    'timeo':'Timeo con accusativo indica ciò che si teme. Con dativo indica per chi si teme.',
    'pareo':'Con il dativo significa obbedire a qualcuno.',
    'necesse':'Spesso nella costruzione necesse est con infinito, da tradurre con è necessario o bisogna.',
    'vis':'Le forme singolari più comuni sono vis, vim, vi. Il plurale vires può indicare le forze.',
    'opus':'Opus est può esprimere necessità con ablativo della cosa necessaria e dativo di chi ha bisogno.',
    'amor':'Nel genitivo che dipende da amor chiediti chi prova il sentimento e verso chi è diretto.',
}
for k in ('utor','fruor','fungor','vescor'):
    REGGENZE[k]='Verbo deponente con ablativo. Traducilo all’attivo e scegli la preposizione richiesta dall’italiano.'
for k in ('noceo','prosum','invideo','parco','ignosco','placeo','faveo','resisto','adversor','studeo'):
    REGGENZE[k]='Controlla il dativo della persona o cosa a cui è rivolta l’azione. In italiano il costrutto può cambiare.'

def load_examples():
    out=defaultdict(list)
    for name in ('esempi.txt','frasi.txt','mille.txt'):
        for i,line in enumerate((OUT/name).read_text().splitlines(),1):
            if not line: continue
            fields=line.split('|')
            if len(fields)==4:fields.insert(1,'Esempio d’uso')
            identifiers,label,latin,italian,why=fields
            for tok in identifiers.split():
                k,_,focus=tok.partition('=')
                focus=focus or re.sub(r'[0-9]+$','',k).replace('j','i')
                if norm(focus) not in [norm(w) for w in re.findall('[a-zA-Z]+',latin)]:
                    raise ValueError(f'{name} {i} {focus} assente in {latin}')
                out[k].append(dict(label=label,latin=latin,italian=italian,why=why,focus=focus))
    return out

def load_passages(path=ROOT/'fonti/perseus/passi.tsv'):
    result={}
    for n,line in enumerate(path.read_text(encoding='utf-8').splitlines(),1):
        fields=line.split('\t')
        if len(fields)!=7 or '\ufffd' in line or not all(f.strip() for f in fields):
            raise ValueError(f'{path}:{n} campi non validi')
        k,ref,head,author,text,focus,direct=fields
        if k in result:
            raise ValueError(f'{path}:{n} lemma duplicato {k}')
        if (direct not in ('0','1') or not re.fullmatch(r'n[0-9]+[a-z]?',ref)
                or not re.search(r'(?<!\w)'+re.escape(focus)+r'(?!\w)',text)):
            raise ValueError(f'{path}:{n} passo non valido per {k}')
        result[k]=dict(ref=ref,head=head,author=author,latin=text,focus=focus,direct=(direct=='1'))
    return result

def help_for(k,category,card):
    if k in REGGENZE:return REGGENZE[k]
    names={'ACC':'accusativo','ABL':'ablativo','GEN':'genitivo','DAT':'dativo'}
    if card.get('cases'):return 'Quando è preposizione, cerca il complemento in '+' o '.join(names[c] for c in card['cases'])+'.'
    hints={'TRANS':'Uso transitivo. Cerca l’eventuale oggetto in accusativo.',
      'INTRANS':'Uso intransitivo. Controlla se i complementi sono introdotti da una preposizione.',
      'DEP':'Deponente. La forma è passiva, ma la traduzione è normalmente attiva.',
      'DAT':'È attestato un costrutto con il dativo. Controlla la funzione del complemento.',
      'GEN':'È attestato un costrutto con il genitivo. Controlla la funzione del complemento.',
      'ABL':'È attestato un costrutto con l’ablativo. Controlla la funzione del complemento.'}
    if card.get('kind') in hints:return hints[card['kind']]
    if category.startswith('sostantivo') and card['sections']:
        rows=card['sections'][0]['rows']
        if all(r['singular']=='—' for r in rows):
            return 'Qui sono riportate le forme plurali. Anche quando traduci con un singolare italiano, cerca le concordanze al plurale in latino.'
    if category.endswith(' n.'):return 'Nel neutro nominativo, accusativo e vocativo coincidono. Cerca il verbo per distinguere soggetto e oggetto.'
    if category.startswith('sostantivo'):
        if card['sections']:
            rows=card['sections'][0]['rows']
            gen=rows[1]['singular']
            if gen!='—':return 'Il genitivo singolare è '+gen+'. Per capire il caso, controlla il verbo e le eventuali preposizioni.'
        return 'Verifica se la parola dipende da una preposizione e con quali aggettivi concorda.'
    if category.startswith('aggettivo'):return 'Cerca il nome con cui concorda in genere, numero e caso. La desinenza può essere diversa.'
    if category=='avverbio':return 'Individua quale verbo, aggettivo o altro avverbio modifica. Non si declina.'
    if category.startswith('congiunzione'):return 'Individua le parole o le proposizioni collegate e controlla il modo dei verbi.'
    if category.startswith('pronome'):return 'Individua a chi si riferisce e ricava il caso dalla sua funzione nella frase.'
    if category=='verbo':return 'Parti da persona e numero per trovare il soggetto. Poi individua i complementi.'
    if category=='interiezione':return 'Leggi la battuta completa. L’esclamazione è autonoma e può precedere un vocativo.'
    if category=='numerale':return 'Individua il nome cui si riferisce il numero e controlla la sua funzione nella frase.'
    return 'Questa voce è invariabile. Ricava la sua funzione dalle parole vicine.'

REGGENZE.update({
    'a':'A o ab + ablativo. Può indicare provenienza oppure, con il passivo, la persona che compie l’azione.',
    'e':'E o ex + ablativo. Indica spesso uscita o provenienza.',
    'ex':'Ex + ablativo. Indica uscita, provenienza o l’insieme da cui si sceglie una parte.',
    'ad':'Ad + accusativo. Può indicare la meta o la vicinanza a un luogo.',
    'per':'Per + accusativo può indicare il passaggio attraverso un luogo, la durata o un intermediario.',
    'coram':'Coram + ablativo significa davanti a, in presenza di.',
    'insuper':'Spesso avverbio, nel senso di inoltre o sopra. Verifica se nel passo accompagna un nome.',
    'usque':'Usque ad + accusativo indica il punto di arrivo. Usque a o ab + ablativo indica il punto di partenza.',
    'duo':'Concorda con il nome. Al nominativo usa duo al maschile e neutro, duae al femminile.',
    'tres':'Al nominativo e accusativo usa tres per maschile e femminile, tria per il neutro.',
    'mille':'Mille è invariabile. Al plurale milia può essere seguito dal genitivo, come in duo milia militum.',
    'plus':'Plus con il genitivo partitivo esprime una quantità maggiore, come in plus aquae.',
    'deni':'Numerale distributivo. Deni indica dieci per ciascuno.',
    'utrum':'In una domanda doppia cerca an, che introduce la seconda alternativa.',
    'o':'Davanti a un nome cerca il vocativo, la persona a cui ci si rivolge.',
    'inquam':'Spesso interrompe il discorso diretto. Traduci con «dico» e collega le due parti della battuta.',
    'quaeso':'Può introdurre una richiesta o interrompere la frase come inciso di cortesia.',
    'fas':'Fas est esprime ciò che è lecito secondo la norma divina. Cerca l’infinito che completa la frase.',
    'nefas':'Nefas est indica ciò che non è lecito. Cerca l’infinito che specifica l’azione.',
    'vae':'L’esclamazione può essere seguita da un dativo, come in vae victis, guai ai vinti.',
    'ne':'Con il congiuntivo può esprimere un divieto. Con quidem significa neppure.',
    'turpe':'Può essere il neutro di turpis. In turpe est cerca l’infinito che funge da soggetto.'
})
REGGENZE.update({
    'alius':'Alius si usa per un altro fra più persone o cose. Al genitivo singolare è frequente alterius. Alii … alii si rende con alcuni … altri.',
    'alter':'Alter indica l’altro fra due. Alter … alter significa l’uno … l’altro.',
    'uter':'Nelle domande si riferisce a due alternative. Uter vestrum significa chi di voi due.',
    'uterque':'Uterque indica entrambi considerati uno alla volta. Al singolare concorda spesso con un verbo singolare.',
    'nos':'Nostrum è il genitivo partitivo, come in nemo nostrum. Nostri può esprimere l’oggetto di un sentimento, come in amor nostri.',
    'vos':'Vestrum può indicare il gruppo da cui si sceglie, come in unus vestrum. Vestri può esprimere l’oggetto di un sentimento.',
    'se':'Non ha nominativo. Cerca il soggetto a cui si riferisce il riflessivo. Sibi indica spesso il destinatario.',
    'nemo':'Per il genitivo e l’ablativo sono comuni le forme di nullus. Il dativo nemini significa a nessuno.',
    'patria':'In patria con ablativo indica dove ci si trova. In patriam con accusativo indica dove si va.',
    'frons':'Il genitivo frondis indica il fogliame. Distinguilo da frontis, della fronte.',
    'frons2':'Il genitivo frontis indica la fronte. Distinguilo da frondis, del fogliame.',
    'insidiae':'Insidias parare significa tendere un agguato. Cerca il dativo che indica a chi è teso.',
    'coepio':'Coepi è una forma di perfetto. Cerca un infinito che indichi che cosa si cominciò a fare.',
    'odi':'Odi ha forma di perfetto e significato presente. Traduci con «odio». Oderam vale «odiavo».',
})

# Scheda consultabile dalle tabelle nominali. Esempi originali con uno stesso nome.
CASI_PRATICI=[
    ('Nominativo','Qual è il soggetto? Cerca la concordanza con il verbo.','Puella legit.','La ragazza legge.','Puella'),
    ('Genitivo','Di chi o di che cosa? Controlla da quale nome dipende.','Liber puellae est novus.','Il libro della ragazza è nuovo.','puellae'),
    ('Dativo','A chi è destinata la cosa? Controlla anche la reggenza del verbo.','Puellae librum do.','Do il libro alla ragazza.','Puellae'),
    ('Accusativo','Chi o che cosa? Cerca l’oggetto o una preposizione come ad.','Amicus puellam videt.','L’amico vede la ragazza.','puellam'),
    ('Vocativo','A chi si rivolge chi parla? Cerca un invito o un ordine.','Puella, audi!','Ragazza, ascolta!','Puella'),
    ('Ablativo','Con chi, con che cosa o da dove? Verifica preposizione e verbo.','Cum puella ambulo.','Cammino con la ragazza.','puella'),
]


def passage_alternatives(passages, by_form, key, lemmas):
    """I rinvii indiretti non univoci sono espliciti e non certificano il senso del passo."""
    known = set((OUT/'passi-ambigui.tsv').read_text(encoding='utf-8').splitlines())
    alternatives = {}
    for k,item in passages.items():
        candidates = by_form[key(item['focus'])]
        if k not in candidates:
            raise ValueError(f"Forma del passo non indicizzata per {k} / {item['focus']}")
        if item['direct'] or len(candidates)==1:
            continue
        row = '\t'.join([k,item['ref'],item['focus'],' '.join(sorted(candidates))])
        if row not in known:
            raise ValueError(f"Passo da ricontrollare: {row}")
        known.remove(row)
        alternatives[k] = sorted({lemmas[c] for c in candidates-{k}})
    if known:
        raise ValueError(f"Segnalazioni di ambiguità obsolete: {sorted(known)[:3]}")
    return alternatives

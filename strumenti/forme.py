"""Estensioni delle schede, basate sui modelli Collatinus e su WORDS."""
from collections import defaultdict
from pathlib import Path
import re
from morfologia import CASI, VERBI

def norm(w):
    return w.lower().replace("j","i").replace("v","u").replace('æ','ae').replace('œ','oe')

def load_words():
    lex=defaultdict(list)
    file=Path(__file__).resolve().parents[1]/'fonti/words/temi.tsv'
    for l in file.read_text().splitlines():
        num,r,s,p,t,kind=l.split('\t')
        info=kind.split()
        if info and info[0]=='V' and len(info)>=4 and info[1] in '123':
            dep=info[3]=='DEP'
            ending=('e' if info[1]=='2' else '')+('or' if dep else 'o')
            lex[norm(r+ending)].append((int(num),info[1],info[3],p,t))
        if info and info[0]=='PREP':
            lex[norm(r)].append((int(num),'prep',info[1],'',''))
    return lex
WORDS=load_words()

def table(title,labels,sg,pl):
    assert len(labels)==len(sg)==len(pl),(title,sg,pl)
    return dict(title=title,rows=[dict(label=k,singular=a,plural=b) for k,a,b in zip(labels,sg,pl)])

def nom(title,sg,pl):return table(title+' declinazione',CASI,sg,pl)
def end(r,s):return [r+t for t in s.split()]
def verb(name,words):return table(name,['1ª persona','2ª persona','3ª persona'],words[:3],words[3:])

NOMINALI={
 'moenia':('III','— — — — — —','moenia moenium moenibus moenia moenia moenibus'),
 'domus':('IV','domus domus domui domum domus domo','domus domuum domibus domos domus domibus'),
 'deus':('II','deus dei deo deum deus deo','dei deorum deis deos dei deis'),
 'filius':('II','filius filii filio filium fili filio','filii filiorum filiis filios filii filiis'),
 'vis':('III','vis — — vim vis vi','vires virium viribus vires vires viribus'),
 'res':('V','res rei rei rem res re','res rerum rebus res res rebus'),
 'dies':('V','dies diei diei diem dies die','dies dierum diebus dies dies diebus'),
 'spes':('V','spes spei spei spem spes spe','spes — — spes spes —'),
 'fides':('V','fides fidei fidei fidem fides fide','— — — — — —'),
 'castra':('II','— — — — — —','castra castrorum castris castra castra castris'),
 'arma':('II','— — — — — —','arma armorum armis arma arma armis'),
 'liberi':('II','— — — — — —','liberi liberorum liberis liberos liberi liberis'),
 'mos':('III','mos moris mori morem mos more','mores morum moribus mores mores moribus'),
 'iter':('III','iter itineris itineri iter iter itinere','itinera itinerum itineribus itinera itinera itineribus'),
 'os':('III','os ossis ossi os os osse','ossa ossium ossibus ossa ossa ossibus'),
 'cor':('III','cor cordis cordi cor cor corde','corda cordium cordibus corda corda cordibus'),
 'mus':('III','mus muris muri murem mus mure','mures murium muribus mures mures muribus'),
 'canis':('III','canis canis cani canem canis cane','canes canum canibus canes canes canibus'),
 'navis':('III','navis navis navi navem navis nave','naves navium navibus naves naves navibus'),
 'mater':('III','mater matris matri matrem mater matre','matres matrum matribus matres matres matribus'),
 'pater':('III','pater patris patri patrem pater patre','patres patrum patribus patres patres patribus'),
 'frater':('III','frater fratris fratri fratrem frater fratre','fratres fratrum fratribus fratres fratres fratribus')
}

def noun(k,l,m,s,g):
    if k=='jussus':
        return nom('IV',['—']*5+['iussu'],['—']*6)
    if k in NOMINALI:
        t,sg,pl=NOMINALI[k]
        return nom(t,sg.split(),pl.split())
    if m=='epulae' and l.endswith('ae'):
        return nom('I',['—']*6,end(l[:-2],'ae arum is as ae is'))
    if m=='castra' and l.endswith('a'):
        return nom('II',['—']*6,end(l[:-1],'a orum is a a is'))
    if k=='elegi':return nom('II',['—']*6,end('eleg','i orum is os i is'))
    if k=='munia':return nom('III',['—']*6,end('mun','ia ium ibus ia ia ibus'))
    if k in ('majores','optimates','fides2','ambages','grates'):
        r=s.split(',')[0]
        gen='um' if k in ('majores','ambages') else 'ium'
        plural=end(r,f'es {gen} ibus es es ibus')
        if k=='grates':plural=['grates','—','—','grates','—','—']
        return nom('III',['—']*6,plural)
    if k in ('vulgus','pelagus'):
        return nom('II',end(l[:-2],'us i o us us o'),['—']*6)
    if k=='plebes':return nom('V',end('pleb','es ei ei em es e'),['—']*6)
    if k=='patria':return nom('I',end('patri','a ae ae am a a'),end('patri','ae arum is as ae is'))
    if k=='avus':m='lupus'
    if k=='astus':g=''
    if m=='templum' and l.endswith('um'):
        return nom('II',end(l[:-2],'um i o um um o'),end(l[:-2],'a orum is a a is'))
    if k in ('jecur','litus','vulnus','nectar'):
        r=s.split(',')[0]
        return nom('III',[l,r+'is',r+'i',l,l,r+'e'],['—']*6 if k in ('nectar','jecur') else end(r,'a um ibus a a ibus'))
    if m=='apis' or k in ('parens','vesper2','aer') or (',' in s and m in ('miles','ciuis','dos')):
        r=s.split(',')[0]
        gen='ium' if m in ('ciuis','dos','apis') and k!='sedes' else 'um'
        plural=['—']*6 if k in ('aer','vesper2') else end(r,f'es {gen} ibus es es ibus')
        return nom('III',[l,r+'is',r+'i',r+'em',l,r+'e'],plural)
    if any(w in g for w in ('pl.','sing.','cf.','indécl')):return
    if m in ('manus','lacus','acus') and l.endswith('us'):
        r=l[:-2]
        dat='ubus' if m in ('lacus','acus') else 'ibus'
        return nom('IV',end(r,'us us ui um us u'),end(r,f'us uum {dat} us us {dat}'))
    if m=='cornu' and l.endswith('u'):
        return nom('IV',end(l[:-1],'u us u u u u'),end(l[:-1],'ua uum ibus ua ua ibus'))
    if m in ('uita','dea') and l.endswith('a'):
        dat='abus' if k in ('dea','filia') else 'is'
        return nom('I',end(l[:-1],'a ae ae am a a'),end(l[:-1],f'ae arum {dat} as ae {dat}'))
    if m in ('lupus','deus','filius') and l.endswith('us'):
        return nom('II',end(l[:-2],'us i o um e o'),end(l[:-2],'i orum is os i is'))
    if m in ('ager','puer') and l.endswith('er'):
        r=l[:-2]+'r' if m=='ager' else l
        return nom('II',[l,r+'i',r+'o',r+'um',l,r+'o'],end(r,'i orum is os i is'))
    if m in ('animal','mare') and k!='nectar':
        r=s if s else (l[:-1] if l.endswith('e') else l)
        if r.isalpha():return nom('III',[l,r+'is',r+'i',l,l,r+'i'],end(r,'ia ium ibus ia ia ibus'))
    if m=='dies' and l.endswith('es'):
        # Molti nomi di V hanno solo alcune forme al plurale.
        return nom('V',end(l[:-2],'es ei ei em es e'),['—']*6)
    if m=='turris' and l.endswith('is'):
        return nom('III',end(l[:-2],'is is i im is i'),end(l[:-2],'es ium ibus es es ibus'))

def adjective(k,l,m,s):
    if k=='acer':
        return [nom('Maschile · III','acer acris acri acrem acer acri'.split(),end('acr','es ium ibus es es ibus')),
                nom('Femminile · III','acris acris acri acrem acris acri'.split(),end('acr','es ium ibus es es ibus')),
                nom('Neutro · III','acre acris acri acre acre acri'.split(),end('acr','ia ium ibus ia ia ibus'))]
    if k in ('parens','tres','solus','unus','totus','ullus','nullus','alius','alter','quantuscumque'):return []
    ans=[]
    if m in ('doctus','aureus','nonus','meus','miser','pulcher','multus') and l.endswith(('us','er','ur')):
        root=l[:-2]+'r' if m=='pulcher' else l if m=='miser' else l[:-2]
        voc='mi' if k=='meus' else root+'e' if l.endswith('us') else l
        ans.append(nom('Maschile · II',[l,root+'i',root+'o',root+'um',voc,root+'o'],end(root,'i orum is os i is')))
        ans.append(nom('Femminile · I',end(root,'a ae ae am a a'),end(root,'ae arum is as ae is')))
        ans.append(nom('Neutro · II',end(root,'um i o um um o'),end(root,'a orum is a a is')))
    elif m in ('fortis','facilis','infans') and s.isalpha():
        neuter=s+'e' if l.endswith('is') else l
        ans.append(nom('Maschile e femminile · III',[l,s+'is',s+'i',s+'em',l,s+'i'],end(s,'es ium ibus es es ibus')))
        ans.append(nom('Neutro · III',[neuter,s+'is',s+'i',neuter,neuter,s+'i'],end(s,'ia ium ibus ia ia ibus')))
    return ans

def verbs(k,l,m,pf):
    if k in ('odi','memini','coepio','oporteo','aio','inquam','quaeso') or k in VERBI:return [],None
    dep=l.endswith('or')
    r=l[:-2] if dep else l[:-1]
    if m in ('capio','facio','audio','scio','patior','morior','potior','moneo','uereor'):r=r[:-1]
    endings={
        'amo':'o as at amus atis ant are','moneo':'eo es et emus etis ent ere',
        'lego':'o is it imus itis unt ere','dico':'o is it imus itis unt ere',
        'capio':'io is it imus itis iunt ere','facio':'io is it imus itis iunt ere',
        'audio':'io is it imus itis iunt ire','scio':'io is it imus itis iunt ire',
        'imitor':'or aris atur amur amini antur ari','uereor':'eor eris etur emur emini entur eri',
        'sequor':'or eris itur imur imini untur i','patior':'ior eris itur imur imini iuntur i',
        'morior':'ior eris itur imur imini iuntur i','potior':'ior iris itur imur imini iuntur iri',
        'edo':'o is it imus itis unt ere'
    }
    if m in ('fero','eo','fio','sum','absum') and l.endswith(m if m!='absum' else 'sum'):
        if m=='absum':m='sum'
        r=l[:-len(m)]
        endings.update(fero='fero fers fert ferimus fertis ferunt ferre',eo='eo is it imus itis eunt ire',fio='fio fis fit fimus fitis fiunt fieri',sum='sum es est sumus estis sunt esse')
    if m not in endings or k in ('orior','exorior','adorior','oborior','coorior','reor'):return [],None
    forms=end(r,endings[m])
    if forms[0]!=l:return [],None
    tables=[verb('Indicativo presente',forms[:6])]
    if not dep and pf and pf.isalpha() and m!='fio':
        tables.append(verb('Indicativo perfetto',end(pf,'i isti it imus istis erunt')))
    return tables,forms[-1]

def enrich(k,l,m,s,g,category,card):
    card=card or dict(sections=[],paradigm='',note='')
    tables=card['sections']
    if category.startswith('sostantivo'):
        t=noun(k,l,m,s,g)
        if t:card['sections']=[t]
    if category.startswith(('aggettivo','pronome')):
        card['sections']=pronominali(k) or adjective(k,l,m,s)
    if category=='verbo' and not tables:
        extra,inf=verbs(k,l,m,s.split(',')[0])
        if extra:
            card['sections']=extra
            card['infinitive']=inf
    if category=='verbo' and card['paradigm']:
        card['infinitive']=card['paradigm'].split(' · ')[-1]
    choices=WORDS.get(norm(l),[])
    if category.startswith('preposizione'):
        card['cases']=sorted({x[2] for x in choices if x[1]=='prep' and x[2] in ('GEN','ACC','ABL','DAT')})
        if k in ('a','e','ex','de','cum','pro','coram','sine'):card['cases']=['ABL']
        elif k in ('in','sub'):card['cases']=['ABL','ACC']
        elif k in ('usque','insuper'):card['cases']=[]
    elif category=='verbo':
        conj={'amo':'1','moneo':'2','lego':'3','dico':'3','capio':'3','audio':'3','imitor':'1','sequor':'3','uereor':'2','patior':'3','potior':'3'}.get(m)
        matches=[row for row in choices if row[1]==conj]
        types={x[2] for x in matches}
        if len(types)==1 and next(iter(types)) in ('TRANS','INTRANS','DAT','GEN','ABL','DEP'):
            card['kind']=next(iter(types))
        if matches and card.get('infinitive') and not card.get('paradigm') and not l.endswith('or'):
            stems={(p,t) for n,c,v,p,t in matches if p not in ('zzz','') and t not in ('zzz','') and norm(p)==norm(s.split(',')[0])}
            if len(stems)==1:
                p,t=next(iter(stems))
                card['paradigm']=' · '.join([l,card['sections'][0]['rows'][1]['singular'],p.replace('j','i')+'i',t.replace('j','i')+'um',card['infinitive']])
    if k in ('trecenti','quingenti','octingenti','bini'):
        genitive='um' if k=='bini' else 'orum'
        endings=(f'i {genitive} is os i is','ae arum is as ae is',f'a {genitive} is a a is')
        card['sections']=[nom(g+' · Numerale',['—']*6,end(l[:-1],suffixes))
                          for g,suffixes in zip(('Maschile','Femminile','Neutro'),endings)]
    if k in ('duo','tres','ambo'):
        card['sections']=[nom(g+' · Numerale',['—']*6,v.split()) for g,v in zip(
            ('Maschile','Femminile','Neutro'),
            ('ambo amborum ambobus ambos ambo ambobus','ambae ambarum ambabus ambas ambae ambabus','ambo amborum ambobus ambo ambo ambobus') if k=='ambo' else
            ('duo duorum duobus duos duo duobus','duae duarum duabus duas duae duabus','duo duorum duobus duo duo duobus') if k=='duo' else
            ('tres trium tribus tres tres tribus','tres trium tribus tres tres tribus','tria trium tribus tria tria tribus'))]
    return card

# Nominativo, genitivo, dativo, accusativo, ablativo. Una variante per cella.
def pronominali(k):
    generi=['Maschile','Femminile','Neutro']
    def tre(sing,plur):
        return [table(g+' · Declinazione pronominale',CASI[:4]+CASI[5:],a.split(),b.split())
                for g,a,b in zip(generi,sing,plur)]
    if k in ('qui2','quis','quicumque','quidam','aliquis','quisque','aliqui'):
        sg=['qui cuius cui quem quo','quae cuius cui quam qua','quod cuius cui quod quo']
        pl=['qui quorum quibus quos quibus','quae quarum quibus quas quibus','quae quorum quibus quae quibus']
        if k in ('quis','aliquis','quisque'):
            sg[0]='quis cuius cui quem quo'
            sg[2]='quid cuius cui quid quo'
        if k in ('aliquis','aliqui'):
            sg[1]='qua cuius cui quam qua'
            pl[2]='qua quorum quibus qua quibus'
        def modify(w):
            if k=='quidam':return w.removesuffix('m')+('n' if w.endswith('m') else '')+'dam'
            if k in ('aliquis','aliqui'):return 'ali'+w
            return w+{'quicumque':'cumque','quisque':'que'}.get(k,'')
        return tre(*[[' '.join(modify(w) for w in row.split()) for row in group] for group in [sg,pl]])
    if k=='hic':
        return tre(['hic huius huic hunc hoc','haec huius huic hanc hac','hoc huius huic hoc hoc'],
                   ['hi horum his hos his','hae harum his has his','haec horum his haec his'])
    if k=='is':
        return tre(['is eius ei eum eo','ea eius ei eam ea','id eius ei id eo'],
                   ['ei eorum eis eos eis','eae earum eis eas eis','ea eorum eis ea eis'])
    if k=='idem':
        return tre(['idem eiusdem eidem eundem eodem','eadem eiusdem eidem eandem eadem','idem eiusdem eidem idem eodem'],
                   ['iidem eorundem iisdem eosdem iisdem','eaedem earundem iisdem easdem iisdem','eadem eorundem iisdem eadem iisdem'])
    roots={'ille':'ill','ipse':'ips','iste':'ist','uter':'utr','uterque':'utr','neuter':'neutr','unus':'un',
           'ullus':'ull','nullus':'null','solus':'sol','alius':'ali','alter':'alter','totus':'tot'}
    if k in roots:
        r=roots[k]
        m=k.removesuffix('que')
        n=r+('ud' if k in ('alius','ille','iste') else 'um')
        gen=r+'ius' if k!='alius' else 'alterius'
        dat=r+'i' if k!='alius' else 'alii'
        sg=[f'{m} {gen} {dat} {r}um {r}o',f'{r}a {gen} {dat} {r}am {r}a',f'{n} {gen} {dat} {n} {r}o']
        pl=[' '.join(end(r,s)) for s in ('i orum is os is','ae arum is as is','a orum is a is')]
        if k=='uterque':
            sg,pl=[[' '.join(w+'que' for w in row.split()) for row in group] for group in [sg,pl]]
        return tre(sg,pl)
    personal={'ego':('ego mei mihi me me','— — — — —'),'tu':('tu tui tibi te te','— — — — —'),
              'nos':('— — — — —','nos nostri nobis nos nobis'),'vos':('— — — — —','vos vestri vobis vos vobis'),
              'se':('— sui sibi se se','— sui sibi se se'),'nemo':('nemo nullius nemini neminem nullo','— — — — —')}
    if k in personal:
        a,b=personal[k]
        return [table('Declinazione pronominale',CASI[:4]+CASI[5:],a.split(),b.split())]
    return []

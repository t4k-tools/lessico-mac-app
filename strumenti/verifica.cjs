// Prova del JavaScript incorporato mediante un DOM minimale. Non misura il layout.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(__dirname+'/../Dizionario.html','utf8');
class Element {
 constructor(){this.value='';this.children=[];this.dataset={}}
 append(...args){this.children.push(...args)}
 replaceChildren(...args){this.children=args}
 setAttribute(k,v){this[k]=v}
 cloneNode(){return new Element()}
}
const els=new Map(), get=s=>{if(!els.has(s))els.set(s,new Element());return els.get(s)};
const nav=['auto','la','it'].map(lang=>Object.assign(new Element(),{dataset:{lang}}));
const store=new Map();
const systemDark={matches:false,addEventListener(_,fn){this.update=fn}};
const context={document:{documentElement:get('html'),querySelector:get,querySelectorAll:()=>nav,createElement:()=>new Element()},window:{scrollTo(){},matchMedia:()=>systemDark},
 localStorage:{getItem:k=>store.get(k),setItem:(k,v)=>store.set(k,v),removeItem:k=>store.delete(k)}};
const initTheme=html.split('<script id="theme-init">')[1].split('</script>')[0];
const start=()=>vm.runInNewContext(initTheme+'\n'+html.split('<script>')[1].split('</script>')[0],{...context});
start();
const lookup=q=>{
 get('#search').value=q;get('#search').oninput();
 return get('#list').children.filter(e=>e.className==='result').map(e=>e.children[0].children[0].children.find(e=>e.className==='line').children[0].textContent)
};
for(const [q,lemma] of Object.entries({amāvī:'amo',TULI:'fero',puellae:'puella',regis:'rex',urbibus:'urbs',guerra:'bellum',libro:'liber',citta:'urbs',jus:'ius',uideo:'video',morte:'mors',fuerunt:'sum',legere:'lego',bibliothecae:'bibliotheca',alleanza:'foedus',nove:'novem'})){
 assert(lookup(q).slice(0,5).includes(lemma),q);
}
assert.deepEqual(lookup('liber').slice(0,2),['liber','liber']);
get('#list').children[0].children[1].onclick();get('#search').value='';start();get('#saved').onclick();
assert.equal(get('#list').children.length,1);get('#saved').onclick();
nav[2].onclick();assert.equal(lookup('amare')[0],'amo');assert.equal(lookup('puellae').length,0);
nav[1].onclick();assert.equal(lookup('amavissent')[0],'amo');assert.equal(lookup('zzzzzzz').length,0);
console.log('OK. Ricerca, direzioni, preferiti, omografi e nessun risultato.');
function detailText(term){
 lookup(term);
 const d=get('#list').children[0].children[0];
 d.open=true;d.ontoggle();
 function read(node){return [node.textContent,...node.children.map(read)].join(' ')}
 return read(d)
}
for(const [word,expected] of [['tuli',['Ho portato il libro al maestro','Indicativo perfetto','Parola per parola','Caes.']],['puellae',['Genitivo singolare','alla ragazza','della ragazza','I sei casi con esempi','Cammino con la ragazza.']],['utor',['ablativo','Il soldato usa la spada']]]){
 const detail=detailText(word);
 for(const phrase of expected)assert(detail.includes(phrase),phrase)
}
console.log('OK. Schede, letture, esempi tradotti e passi.');
nav[0].onclick();
assert(detailText('amare').includes('Infinito presente'));
nav[2].onclick();
assert(!detailText('amare').includes('Possibili letture di amare'));
get('#saved').onclick();get('#saved').onclick();
assert.equal(get('#search').value,'amare');
assert.equal(nav[2]['aria-pressed'],true);
nav[1].onclick();lookup('a');
const first=get('#list').children[0].children[0];
first.open=true;first.ontoggle();
get('#more').onclick();
assert.equal(get('#list').children.length,60);
assert.equal(get('#list').children[0].children[0],first);
assert.equal(first.open,true);
console.log('OK. Ricerca bilingue, ripristino dai preferiti e paginazione.');

const theme=()=>get('html').dataset.theme;
assert.equal(theme(),'light');
systemDark.matches=true;systemDark.update();
assert.equal(theme(),'dark');
get('#theme').onclick();
assert.equal(theme(),'light');
assert.equal(get('#theme')['aria-label'],'Passa alla modalità scura');
assert.equal(get('#list').children[0].children[0],first);
assert(first.open);
start();
assert.equal(theme(),'light');
get('#theme').onclick();
assert.equal(theme(),'dark');
systemDark.matches=false;systemDark.update();
assert.equal(theme(),'dark');
get('#system-theme').onclick();
assert.equal(theme(),'light');
assert.equal(store.has('lessico-tema-1'),false);
systemDark.matches=true;systemDark.update();
assert.equal(theme(),'dark');
context.localStorage.setItem=()=>{throw new Error('scrittura bloccata')};
get('#theme').onclick();
assert.equal(theme(),'light');
assert.equal(get('#theme-warning').hidden,false);
console.log('OK. Lampadina, tema di sistema, persistenza, scheda aperta e archivio bloccato.');
for(const [term,expected] of [['puellae','quattro funzioni'],['tuli','Perché tuli viene da fero'],['regis','regem'],['ut','Finale o consecutiva?'],['utor','Novo e libro'],['timeo','Temo che non venga']]){
 const text=detailText(term);
 assert(text.includes('Grammatica ·')&&text.includes(expected)&&text.includes('Allen e Greenough'),term)
}
console.log('OK. Regole, fonti ed esempi grammaticali.');
nav[1].onclick();
for(const [term,expected] of [
 ['puella','Ablativo singolare'],['puellae.','Possibili letture di puellae'],
 ['bellum','Accusativo singolare'],['rex,','Vocativo singolare'],
 ['victis','Participio perfetto passivo'],['amabat','Indicativo imperfetto · 3ª persona singolare'],
 ['fuerant','Indicativo piuccheperfetto'],['domi','Locativo singolare'],['mecum','con me'],
 ['inquit','dice o disse'],['memineram','Indicativo piuccheperfetto'],['oderam','Indicativo piuccheperfetto'],
 ['amatur','Indicativo presente passivo'],['legite','Imperativo presente'],
 ['puellae','Genitivo singolare'],['mālum','mela'],['ŏs','osso'],['dĭco','dedicare']
])assert(detailText(term).includes(expected),term);
assert.deepEqual(lookup('victis'),['vinco']);
assert.equal(lookup('intra')[0],'intra');
assert(lookup('intra').includes('intro'));
assert(detailText('ăcer').includes('acero'));
assert(detailText('ācer').includes('acuto'));
assert.equal(lookup('interfuit')[0],'intersum');
assert.equal(lookup('introierunt')[0],'introeo');
assert.equal(lookup('ambabus')[0],'ambo');
assert.equal(lookup('quingenta')[0],'quingenti');
assert(detailText('iussu').includes('per ordine del re'));
for(const [term,lemma,reading] of [
 ['sedentem','sedeo','accusativo singolare'],['afferri','adfero','Infinito presente passivo'],
 ['fertur','fero','Indicativo presente passivo'],['attulisset','adfero','Congiuntivo piuccheperfetto'],
 ['abessent','absum','Congiuntivo imperfetto'],['abisse','abeo','Infinito perfetto'],
 ['euntium','eo','genitivo plurale'],['morituri','morior','Participio futuro'],
 ['proficiscere','proficiscor','Imperativo presente deponente'],['nosse','nosco','forma contratta'],
 ['fiet','fio','Indicativo futuro'],['praestitit','praesto','Indicativo perfetto'],
 ['ambulavimus','ambulo','Indicativo perfetto'],['locuti','loquor','di un deponente']
]){
 assert.equal(lookup(term)[0],lemma,term);
 assert(detailText(term).includes(reading),term);
}
const gerund=detailText('legendum');
assert(gerund.includes('Gerundio · accusativo')&&gerund.includes('Gerundivo · accusativo'));
assert(lookup('amanti').includes('amo')&&lookup('amanti').includes('amans'));
assert(detailText('amans').includes('può riferirsi anche a «amo»'));
console.log('OK. Forme verbali, letture multiple e rinvii ambigui.');
assert(!detailText('puell').includes('Possibili letture di puell'));
const war=detailText('bellum');
assert(war.includes('I Romani conducono una guerra.') && war.indexOf('I Romani conducono')<war.indexOf('Parliamo della guerra'));
assert(lookup('lege').includes('lego') && lookup('lege').includes('lex'));
nav[2].onclick();
for(const [term,expected] of [['poiche','quoniam'],['percio','ideo'],['diversita','diversitas'],['è','sum'],['sono','sum'],['ho','habeo'],['quante volte','quotiens']]){
 assert.equal(lookup(term)[0],expected,term)
}
assert.deepEqual(lookup('poiche'),lookup('poiché'));
assert(!detailText('amare').includes('Possibili letture di amare'));
get('#direction').value='la';get('#direction').onchange();
assert(detailText('amare').includes('Possibili letture di amare'));
console.log('OK. Lemmi esatti, punteggiatura, quantità, direzione compatta e ricerche italiane.');

nav[1].onclick();
const modal=get('#italian-dialog');
modal.showModal=()=>{modal.open=true};
modal.close=()=>{modal.open=false};
function italianText(word,translation) {
 lookup(word);
 const d=get('#list').children[0].children[0];
 const links=d.children[0].children.find(node=>node.className==='gloss').children;
 const link=links.find(b=>b.textContent===translation);
 assert(link,word+' → '+translation);
 let prevented=false;
 link.onclick({preventDefault(){prevented=true},stopPropagation(){}});
 assert(prevented&&modal.open);
 function read(node){return [node.textContent,...node.children.map(read)].join(' ')}
 const result=read(get('#italian-content'));
 get('#close-italian').onclick();
 assert(!modal.open&&get('#search').value===word);
 return result
}
const nessuno=italianText('nemo','nessuno');
assert(nessuno.includes('ne ipse unus')&&nessuno.includes('Neminem video'));
assert(italianText('nullus','nessuno').includes('Pronome indefinito'));
assert(italianText('amo','voler bene').includes('Wikizionario'));
assert(italianText('fero','sopportare').includes('Etimologia'));
assert(italianText('possum','essere in grado di').includes('singole parole'));
console.log('OK. Italiano, accezioni, locuzioni e ritorno al latino.');
assert(italianText('se','si').includes('1. Pronome'));
assert(italianText('si','se').includes('1. Congiunzione'));
assert(italianText('sum','essere').includes('1. Verbo'));
assert(italianText('possum','potere').includes('1. Verbo'));
assert(italianText('quaestor','questore').includes('Roma antica'));
for(const [term,lemma] of [['fac','facio'],['fer','fero'],['ait','aio'],['aiunt','aio'],['dicentem','dico'],
  ['sese','se'],['affero','adfero'],['non\u00a0vult','nolo'],['non  vult','nolo'],['senatusque','senatus']]){
 assert.equal(lookup(term)[0],lemma,term);
 assert.equal(get('#italian-hits').children.length,0)
}
nav[2].onclick();
for(const [term,lemma] of [['si','se'],['sì','ita'],['se','si'],['sé','se'],['questore','quaestor'],['è','sum'],
 ['«un po’»','aliquantum'],["po'",'aliquantum'],['essere   in grado di','possum']]){
 assert.equal(lookup(term)[0],lemma,term)
}
assert.equal(lookup('questeur').length,0);
for(const word of ['acero','bicchiere','città','se','sé','si','sì']){
 const latin=lookup(word==='città'?'citta':word);
 if(word==='acero')assert.equal(latin[0],'acer');
 if(word==='bicchiere')assert.equal(latin.length,0);
 const hits=get('#italian-hits').children;
 assert.equal(hits.length,2);
 assert.equal(hits[1].textContent,word);
 hits[1].onclick();
 assert(modal.open);
 assert.equal(get('#italian-content').children[1].children[0].textContent,word);
 get('#close-italian').onclick()
}
nav[1].onclick();lookup('a');get('#more').onclick();
const current=get('#list').children[40],mark=current.children[1];
current.children[0].open=true;current.children[0].ontoggle();
if(!mark['aria-pressed'])mark.onclick();
get('#saved').onclick();
const savedButton=get('#list').children.map(row=>row.children[1]).find(b=>b['aria-label']===mark['aria-label']);
savedButton.onclick();
get('#saved').onclick();
assert.equal(get('#list').children.length,60);
assert.equal(get('#list').children[40],current);
assert(current.children[0].open&&!mark['aria-pressed']);
console.log('OK. Omografi, titoli, forme e rientro dopo la rimozione dai preferiti.');
nav[1].onclick();
assert(italianText('praesto','fornire').includes('mettere a disposizione'));
assert(italianText('nec','e non').includes('Collega'));
assert(detailText('consulo').includes('Consulto mio padre'));
assert(detailText('desine').includes('Smetti di piangere'));
console.log('OK. Nuove traduzioni e costruzioni dei verbi.');

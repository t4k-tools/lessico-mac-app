// Esegue il JavaScript distribuito in due contesti isolati, con una memoria comune.
// Il DOM minimo riproduce i comandi e il contenuto testuale, senza misurare la grafica.
const assert = require('node:assert/strict');
const vm = require('node:vm');
const fs = require('node:fs');
const path = require('node:path');
const html = fs.readFileSync(path.join(__dirname, '../Dizionario.html'), 'utf8');
const program = Array.from(html.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g), m => m[1]).join('\n');
const store = new Map();
class Element {
  constructor() { this.value = ''; this.children = []; this.dataset = {}; }
  append(...items) { this.children.push(...items); }
  replaceChildren(...items) { this.children = items; }
  setAttribute(name, value) { this[name] = value; }
  cloneNode() { return new Element(); }
  text() { return [this.textContent, ...this.children.map(c => c.text())].join(' '); }
}
function tab(diagnostic = false) {
  const elements = new Map();
  function get(name) {
    if (!elements.has(name)) elements.set(name, new Element());
    return elements.get(name);
  }
  const nav = ['auto', 'la', 'it'].map(lang => Object.assign(new Element(), {dataset: {lang}}));
  const probe = `
    mode='la';
    const analyses={}, firstExamples={}, terms=new Map(), order={};
    for (const v of entries) {
      const c=cards[v.id];
      if(c.sections.length || c.additional?.[v.k]){
        field.value=v.lemma;
        const d=row(v,'').children[0];
        d.open=true;d.ontoggle();
        const detail=d.children[1].children;
        analyses[v.id]=detail[0]?.textContent?.startsWith('Possibili letture di ')?detail[1].children.length:0;
        firstExamples[v.id]=detail.find(n=>n.className==='example')?.children[2].textContent;
      }
      for(const term of v.it)terms.set(term, (terms.get(term)||0)+1)
    }
    mode='it';
    for (const [q,n] of terms) if(n>1){
      field.value=q;render();
      order[q]=matchesPage.filter(o=>o.v.it.includes(q)).map(o=>o.v.id)
    }
    JSON.stringify({analyses,firstExamples,order})
  `;
  const result = vm.runInNewContext(program + (diagnostic ? '\n'+probe : ''), {
    document: {documentElement: get('html'), querySelector: get, querySelectorAll: () => nav, createElement: () => new Element()},
    window: {scrollTo() {}, matchMedia: () => ({matches: false, addEventListener() {}})},
    localStorage: {get length() { return store.size; }, key: i => [...store.keys()][i], getItem: k => store.get(k), setItem: (k,v) => store.set(k,v), removeItem: k => store.delete(k)}
  });
  if(diagnostic)return result;
  function search(term, direction) {
    get('#search').value = term;
    nav.find(e => e.dataset.lang === direction).onclick();
    return get('#list').children.filter(e => e.className === 'result');
  }
  return {
    print(term, direction) {
      const first = search(term, direction).slice(0, 3);
      const hits = first.map(item => {
        const d = item.children[0];
        d.open = true;
        d.ontoggle();
        return item.children[1]['aria-label'].replace('Salva nei preferiti ', '') +
          (d.text().includes('Possibili letture di ') ? ' [letture]' : '');
      });
      console.log(term, hits.join(' | ') || 'nessun risultato');
    },
    toggle(term) {
      search(term, 'la')[0].children[1].onclick();
      console.log('Archivio dopo', term, [...store.keys()].filter(k=>store.get(k)==='1'));
    },
    saved() { get('#saved').onclick(); return get('#count').textContent; }
  };
}
if(process.argv.includes('--audit')){
  process.stdout.write(tab(true));
} else {
const a = tab(), b = tab();
for (const term of ['puella','puellae','puellae.','bellum','victis','amabat','mālum','dĭco','mecum','inquit','memineram','oderam','nonne','quotiens']) a.print(term,'la');
for (const term of ['poiche','poiché','percio','perciò','diversita','diversità','è','sono']) a.print(term,'it');
a.toggle('puella');
b.toggle('bellum');
assert.equal(tab().saved(), '2 voci');
a.toggle('puella');
assert.equal(tab().saved(), '1 voce');
store.clear();
store.set('lessico-preferiti-1', JSON.stringify(['puella','bellum']));
assert.equal(tab().saved(), '2 voci');
tab().toggle('bellum');
assert.equal(tab().saved(), '1 voce');
console.log('OK. Preferiti in due pagine, rimozione e compatibilità con il formato precedente.');
}

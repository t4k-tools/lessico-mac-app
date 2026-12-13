// Esegue lo script distribuito. Memoria isolata, senza scrivere preferiti reali.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const html=fs.readFileSync(path.join(__dirname,'../../Dizionario.html'),'utf8');
const program=[...html.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g)].map(m=>m[1]).join('\n');
class Element {
 constructor(){this.value='';this.children=[];this.dataset={}}
 append(...args){this.children.push(...args)}
 replaceChildren(...args){this.children=args}
 setAttribute(k,v){this[k]=v}
 cloneNode(){return new Element()}
}
const els=new Map();
function get(name){if(!els.has(name))els.set(name,new Element());return els.get(name)}
const tests={it:["nessuno","bicchiere","acero","questore","questeur","là","la","si","sì","se","sé","fatto","dà","da","essere in grado di","essere  in grado di","città","e","è","po'","un po'"],
 la:["ait","fac","fer","dic","duc","non  vult","non vult","non\u00a0vult","sese","affero","senatusque","dicentem","qui","mālum","malum"]};
vm.runInNewContext(program+`
for(const [direction,terms] of Object.entries(tests)){
 mode=direction;
 for(const term of terms){
  field.value=term;refresh();
  console.log(term,matchesPage.slice(0,4).map(o=>o.v.id+'('+o.rank+')').join(','))
 }
}
for(const word of Object.keys(italian.articles)){
 const input=searchText(word);
 if(!italianTitles(norm(input),spelling(input)).includes(word))throw new Error('Titolo irreperibile '+word)
}
field.value='a';refresh();
$('#more').onclick();
list.children[40].children[0].open=true;
console.log('Prima dei preferiti',field.value,list.children.length,list.children[40].children[0].open);
$('#saved').onclick();$('#saved').onclick();
if(list.children.length!==60||!list.children[40]?.children[0].open)throw new Error('Scheda non ripristinata');
console.log('Al ritorno',field.value,list.children.length,list.children[40]?.children[0].open);
`,{console,tests,document:{documentElement:get('html'),querySelector:get,querySelectorAll:()=>[],createElement:()=>new Element()},
window:{scrollTo(){},matchMedia:()=>({matches:false,addEventListener(){}})},
localStorage:{getItem(){return null},length:0,key(){return null}}});

"""Costruisce il rapporto filtrabile a partire dai CSV della stessa analisi."""
import csv,json
from pathlib import Path
root=Path(__file__).resolve().parent
sheets=[
 ('frasi-candidate','Frasi da recuperare','La forma appartiene a un solo ID latino nell’indice. Leggi la frase e verifica il senso prima di adattare la spiegazione alla nuova parola.'),
 ('priorita-esempi','Prime mille senza frase','Voci ordinate per frequenza decrescente. Il numero di candidati indica quante frasi tradotte potrebbero essere riutilizzate.'),
 ('ordine-significati','Ordine dei significati','La categoria corrispondente a quella latina compare più avanti nella voce italiana. Verifica prima di riordinare. Una traduzione può cambiare categoria.'),
 ('traduzioni-scoperte','Traduzioni senza voce','Controlla prima il testo della traduzione. Correggi i residui in altre lingue prima di redigere nuove voci.'),
 ('titoli-italiani','Titoli difficili da trovare','La voce italiana esiste ma manca la chiave esatta fra le traduzioni. Il prefisso può ancora restituire altre parole.'),
 ('forme-ud','Forme latine assenti','Confronto con UD Latin Perseus. Sono inclusi frammenti di parola e abbreviazioni. Verifica le forme e la grafia del lemma prima di proporre aggiunte.'),
 ('copertura-ud','Copertura per categoria','Ogni occorrenza è contata una volta. Una grafia diversa può essere una variante legittima. VERB indica i verbi e AUX gli ausiliari.')]
data=[]
for name,title,description in sheets:
    with (root/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        header,*rows=csv.reader(f)
    assert rows and all(len(row)==len(header) for row in rows)
    data.append(dict(name=name,title=title,description=description,header=header,rows=rows))
page="""<!doctype html>
<html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Lessico · Revisione del vocabolario</title>
<style>
*{box-sizing:border-box} :root{color-scheme:light dark;--paper:#fff;--ink:#202122;--muted:#50575e;--link:#325eb5;--border:#c8ccd1;--panel:#f6f8fa}
@media(prefers-color-scheme:dark){:root{--paper:#101418;--ink:#eaecf0;--muted:#bcc3cf;--link:#96baff;--border:#485361;--panel:#1b222a}}
body{margin:auto;max-width:76rem;padding:clamp(1rem,3vw,2.4rem);font:1rem/1.5 system-ui,sans-serif;color:var(--ink);background:var(--paper)}
h1,h2{font-family:Georgia,serif;font-weight:400;line-height:1.15}h1{font-size:clamp(2rem,4vw,3rem);margin:.6rem 0}h2{font-size:1.5rem}
a,button{color:var(--link)}header,footer{font-size:.92rem;color:var(--muted)}header,nav,.tools{display:flex;align-items:center;gap:.8rem;flex-wrap:wrap;justify-content:space-between}
article{border-block:1px solid var(--border);margin:1.5rem 0;padding-bottom:.5rem}p{max-width:82ch}
label{display:grid;gap:.35rem;font-weight:600;flex:1 1 16rem;min-width:0}select,input,button{padding:.6rem;font:inherit;font-weight:400;border:1px solid var(--border);border-radius:.32rem;background:var(--paper);min-width:0;max-width:100%;min-height:44px}
select,input{color:var(--ink);width:100%}button:enabled{cursor:pointer}button:disabled{opacity:.55}
.scroll{overflow:auto;max-height:58vh;margin-top:1rem;border:1px solid var(--border)}
table{border-collapse:separate;border-spacing:0;font-size:.95rem;width:100%;text-align:left}th,td{padding:.65rem;vertical-align:top;border-bottom:1px solid var(--border);min-width:6.4rem;max-width:24rem;overflow-wrap:anywhere}
th{position:sticky;top:0;background:var(--panel);text-transform:capitalize}tbody tr:hover{background:var(--panel)}
nav{margin:1rem 0}.muted{color:var(--muted)} footer{padding-top:1rem;border-top:1px solid var(--border)}
</style>
<header><span>Lessico · 13 dicembre 2026</span><a href="README.md">Rapporto e metodo</a></header>
<h1>Revisione del vocabolario</h1>
<p>10.000 lemmi latini e 7.162 schede italiane. Le tabelle raccolgono casi da controllare. La stessa voce può comparire in più elenchi.</p>
<article><h2>Tre verifiche da cui partire</h2>
<p><b>se → si</b> apre la nota musicale. Per tradurre serve il pronome riflessivo.</p>
<p><b>quaestor → questore</b> richiede di correggere la traduzione «il questeur». La voce italiana è già presente.</p>
<p><b>dicentem → dico</b> richiede il participio presente. La ricerca latina non lo riconosce.</p></article>
<section aria-label="Elenchi di revisione"><div class="tools">
<label>Elenco<select id="dataset"></select></label>
<label>Filtra nelle colonne<input id="query" type="search" placeholder="Prova dolor, sum o una forma latina"></label>
</div>
<p class="muted" id="desc"></p>
<div class="tools"><strong id="status" role="status"></strong><a id="download" download>Scarica il CSV completo</a></div>
<div class="scroll" tabindex="0" role="region" aria-label="Risultati scorrevoli"><table aria-describedby="desc"><thead></thead><tbody></tbody></table></div>
<nav aria-label="Pagine"><button id="back">← Precedente</button><span id="position"></span><button id="next">Successiva →</button></nav>
</section>
<footer>I dati sono locali. I due elenchi UD derivano da <a href="https://github.com/UniversalDependencies/UD_Latin-Perseus">UD Latin Perseus e autori</a>, aggregati e confrontati con Lessico, <a href="https://creativecommons.org/licenses/by-nc-sa/2.5/">CC BY-NC-SA 2.5</a>. <a href="../../README.md">Fonti di Lessico</a>.</footer>
<script>
const data=DATASET, el=s=>document.querySelector(s), sel=el('#dataset'),input=el('#query'),size=30;
let page=0,rows=[];
const norm=s=>s.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').replaceAll('’',"'");
data.forEach((s,i)=>sel.add(new Option(s.title+' ('+s.rows.length+')',i)));
function row(items,tag){
 const tr=document.createElement('tr');
 for(const item of items){const cell=document.createElement(tag);cell.textContent=item;if(tag==='th')cell.scope='col';tr.append(cell)}
 return tr
}
function draw(){
 const i=page*size;
 el('tbody').replaceChildren(...rows.slice(i,i+size).map(r=>row(r,'td')));
 el('.scroll').scrollTop=0;el('#status').textContent=rows.length+' righe';
 el('#back').disabled=page===0;el('#next').disabled=i+size>=rows.length;
 el('#position').textContent=rows.length?(i+1)+'–'+Math.min(i+size,rows.length):'Nessun risultato'
}
function filter(){
 page=0;
 const q=norm(input.value.trim()),a=data[sel.selectedIndex];
 rows=q?a.rows.filter(r=>r.some(v=>norm(v).includes(q))):a.rows;
 el('thead').replaceChildren(row(a.header.map(h=>h.replaceAll('_',' ')),'th'));
 el('#desc').textContent=a.description;el('#download').href=a.name+'.csv';el('.scroll').scrollLeft=0;draw()
}
sel.onchange=()=>{input.value='';filter()};input.oninput=filter;
el('#back').onclick=()=>{page--;draw()};el('#next').onclick=()=>{page++;draw()};filter();
</script></html>"""
(root/'Revisione.html').write_text(page.replace('DATASET',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')),encoding='utf-8')

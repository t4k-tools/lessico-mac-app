// Uso: node strumenti/estrai-passi.cjs FILE_XML fonti/collatinus/lemmes.la > fonti/perseus/candidati.tsv
// Gli abbinamenti qui sono solo candidati. Il generatore Python verifica l'intera forma.
function mine(lines,la) {
const norm=s=>s.normalize("NFD").toLowerCase().replace(/[\p{M}\d-]/gu,"").replace(/j/g,"i").replace(/v/g,"u").replaceAll("æ","ae").replaceAll("œ","oe");
const bucket=new Map(), terms=new Set();
for(const l of la.split("\n")){
 if(!l.includes("|") || l.startsWith("!"))continue;
 const [word,m,stem,sup]=l.split("|"), head=word.split("=")[0];
 if(head.toLowerCase()!==head)continue;
 const key=norm(head);
 terms.add(key);
 for(const root of [key,...stem.split(","),...sup.split(","),key.replace(/(?:ius|ium|io|us|um|is|es|or|a|o|e)$/,"")]){
  const r=norm(root);
  if(r.length<3 && r!==key)continue;
  if(!bucket.has(r))bucket.set(r,new Set());
  bucket.get(r).add(key);
 }
}
const all=new Map();
const clean=s=>s.replace(/<[^>]*>/g,"").replace(/\s+/g," ").trim();
for(let line of lines){
 let match=line.match(/<entryFree [^>]*key="([^"]+)"[^>]*id="([^"]+)"[^>]*>/);if(!match)continue;
 let [,k,id]=match, base=norm(k), orth=clean(line.match(/<orth\b[^>]*>(.*?)<\/orth>/)?.[1]||"");
 if(!orth || /[&\t]/.test(orth+k))continue;
 let direct=terms.has(base)&&norm(orth)===base&&/^\p{Ll}/u.test(orth);
 for(let m of line.matchAll(/<cit(?: [^>]*)?>\s*<quote lang="la">((?:(?!<\/quote>).){1,450})<\/quote>((?:(?!<\/cit>|<quote).){0,400}?)<bibl(?: [^>]*)?>(.*?)<\/bibl>/g)){
    let quote=clean(m[1]).replace(/[,;:]$/,"").trim(), ref=clean(m[3]);
    if(!/^[\p{L} ,;:?!.\-]+$/u.test(quote)||/[.]{2}|[.][ ]|[a-z]-|^[^a-zA-Zāēīūōăĕĭŭŏ]|(?:^| )(?:the|which|and|etc|with|for|or|from|than|his|her|that|to|of|this) /i.test(quote)||quote.length>120||ref.length>70||!/^[A-Z]/.test(ref)||!/\d/.test(ref)||/^(Id\.|Ib\.|Ibid|Inscr|Dig\.|Cod\.)|&/.test(ref))continue;
    let tokens=quote.match(/\p{L}+/gu)||[]; if(tokens.length<2||tokens.length>17)continue;
    let score=Math.abs(tokens.length-6)+(/^(Cic\.|Caes\.|Verg\.|Liv\.|Sen\.|Ov\.|Hor\.|Sall\.|Ter\.|Catull\.|Nep\.)/.test(ref)?0:3);
    const add=(name,dir,t)=>{
      if(!all.has(name))all.set(name,[]);
      let records=all.get(name), value=score+(dir?0:11);
      if(records.length>=14&&value>=records[records.length-1][0])return;
      if(!records.some(x=>x[5]===quote)){
        records.push([value,k,id,orth,ref,quote,dir,t]);records.sort((a,b)=>a[0]-b[0]);if(records.length>14)records.pop()
      }
    };
    let directHit=false;
    for(let t of tokens){
      const w=norm(t);
      for(let i=w.length;i>=Math.max(w.length-7,1);i--){
        const list=bucket.get(w.slice(0,i));if(!list)continue;
        for(const candidate of list){
          if(direct&&candidate===base){add(base,1,t);directHit=true;continue}
          if(candidate.length<4||w.length<4||!/^(?:a|e|i|o|um|am|em|ae|us|is|es|os|as|ibus|orum|arum|uum|ium|ia|ui|ues|uium|et|at|it|unt|ant|ent|are|ere|ire|ari|eri|isse|uit|ant|or|itur|atur|tur|ebat|abat|auit|bant|asti|auimus|erunt|unt|erent|erint|issent|as|am|s|t|imus|amus|atis|itis|ur|nt|)$/.test(w.slice(i)))continue;
          if(i>=Math.min(w.length,Math.max(3,candidate.length-3)))add(candidate,0,t);
        }
      }
    }
    if(direct&&!directHit)add(base,1,"");
 }
}
return [...all].flatMap(([base,records])=>records.map(r=>[base,...r].join('\t'))).join('\n')+'\n'
}
const fs=require('node:fs'),crypto=require('node:crypto')
const xml=fs.readFileSync(process.argv[2])
if(crypto.createHash('sha1').update('blob '+xml.length+'\0').update(xml).digest('hex')!=='622431c21e5d4f9296156f644998c21894ea9fc9')throw new Error('Verificare la versione XML del Lewis & Short')
const ids=new Set(fs.readFileSync('dati/lemmi.csv','utf8').trim().split('\n').slice(1).map(l=>l.split(',')[0].replace(/[0-9]/g,'').replaceAll("j","i").replaceAll("v","u")))
const data=mine(xml.toString('utf8').split('\n'),fs.readFileSync(process.argv[3],'utf8'))
process.stdout.write(data.split('\n').filter(l=>ids.has(l.split('\t')[0])).join('\n')+'\n')

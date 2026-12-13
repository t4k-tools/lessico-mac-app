// node strumenti/estrai-temi.cjs DICTLINE.GEN > /private/tmp/temi.tsv
const fs=require('node:fs'), crypto=require('node:crypto');
const file=fs.readFileSync(process.argv[2]);
const sha=crypto.createHash('sha1').update('blob '+file.length+'\0').update(file).digest('hex');
if(sha!=='2f56cb9363d1439693dc925676c28fc4265b8783')throw new Error('Verificare la versione di DICTLINE.GEN');
const lines=file.toString('utf8').trimEnd().split('\n');
const rows=lines.map((s,i)=>[i+1,...[0,19,38,57].map(z=>s.slice(z,z+19).trim()),s.slice(76,100).trim().replace(/\s+/g,' ')]);
process.stdout.write(rows.filter(x=>x[1]&&x[5]).map(x=>x.join('\t')).join('\n')+'\n');

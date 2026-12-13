// Prova ripetibile del pacchetto e del service worker, senza richieste di rete.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const assert=require('node:assert/strict'),crypto=require('node:crypto'),zlib=require('node:zlib');
const root=process.argv[2]||path.join(__dirname,'dist');
const read=file=>fs.readFileSync(path.join(root,file));
const html=read('index.html').toString(),manifest=JSON.parse(read('manifest.webmanifest'));
const origin='https://sl.t4k.it';
const source=read('sw.js').toString();
const sha=data=>'sha256-'+crypto.createHash('sha256').update(data).digest('base64');
const workers=new Map(),storage=new Map();
let activated=false,claimed=false,fail='';
const caches={
 async open(name){
  if(!storage.has(name)) storage.set(name,new Map());
  const files=storage.get(name);
  return {
   async addAll(requests){
    const pending=new Map();
    for(const req of requests){
     if(req.url===fail) throw Error('download interrotto');
     const data=read(req.url==='/'?'index.html':req.url);
     if(req.integrity)assert.equal(sha(data),req.integrity);
     pending.set(req.url,data)
    }
    for(const [key,data] of pending)files.set(key,data)
   },
   async match(url){return files.get(url)},
   async keys(){return Array.from(files.keys(),u=>({url:origin+u}))}
  }
 },
 async keys(){return [...storage.keys()]},
 async delete(k){return storage.delete(k)}
};
const api={location:{origin},addEventListener:(name,fn)=>workers.set(name,fn),
 async skipWaiting(){activated=true},clients:{async claim(){claimed=true}}};
const context={self:api,caches,URL,Request:class {constructor(url,opts){Object.assign(this,opts,{url})}},
 fetch(){throw Error('Richiesta di rete inattesa')}};
vm.runInNewContext(source+'\nself.settings={VERSION,BUNDLE,FILES}',context);
const {VERSION,BUNDLE,FILES}=api.settings;
function dispatch(type,extra={}){
 let result;
 const handle=p=>{result=p};
 workers.get(type)({waitUntil:handle,respondWith:handle,...extra});
 return result
}
function get(url,method='GET'){return dispatch('fetch',{request:{url:new URL(url,origin).href,method,headers:new Map()}})}
(async()=>{
 assert(html.includes('name="lessico-version" content="'+VERSION+'"'));
 assert.equal(manifest.start_url,'/');
 assert.equal(manifest.display,'standalone');
 assert(html.includes('src="'+BUNDLE+'" integrity="'+sha(read(BUNDLE))+'"'));
 for(const match of html.matchAll(/(?:src|href)="([^"]+)"/g)){
  if(!/^https?:/.test(match[1]))assert(fs.existsSync(path.join(root,match[1])),match[1])
 }
 for(const icon of manifest.icons){
  const png=read(icon.src);
  assert.equal(png.readUInt32BE(16)+'x'+png.readUInt32BE(20),icon.sizes)
 }
 for(const asset of ['index.html',BUNDLE])assert(zlib.gunzipSync(read(asset+'.gz')).equals(read(asset)));
 for(const asset of ['tema.js',BUNDLE,'offline.js'])new vm.Script(read(asset).toString());
 await caches.open('lessico-offline-vecchia');
 await caches.open('altra-app');
 fail=BUNDLE;
 await assert.rejects(dispatch('install'),/interrotto/);
 assert(!activated&&storage.has('lessico-offline-vecchia'));
 fail='';
 await dispatch('install');await dispatch('activate');
 assert(activated&&claimed&&!storage.has('lessico-offline-vecchia')&&storage.has('altra-app'));
 for(const file of FILES)assert((await get(file)).equals(read(file==='/'?'index.html':file)));
 assert((await get('/index.html?from=home')).equals(read('index.html')));
 for(const url of ['https://example.com/','/sorgenti.zip','/inesistente'])assert.equal(get(url),undefined);
 assert.equal(get('/','POST'),undefined);
 const status=async expected=>dispatch('message',{data:'lessico-status',ports:[{postMessage:o=>{
  assert.equal(o.version,VERSION);assert.equal(o.ready,expected)
 }}]});
 await status(true);
 storage.get('lessico-offline-'+VERSION).delete(BUNDLE);
 await status(false);
 console.log('OK',VERSION,FILES.length,'risorse offline, integrità, aggiornamento interrotto, attivazione, cache incompleta.');
})().catch(err=>{console.error(err);process.exitCode=1});

'use strict';
// Isolated DOM/storage doubles. This does not execute product code or open a DB.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const html=fs.readFileSync(path.join(__dirname,'index.html'),'utf8');
const scripts=[...html.matchAll(/<script>([\s\S]*?)<\/script>/g)];
assert.equal(scripts.length,1);
const code=scripts[0][1],checks=[];
class Element{
 constructor(tag='div'){this.tagName=tag;this.children=[];this.attrs={};this.value='';this.hidden=false;this.open=false;this.events={};this.ownText='';this.files=[];this.classList={toggle(){}};}
 set textContent(x){this.ownText=String(x);this.children=[];}
 get textContent(){return this.ownText+this.children.map(c=>c.textContent).join('');}
 append(...nodes){this.children.push(...nodes.map(n=>typeof n==='string'?{textContent:n}:n));}
 replaceChildren(...nodes){this.ownText='';this.children=[];this.append(...nodes);}
 setAttribute(k,v){this.attrs[k]=v;}
 addEventListener(k,v){this.events[k]=v;}
 showModal(){this.open=true;}
 close(){this.open=false;}
 reset(){} focus(){} select(){} scrollIntoView(){} remove(){}
 click(){this.onClick?.();}
}
function boot(options={}){
 const elements=new Map(),storage=options.storage||new Map(),events={},downloads=[],blobs=new Map();
 for(const match of html.matchAll(/\bid="([^"]+)"/g))elements.set(match[1],new Element());
 elements.get('sortOrder').value='desc';
 const document={getElementById:id=>{assert.ok(elements.has(id),'Known HTML element '+id);return elements.get(id);},createTextNode:text=>({textContent:text}),createElement:tag=>{const e=new Element(tag);if(tag==='a')e.onClick=()=>downloads.push({name:e.download,blob:blobs.get(e.href)});return e;},body:new Element('body')};
 const localStorage={getItem(k){if(options.readFail)throw Error('read denied');options.onRead?.(k);return storage.get(k)??null;},setItem(k,v){if(options.writeFail)throw Error('quota exceeded');options.onWrite?.(k,v);storage.set(k,v);}};
 const context=vm.createContext({document,localStorage,Blob,Intl,Date,URL:{createObjectURL:b=>{const u='blob:'+blobs.size;blobs.set(u,b);return u;},revokeObjectURL(){}},setTimeout:fn=>{fn();},crypto,navigator:{...(options.clipboard?{clipboard:options.clipboard}:{}),...(options.locks?{locks:options.locks}:{})},window:{addEventListener:(k,v)=>{events[k]=v;}},console});
 vm.runInContext(code,context,{timeout:1500});
 const run=source=>vm.runInContext(source,context,{timeout:1500});
 const input=(id,value)=>{elements.get(id).value=value;};
 const sample=(id='note-test')=>({id,date:'2026-10-30T08:30',role:'11',status:'progress',title:'페이지 검증 기록',body:'저장·불러오기 검증',evidence:'로컬 HTML 시험만',updatedAt:'2026-10-29T23:30:00.000Z'});
 return {context,elements,storage,events,downloads,run,input,sample,options};
}
async function check(name,fn){try{await fn();checks.push({name,result:'PASS'});}catch(e){checks.push({name,result:'FAIL',error:e.stack});}}
function autoLocks(){let tail=Promise.resolve();return {request(name,options,callback){assert.equal(options.mode,'exclusive');const result=tail.then(()=>callback({name,mode:'exclusive'}));tail=result.catch(()=>{});return result;}};}
function controlledLocks(){return {pending:[],active:0,maxActive:0,grants:[],request(name,options,callback){assert.equal(options.mode,'exclusive');return new Promise((resolve,reject)=>this.pending.push({name,callback,resolve,reject}));},async grant(){assert.equal(this.active,0);const work=this.pending.shift();assert.ok(work);this.active++;this.maxActive=Math.max(this.maxActive,this.active);this.grants.push(work.name);try{work.resolve(await work.callback({name:work.name,mode:'exclusive'}));}catch(e){work.reject(e);}finally{this.active--;}}};}
const payload=records=>JSON.stringify({version:1,records});
const file=records=>{const text=payload(records);return {size:Buffer.byteLength(text),text:async()=>text};};
const flush=async()=>{for(let i=0;i<8;i++)await Promise.resolve();};
const prior={id:'note-prior',date:'2026-10-30T08:30',role:'11',status:'progress',title:'Preserved prior',body:'original',evidence:'r1 fixture',updatedAt:'2026-10-29T23:30:00.000Z'};
const key='qa-visual-progress-11:v1';
const seedStorage=()=>new Map([[key,payload([prior])]]);
(async()=>{
 await check('PROGRESS-JSON-01: reject non-string statuses atomically; valid string survives filter and MD',async()=>{
  const b=boot({storage:seedStorage(),locks:autoLocks()});
  for(const status of [['done'],['progress'],[],{}, {'0':'done'},null,0,true]){
   const originalMemory=b.run('JSON.stringify(notes)'),originalStored=b.storage.get(key);
   await b.context.importFile(file([{...b.sample('note-invalid'),status}]));
   assert.equal(b.run('JSON.stringify(notes)'),originalMemory);assert.equal(b.storage.get(key),originalStored);
   assert.ok(b.elements.get('message').textContent.startsWith('가져오기 실패'));
  }
  const valid={...b.sample('note-valid'),status:'done',title:'Valid string control'};
  await b.context.importFile(file([valid]));b.input('statusFilter','done');b.input('roleFilter','11');b.input('query','Valid string control');b.run('render()');
  assert.equal(b.elements.get('logList').children.length,1);assert.ok(b.elements.get('logList').textContent.includes(valid.title));
  assert.ok(b.run('mdText()').split('### 완료')[1].split('### 진행')[0].includes(valid.title));assert.equal(b.run('dirty'),false);
 });
 await check('PROGRESS-STORAGE-01: two prior readers serialize full current-read/write; stale second candidate retains memory',async()=>{
  const storage=seedStorage(),locks=controlledLocks(),ops=[];
  const options=who=>({storage,locks,onRead:k=>ops.push({who,op:'read',active:locks.active}),onWrite:(k,v)=>{assert.equal(locks.active,1);ops.push({who,op:'write',active:locks.active,bytes:v});}});
  const a=boot(options('A')),b=boot(options('B'));assert.equal(a.run('lastStored'),b.run('lastStored'));ops.length=0;
  const saveA=a.context.importFile(file([{...a.sample('note-A'),title:'Writer A'}]));
  const saveB=b.context.importFile(file([{...b.sample('note-B'),title:'Writer B'}]));
  await flush();assert.equal(locks.pending.length,2);assert.equal(ops.length,0);assert.equal(a.run('dirty'),true);assert.equal(b.run('dirty'),true);
  await locks.grant();await flush();await saveA;const savedA=storage.get(key);assert.ok(savedA.includes('Writer A'));assert.equal(a.run('dirty'),false);
  await locks.grant();await saveB;
  assert.equal(storage.get(key),savedA);assert.equal(locks.maxActive,1);assert.equal(locks.grants[0],locks.grants[1]);
  assert.deepEqual(ops.map(o=>o.who+':'+o.op),['A:read','A:write','B:read']);assert.ok(ops.every(o=>o.active===1));
  assert.equal(b.run('storageWritable'),false);assert.equal(b.run('dirty'),true);assert.ok(b.run('JSON.stringify(notes)').includes('Writer B'));
  assert.ok(b.elements.get('message').textContent.includes('메모리에만'));assert.ok(b.elements.get('storageWarning').textContent.includes('JSON 백업'));
  let warned=false;b.events.beforeunload({preventDefault(){warned=true;}});assert.ok(warned);
  b.run('exportJson()');const backup=JSON.parse(await b.downloads[0].blob.text());assert.ok(backup.records.some(r=>r.title==='Writer B'));assert.ok(backup.records.some(r=>r.id===prior.id));
 });
 await check('PROGRESS-STORAGE-01: external change after success invalidates persistence and enables backup/unload warning',async()=>{
  const b=boot({storage:seedStorage(),locks:autoLocks()});await b.context.importFile(file([b.sample('note-current')]));assert.equal(b.run('dirty'),false);
  const memory=b.run('JSON.stringify(notes)'),foreign=payload([{...prior,title:'External writer'}]);b.storage.set(key,foreign);
  b.events.storage({key,newValue:foreign});assert.equal(b.run('dirty'),true);assert.equal(b.run('storageWritable'),false);assert.equal(b.run('JSON.stringify(notes)'),memory);assert.equal(b.storage.get(key),foreign);
  assert.ok(b.elements.get('storageState').textContent.includes('미저장'));assert.ok(b.elements.get('storageWarning').textContent.includes('무효화'));
  let warned=false;b.events.beforeunload({preventDefault(){warned=true;}});assert.ok(warned);
  await b.context.importFile(file([b.sample('note-after-external')]));assert.equal(b.storage.get(key),foreign);assert.equal(b.run('dirty'),true);
  const c=boot({locks:autoLocks()});c.events.storage({key:null});assert.equal(c.run('dirty'),true);assert.equal(c.run('storageWritable'),false);
 });
 await check('PROGRESS-STORAGE-01: unavailable or denied native locks use explicit memory-only fallback without touching stored bytes',async()=>{
  for(const locks of [undefined,{request:async()=>{throw Error('Lock permission denied');}}]){
   const storage=seedStorage(),original=storage.get(key),b=boot({storage,locks});
   if(!locks){assert.equal(b.run('storageWritable'),false);assert.ok(b.elements.get('storageWarning').textContent.includes('Web Locks'));}
   await b.context.importFile(file([b.sample('note-fallback')]));assert.equal(storage.get(key),original);assert.equal(b.run('notes.length'),2);assert.equal(b.run('dirty'),true);assert.equal(b.run('storageWritable'),false);
   assert.ok(b.elements.get('message').textContent.includes('메모리에만'));assert.equal(b.run('writePending'),false);
  }
 });
 await check('Changed save path: lock-protected form save/edit works; quota and corrupt storage preserve original data',async()=>{
  const b=boot({locks:autoLocks()});b.run('openNote()');for(const [id,v]of Object.entries({noteDate:'2026-10-30T08:30',noteRole:'11',noteStatus:'done',noteTitle:'Lock saved form',noteBody:'test',noteEvidence:'r1'}))b.input(id,v);
  await b.context.saveNote({preventDefault(){}});assert.equal(b.run('dirty'),false);assert.equal(b.elements.get('noteDialog').open,false);
  b.run('openNote(notes[0].id)');b.input('noteTitle','Lock edited form');await b.context.saveNote({preventDefault(){}});assert.equal(b.run('notes.length'),1);assert.equal(JSON.parse(b.storage.get(key)).records[0].title,'Lock edited form');
  const storage=seedStorage(),original=storage.get(key),q=boot({storage,locks:autoLocks(),writeFail:true});await q.context.importFile(file([q.sample('note-quota')]));assert.equal(storage.get(key),original);assert.equal(q.run('dirty'),true);assert.equal(q.run('storageWritable'),false);
  const damaged=new Map([[key,'{damaged']]),d=boot({storage:damaged,locks:autoLocks()});await d.context.importFile(file([d.sample('note-damaged')]));assert.equal(damaged.get(key),'{damaged');assert.equal(d.run('dirty'),true);
 });
 await check('R1 UI/MD scope text and only one lock-protected persistent write site',()=>{
  assert.ok(html.includes('Web Locks 배타적 잠금'));assert.ok(html.includes('다른 버전·외부 도구'));assert.ok(html.includes('메모리에서만 사용'));
  assert.equal((code.match(/localStorage\.setItem\(/g)||[]).length,1);assert.ok(code.includes("navigator.locks.request(KEY+'-writer',{mode:'exclusive'}"));
  assert.ok(!/localStorage\.removeItem|localStorage\.clear|innerHTML|insertAdjacentHTML/.test(code));
  const b=boot({locks:autoLocks()});assert.ok(b.run('mdText()').includes('외부·구버전 쓰기는 보장 범위 밖'));
 });
 const result={scope:'R1 focused isolated DOM/storage/native-lock-contract doubles only; no browser/native-Web-Locks execution, HTTP, product runtime or DB',purpose:'PROGRESS-JSON-01 + PROGRESS-STORAGE-01 correction',attempt:1,maximum:2,sourceSha256:crypto.createHash('sha256').update(html).digest('hex'),node:process.version,time:new Date().toISOString(),checks,passed:checks.filter(x=>x.result==='PASS').length,failed:checks.filter(x=>x.result==='FAIL').length};
 fs.writeFileSync(path.join(__dirname,'verification-r1-results.json'),JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result,null,2));process.exitCode=result.failed?1:0;
})();

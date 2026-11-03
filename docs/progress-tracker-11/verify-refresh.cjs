'use strict';
// Isolated DOM/storage doubles. This does not execute product code or open a DB.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict'),crypto=require('node:crypto');
if(process.argv.includes('--interval-policy-only')){
 const model=require('./tracker-model.cjs'),read=n=>fs.readFileSync(path.join(__dirname,n),'utf8'),copy=x=>JSON.parse(JSON.stringify(x));
 const current=JSON.parse(read('tracker-state.json')),draft=JSON.parse(read('tracker-input.json')),checks=[];
 const run=(name,fn)=>{try{fn();checks.push({name,result:'PASS'});}catch(e){checks.push({name,result:'FAIL',error:e.stack});}};
 const state=minutes=>{const s=copy(current);s.policy.dueAfterMinutes=minutes;s.refresh.pending=null;return s;};
 const request=(id,minutes,extra={})=>({id,observedAt:new Date(Date.parse(current.publication.lastSuccessfulContentUpdateAt)+minutes*60000).toISOString(),reason:'interval_observation',appRunningObserved:true,approvalKey:null,...extra});
 run('60-minute boundary:59 not due, exact60 queues',()=>{const s=state(60);assert.equal(model.enqueueRefresh(s,request('hourly-early',59)).reason,'NOT_DUE');assert.equal(model.enqueueRefresh(s,request('hourly-exact',60)).queued,true);assert.equal(s.refresh.pending,null);});
 run('Legacy120-minute boundary remains119/120',()=>{const s=state(120);assert.equal(model.enqueueRefresh(s,request('legacy-early',119)).reason,'NOT_DUE');assert.equal(model.enqueueRefresh(s,request('legacy-exact',120)).queued,true);});
 run('Both policies preserve UNKNOWN/stopped app and unknown baseline gate',()=>{for(const minutes of [60,120]){const s=state(minutes);for(const app of [null,false])assert.equal(model.enqueueRefresh(s,request('app-gate',minutes,{appRunningObserved:app})).reason,'APP_RUNNING_NOT_VERIFIED');s.publication.lastSuccessfulContentUpdateAt=null;assert.equal(model.enqueueRefresh(s,request('baseline-gate',minutes)).reason,'LAST_SUCCESS_UNKNOWN');}});
 run('Observed approval before due and coalesced dedup remain valid',()=>{const s=state(60);s.events.push({id:'interval-approval-fixture',revision:1,kind:'user_approval',status:'awaiting',observedAt:current.projectSnapshotAt,action:'fixture action',target:'fixture target',command:'UNKNOWN',reason:'pure fixture',risk:'fixture risk',sourceThread:'fixture',responsePath:'fixture response',sourceVerified:true,evidence:'fixture only'});const r=request('approval-refresh',1,{reason:'approval_event',approvalKey:'interval-approval-fixture:1'});const a=model.enqueueRefresh(s,r);assert.equal(a.queued,true);assert.equal(model.enqueueRefresh(a.state,r).reason,'DUPLICATE_REQUEST');const b=model.enqueueRefresh(a.state,{...r,id:'approval-coalesced'});assert.equal(b.state.refresh.pending.coalescedIds.length,2);assert.equal(b.state.refresh.completed.length,s.refresh.completed.length);assert.throws(()=>model.enqueueRefresh(state(60),r),/NOT_VERIFIED/);});
 run('Published legacy binding valid; draft60 and both schemas agree; invalid policy rejects',()=>{assert.equal(current.policy.dueAfterMinutes,120);model.publicationBinding(current,read('index.html'));assert.equal(draft.policy.dueAfterMinutes,60);model.validateInput(draft,current.publication);for(const n of ['tracker-input.schema.json','tracker-state.schema.json'])assert.deepEqual(JSON.parse(read(n)).properties.policy.properties.dueAfterMinutes,{enum:[60,120]});for(const v of [0,59,61,'60',null]){const s=state(v);assert.throws(()=>model.validateState(s),/POLICY_INTERVAL/);}for(const v of [60,120])model.validateState(state(v));});
 run('Events, sessions06/10, published files unchanged from fixed before',()=>{const before=JSON.parse(read('history/interval-policy-20261031-01/tracker-input.json'));assert.deepEqual(draft.events,before.events);assert.deepEqual(draft.refresh,before.refresh);assert.deepEqual(draft.sessions,before.sessions);for(const n of ['index.html','tracker-state.json'])assert.equal(read(n),read('history/interval-policy-20261031-01/'+n));for(const k of ['appRunningDetection','instantApprovalSubscription','noCatchupSupport'])assert.equal(draft.policy[k],'UNVERIFIED');});
 const result={scope:'60/120 interval policy delta only; pure fixtures and read-only existing publication binding',attempt:1,maximum:2,time:new Date().toISOString(),node:process.version,checks,passed:checks.filter(x=>x.result==='PASS').length,failed:checks.filter(x=>x.result==='FAIL').length,legacySuiteRerun:false,browserSchedulerAppDetectorPublication:'NOT_RUN'};
 fs.writeFileSync(path.join(__dirname,'interval-policy-test-result-20261031-01.json'),JSON.stringify(result,null,2)+'\n',{flag:'wx'});console.log(JSON.stringify(result,null,2));process.exit(result.failed?1:0);
}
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
const model=require('./tracker-model.cjs');
const current=JSON.parse(fs.readFileSync(path.join(__dirname,'tracker-state.json'),'utf8'));
const copy=x=>JSON.parse(JSON.stringify(x));
const user=(patch={})=>({id:'approval-test-001',revision:1,kind:'user_approval',status:'awaiting',observedAt:'2026-10-30T00:10:00.000Z',action:'정확한 승인 동작',target:'정확 대상',command:'UNKNOWN',reason:'fixture only',risk:'검증용 위험 설명',sourceThread:'01a06f36-8c18-7e01-8783-34f726415b9b',responsePath:'원 요청 채팅의 제품 승인 UI',sourceVerified:true,evidence:'Test fixture, not a real pending request',...patch});
const future=minutes=>new Date(Date.parse(current.publication.lastSuccessfulContentUpdateAt)+minutes*60000).toISOString();
const request=(id,minutes=121,patch={})=>({id,observedAt:future(minutes),reason:'interval_observation',appRunningObserved:true,approvalKey:null,...patch});
(async()=>{
 await check('Actual state and top UI: no verified user approvals; internal reviews separate; cutoff and successful file update visible',()=>{
  model.validateState(current);const view=model.approvalViews(current.events);assert.equal(view.pending.length,0);assert.equal(view.internal.length,2);
  const b=boot();assert.ok(b.elements.get('approvalList').textContent.includes('확인된 대기 승인 없음'));assert.ok(b.elements.get('internalReviewLabel').textContent.includes('2건'));assert.ok(b.elements.get('lastSuccessfulUpdate').textContent.includes('KST'));assert.ok(b.elements.get('approvalBasis').textContent.includes('관측된 요청'));assert.ok(b.elements.get('refreshPolicyNote').textContent.includes('UNVERIFIED'));
 });
 await check('Stable ID/revision dedup, conflict rejection, resolution/supersession history and notification keys',()=>{
  const first=model.mergeEvent([],user());assert.equal(first.notificationKey,'approval-test-001:1');const duplicate=model.mergeEvent(first.events,user());assert.equal(duplicate.events.length,1);assert.equal(duplicate.duplicate,true);assert.equal(duplicate.notificationKey,null);
  assert.throws(()=>model.mergeEvent(first.events,user({target:'different'})),/CONFLICT/);assert.equal(first.events[0].target,'정확 대상');
  const resolved=model.mergeEvent(first.events,user({revision:2,status:'resolved',observedAt:'2026-10-30T00:11:00.000Z'}));assert.equal(model.approvalViews(resolved.events).pending.length,0);assert.equal(resolved.events.length,2);assert.equal(resolved.events[0].status,'awaiting');
  const superseded=model.mergeEvent(resolved.events,user({revision:3,status:'superseded',observedAt:'2026-10-30T00:12:00.000Z'}));assert.equal(superseded.events.length,3);assert.equal(model.approvalViews(superseded.events).pending.length,0);assert.throws(()=>model.mergeEvent(superseded.events,user({revision:4,kind:'internal_review'})),/ORDER/);
 });
 await check('Unknown/unverified approval details are not actionable pending; status arrays and invalid observations reject',()=>{
  for(const e of [user({sourceVerified:false}),user({action:'UNKNOWN'}),user({risk:'UNKNOWN'}),user({responsePath:'UNKNOWN'}),user({status:'unknown'})]){assert.equal(model.approvalViews([e]).pending.length,0);assert.equal(model.approvalViews([e]).unknown.length,1);}
  for(const patch of [{status:['awaiting']},{revision:true},{kind:['user_approval']},{sourceVerified:'true'},{observedAt:'2026-02-31T00:00:00.000Z'}])assert.throws(()=>model.validateEvent(user(patch)));
 });
 await check('Actual UI state transitions keep history and render untrusted action/target/response as text',()=>{
  const b=boot(),malicious=user({action:'<img src=x onerror=alert(1)>',target:'</script><script>alert(1)</script>'});b.context.testEvents=[...copy(current.events),malicious];b.run('TRACKER_STATE.events=testEvents;renderApprovals()');assert.ok(b.elements.get('approvalList').textContent.includes(malicious.action));assert.ok(b.elements.get('approvalList').textContent.includes(malicious.target));assert.ok(b.elements.get('approvalList').textContent.includes('응답 경로'));assert.ok(b.elements.get('approvalCount').textContent.includes('1건'));
  b.context.testEvents.push(user({revision:2,status:'resolved',observedAt:'2026-10-30T00:11:00.000Z'}));b.run('renderApprovals()');assert.ok(b.elements.get('approvalList').textContent.includes('대기 승인 없음'));b.input('approvalFilter','history');b.run('renderApprovals()');assert.equal(b.elements.get('approvalList').children.length,2);
  const tags=e=>[e.tagName,...(e.children||[]).flatMap(tags)];assert.ok(!tags(b.elements.get('approvalList')).includes('img'));assert.ok(!tags(b.elements.get('approvalList')).includes('script'));
 });
 await check('120-minute observed refresh only: unknown/stopped app does not queue, one pending request coalesces without backlog',()=>{
  assert.equal(model.enqueueRefresh(current,request('req-early',119)).queued,false);assert.equal(model.enqueueRefresh(current,request('req-stopped',130,{appRunningObserved:false})).queued,false);assert.equal(model.enqueueRefresh(current,request('req-unknown',130,{appRunningObserved:null})).queued,false);
  const a=model.enqueueRefresh(current,request('req-first'));const b=model.enqueueRefresh(a.state,request('req-second',130));assert.equal(b.state.refresh.pending.coalescedIds.length,2);assert.equal(b.state.refresh.pending.request.id,'req-second');assert.equal(b.state.refresh.completed.length,0);assert.equal(model.enqueueRefresh(b.state,request('req-second',130)).queued,false);assert.equal(current.refresh.pending,null);
  const noBaseline=copy(current);noBaseline.publication.lastSuccessfulContentUpdateAt=null;assert.equal(model.enqueueRefresh(noBaseline,request('req-nobasis')).reason,'LAST_SUCCESS_UNKNOWN');
 });
 await check('Observed approval event can request immediate update; internal review cannot masquerade as approval',()=>{
  const state=copy(current);state.events=model.mergeEvent(state.events,user()).events;const r=request('req-approval',1,{reason:'approval_event',approvalKey:'approval-test-001:1'});assert.equal(model.enqueueRefresh(state,r).queued,true);assert.throws(()=>model.enqueueRefresh(current,{...r,approvalKey:'review-progress11-r1:1'}),/NOT_VERIFIED/);
 });
 await check('Publication completes one coalesced request, preserves events and old input, and escapes embedded JSON',()=>{
  const malicious=user({action:'</script><script>evil()</script>\u2028&<'}),state=copy(current);state.events=model.mergeEvent(state.events,malicious).events;let queued=model.enqueueRefresh(state,request('req-one')).state;queued=model.enqueueRefresh(queued,request('req-two',130)).state;const before=JSON.stringify(queued),prepared=model.preparePublication(queued,html,future(131));assert.equal(JSON.stringify(queued),before);assert.equal(prepared.state.refresh.pending,null);assert.equal(prepared.state.refresh.completed.length,current.refresh.completed.length+1);assert.equal(prepared.state.refresh.completed.at(-1).requestIds.length,2);assert.equal(prepared.state.events.length,state.events.length);assert.equal(prepared.state.publication.artifactSha256,crypto.createHash('sha256').update(prepared.html).digest('hex'));assert.ok(!prepared.html.includes('</script><script>evil()'));assert.equal([...prepared.html.matchAll(/<script>/g)].length,1);assert.equal(model.enqueueRefresh(prepared.state,request('req-one',250)).reason,'NOT_DUE');assert.equal(model.enqueueRefresh(prepared.state,request('req-one',252)).reason,'ALREADY_COMPLETED');
 });
 await check('Machine state schema/published artifact bindings and malformed success marker handling',()=>{
  const schema=JSON.parse(fs.readFileSync(path.join(__dirname,'tracker-state.schema.json'),'utf8'));assert.equal(schema.additionalProperties,false);assert.deepEqual([...schema.required].sort(),Object.keys(current).sort());assert.equal(schema.properties.policy.properties.appRunningDetection.const,'UNVERIFIED');assert.ok(schema.properties.events.items.properties.status.enum.includes('superseded'));
  assert.equal(current.publication.artifactSha256,crypto.createHash('sha256').update(html).digest('hex'));assert.equal(model.semanticDigest(current),current.publication.sourceDigest);
  const bad=copy(current);bad.publication.lastSuccessfulContentUpdateAt='bad';assert.throws(()=>model.validateState(bad));const fabricated=copy(current);fabricated.policy.appRunningDetection='VERIFIED';assert.throws(()=>model.validateState(fabricated));assert.throws(()=>model.preparePublication(current,html.replace('TRACKER_STATE_START','REMOVED'),future(1)),/MARKER/);
 });
 await check('User notes and previously accepted lock/save implementation are preserved; no scheduler or permission execution API added',()=>{
  const original=fs.readFileSync(path.join(__dirname,'history/submission-r1/index.html'),'utf8');const segment=(s,a,z)=>s.slice(s.indexOf(a),s.indexOf(z));assert.equal(segment(html,'function writerLockAvailable','function renderRoles'),segment(original,'function writerLockAvailable','function renderRoles'));assert.equal(segment(html,'async function saveNote','function backup'),segment(original,'async function saveNote','function backup'));
  const fixture=JSON.parse(fs.readFileSync(path.join(__dirname,'browser-backup-fixture.json'),'utf8')),value=JSON.stringify({version:1,records:fixture.records}),storage=new Map([['qa-visual-progress-11:v1',value]]),b=boot({storage});assert.equal(storage.get('qa-visual-progress-11:v1'),value);assert.equal(b.run('notes.length'),1);assert.equal(b.run('SEEDS.length'),14);
  assert.ok(!/setInterval\(|fetch\(|new WebSocket|Notification\.|serviceWorker/.test(code));assert.ok(!/innerHTML|insertAdjacentHTML|localStorage\.clear|localStorage\.removeItem/.test(code));
 });
 const result={scope:'New approval/freshness UI and machine-readable state only; pure model and actual HTML script with isolated DOM/storage doubles',attempt:2,maximum:2,sourceSha256:crypto.createHash('sha256').update(html).digest('hex'),node:process.version,time:new Date().toISOString(),checks,passed:checks.filter(x=>x.result==='PASS').length,failed:checks.filter(x=>x.result==='FAIL').length,nativeBrowser:'NOT_RUN',scheduler:'NOT_CONFIGURED_OR_VERIFIED_BY_ROLE11',oldSuitesRerun:false};fs.writeFileSync(path.join(__dirname,'verification-refresh-results.json'),JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result,null,2));process.exitCode=result.failed?1:0;
})();

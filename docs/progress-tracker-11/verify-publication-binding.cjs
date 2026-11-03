'use strict';
// R08-PROGRESS11-REFRESH-001 only. All publisher writes below use injected memory I/O.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const model=require('./tracker-model.cjs'),publisher=require('./publish-tracker.cjs');
const stateText=fs.readFileSync(publisher.paths.state,'utf8'),html=fs.readFileSync(publisher.paths.html,'utf8'),draftText=fs.readFileSync(publisher.paths.input,'utf8'),template=fs.readFileSync(publisher.paths.template,'utf8'),state=JSON.parse(stateText),checks=[];
const clone=x=>JSON.parse(JSON.stringify(x)),sha=x=>crypto.createHash('sha256').update(x).digest('hex');
const at='2026-10-30T01:00:00.000Z';
function fixture({published=state,artifact=html,draft=JSON.parse(draftText),source=template,fault=null}={}){
 const files=new Map([[publisher.paths.state,JSON.stringify(published,null,2)+'\n'],[publisher.paths.html,artifact],[publisher.paths.input,JSON.stringify(draft,null,2)+'\n'],[publisher.paths.template,source]]),writes=[],reads=[];
 const io={existsSync:p=>files.has(p),readFileSync(p,encoding){reads.push(p);if(!files.has(p))throw Error('MISSING_FIXTURE');let value=files.get(p);if(fault==='html-readback'&&p===publisher.paths.html&&writes.includes(p))value='corrupt readback';if(fault==='input-readback'&&p===publisher.paths.input&&writes.includes(p))value='{}';if(fault==='state-readback'&&p===publisher.paths.state&&writes.includes(p)){const x=JSON.parse(value);x.publication.revision++;value=JSON.stringify(x);}return encoding?value:Buffer.from(value);},writeFileSync(p,value,options){writes.push(p);if(fault==='html-write'&&p===publisher.paths.html||fault==='input-write'&&p===publisher.paths.input||fault==='state-write'&&p===publisher.paths.state||fault==='result-write'&&/tracker-publication-/.test(p))throw Error('INJECTED_WRITE_FAILURE');if(options?.flag==='wx'&&files.has(p))throw Error('FIXTURE_EXISTS');files.set(p,Buffer.isBuffer(value)?value.toString('utf8'):String(value));}};
 return {files,writes,reads,io};
}
function dirtyDraft(){const draft=JSON.parse(draftText);draft.contentRevision++;draft.approvalEvidenceCutoffAt=at;return draft;}
function check(name,fn){try{fn();checks.push({name,result:'PASS'});}catch(e){checks.push({name,result:'FAIL',error:e.stack});}}
check('Matching published binding and unchanged drafts: NO_CHANGE preserves exact time/revision, zero writes and no clock call',()=>{
 const f=fixture();let clockCalls=0;const result=publisher.publish(f.io,()=>{clockCalls++;return at;});assert.equal(result.status,'NO_CHANGE');assert.equal(result.lastSuccessfulContentUpdateAt,state.publication.lastSuccessfulContentUpdateAt);assert.equal(result.publicationRevision,state.publication.revision);assert.equal(f.writes.length,0);assert.equal(clockCalls,0);assert.equal(publisher.inspect(f.io).status,'CURRENT');
});
check('Valid-ISO timestamp-only and revision-only/digest metadata tampering reject before any draft read or write',()=>{
 for(const patch of [{lastSuccessfulContentUpdateAt:'2026-10-30T01:04:19.632Z'},{revision:state.publication.revision+1},{sourceDigest:'0'.repeat(64)}]){
  const bad=clone(state);Object.assign(bad.publication,patch);const f=fixture({published:bad});assert.throws(()=>publisher.publish(f.io,()=>at),/MISMATCH/);assert.throws(()=>publisher.inspect(f.io),/MISMATCH/);assert.equal(f.writes.length,0);assert.ok(!f.reads.includes(publisher.paths.input));assert.equal(JSON.parse(f.files.get(publisher.paths.state)).publication.lastSuccessfulContentUpdateAt,bad.publication.lastSuccessfulContentUpdateAt);
 }
});
check('External content mismatch, artifact hash mismatch and missing/duplicate/invalid JSON markers cannot trigger repair publication',()=>{
 const bad=clone(state);bad.approvalEvidenceCutoffAt=at;const cases=[{published:bad},{artifact:html+'\nchanged'},...['missing','duplicate','invalid-json'].map(kind=>{
  let altered=html;if(kind==='missing')altered=html.replace('TRACKER_STATE_START','REMOVED');if(kind==='duplicate')altered+='\n/* TRACKER_STATE_START */';if(kind==='invalid-json'){const b=model.inlineBounds(html);altered=html.slice(0,b.start)+'/* TRACKER_STATE_START */\nconst TRACKER_STATE={broken};\n/* TRACKER_STATE_END */'+html.slice(b.end);}const s=clone(state);s.publication.artifactSha256=sha(altered);return {published:s,artifact:altered};
 })];for(const input of cases){const f=fixture(input);assert.throws(()=>publisher.publish(f.io,()=>at));assert.equal(f.writes.length,0);assert.throws(()=>publisher.inspect(f.io));}
});
check('Only separate valid content/template drafts can publish from a verified baseline; final marker and input bind to exact HTML',()=>{
 const f=fixture({draft:dirtyDraft()});const oldState=f.files.get(publisher.paths.state),r=publisher.publish(f.io,()=>at);assert.equal(r.status,'SUCCESS');assert.equal(r.operationAt,at);assert.deepEqual(f.writes.slice(0,3),[publisher.paths.html,publisher.paths.input,publisher.paths.state]);assert.ok(f.writes[3].includes('tracker-publication-'));const saved=JSON.parse(f.files.get(publisher.paths.state)),artifact=f.files.get(publisher.paths.html);model.publicationBinding(saved,artifact);assert.equal(saved.publication.revision,state.publication.revision+1);assert.equal(saved.publication.lastSuccessfulContentUpdateAt,at);assert.notEqual(f.files.get(publisher.paths.state),oldState);assert.equal(model.canonical(JSON.parse(f.files.get(publisher.paths.input))),model.canonical(model.contentInput(saved)));assert.equal(publisher.inspect(f.io).status,'CURRENT');
 const changedTemplate=template.replace('<h1>진행상황 기록</h1>','<h1>진행상황 기록 · fixture</h1>'),layout=fixture({source:changedTemplate});assert.equal(publisher.publish(layout.io,()=>at).status,'SUCCESS');
 const invalidDraft=JSON.parse(draftText);invalidDraft.publication=clone(state.publication);const denied=fixture({draft:invalidDraft});assert.throws(()=>publisher.publish(denied.io,()=>at),/INPUT_FIELDS/);assert.equal(denied.writes.length,0);
});
check('HTML/draft/state/result write failures and all changed-file readback failures never return SUCCESS or create success report',()=>{
 for(const fault of ['html-write','html-readback','input-write','input-readback','state-write','state-readback','result-write']){
  const f=fixture({draft:dirtyDraft(),fault}),beforeState=f.files.get(publisher.paths.state);let returned;assert.throws(()=>{returned=publisher.publish(f.io,()=>at);});assert.equal(returned,undefined);assert.ok(![...f.files.keys()].some(p=>/tracker-publication-/.test(p)));
  if(!['state-readback','result-write'].includes(fault))assert.equal(f.files.get(publisher.paths.state),beforeState);
  if(fault==='html-write')assert.equal(f.files.get(publisher.paths.html),html);
  if(['html-readback','input-write','input-readback','state-write'].includes(fault)){const beforeWrites=f.writes.length;assert.throws(()=>publisher.publish(f.io,()=>at));assert.equal(f.writes.length,beforeWrites);assert.throws(()=>publisher.inspect(f.io));}
 }
});
check('Read-only inspector refuses unknown baseline and successful-time trust is bound to content, including self-hash exclusion',()=>{
 const view=model.readEmbeddedState(html);assert.ok(!Object.hasOwn(view.publication,'artifactSha256'));assert.equal(model.publicationBinding(state,html).lastSuccessfulContentUpdateAt,state.publication.lastSuccessfulContentUpdateAt);const bad=clone(state);bad.publication.lastSuccessfulContentUpdateAt=null;assert.throws(()=>publisher.inspect(fixture({published:bad}).io),/UNKNOWN|MISMATCH/);
 const f=fixture({draft:dirtyDraft()});assert.throws(()=>publisher.publish(f.io,()=>'2026-10-29T00:00:00.000Z'),/CLOCK_BEFORE/);assert.equal(f.writes.length,0);
});
check('Escaped delimiter text in a future approved draft cannot create marker ambiguity; published artifact/state in this project remain unchanged',()=>{
 const input=dirtyDraft();input.policy.evidence='/* TRACKER_STATE_START */ ; /* TRACKER_STATE_END */ </script>';const f=fixture({draft:input}),r=publisher.publish(f.io,()=>at);assert.equal(r.status,'SUCCESS');const output=f.files.get(publisher.paths.html);assert.equal(output.split('/* TRACKER_STATE_START */').length,2);assert.equal(model.readEmbeddedState(output).policy.evidence,input.policy.evidence);assert.equal(fs.readFileSync(publisher.paths.state,'utf8'),stateText);assert.equal(fs.readFileSync(publisher.paths.html,'utf8'),html);
});
const result={purpose:'R08-PROGRESS11-REFRESH-001 binding/failure correction only',scope:'Pure binding checks and actual publisher control flow with injected in-memory I/O; production files read only, no browser/preview/native/filesystem-write simulation claimed as OS proof',attempt:2,maximum:2,node:process.version,time:new Date().toISOString(),publishedHtmlSha256:sha(html),publishedStateSha256:sha(stateText),checks,passed:checks.filter(x=>x.result==='PASS').length,failed:checks.filter(x=>x.result==='FAIL').length,oldSuitesRerun:false};fs.writeFileSync(path.join(__dirname,'verification-publication-binding-results.json'),JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result,null,2));process.exitCode=result.failed?1:0;

'use strict';
// Shared pure contract: copied verbatim into the standalone template at authoring time.
(function(root,factory){if(typeof module==='object'&&module.exports)module.exports=factory();else root.TrackerSessions=factory();})(typeof globalThis==='object'?globalThis:this,function(){
 const WORKFLOWS={active:'진행 중',internal_review:'내부 검토',environment_blocked:'환경 차단',user_action:'사용자 조치 대기',unconfirmed_wait:'대기 표시 · 대상 미확인',dependency_wait:'선행조건 대기',complete:'현재 범위 완료',idle:'요청 시 진행',unknown:'미확인'};
 const ACTIVITIES={delivered:'전달 확인',active:'실제 착수 확인',submitted:'제출 확인',completed:'완료 확인',idle:'미착수',unknown:'착수 미확인'};
 const KEYS=['id','name','scope','denominatorKnown','items','workflow','activity','currentTask','blocker','nextStep','nextOwner','verifiedAt','dimensions','sources','approvalEventKey'];
 function need(ok,message){if(!ok)throw Error(message);}
 function exact(v,keys){return v!==null&&typeof v==='object'&&!Array.isArray(v)&&Object.keys(v).length===keys.length&&keys.every(k=>Object.hasOwn(v,k));}
 function text(v){return typeof v==='string'&&v.trim().length>0&&v.length<=2000;}
 function iso(v){return typeof v==='string'&&/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z$/.test(v)&&Number.isFinite(Date.parse(v))&&new Date(v).toISOString()===v;}
 function safeEvidenceHref(path){
  if(typeof path!=='string'||path.length>1000||!path.startsWith('docs/')&&!path.startsWith('.orchestration/'))return null;
  const parts=path.split('/');if(parts.some(p=>!p||p==='.'||p==='..'||/[\\:#?\u0000-\u001f]/.test(p)))return null;
  return '../../'+parts.map(p=>encodeURIComponent(p)).join('/');
 }
 function calculate(session){const completed=session.items.filter(i=>i.done===true).length,total=session.denominatorKnown&&session.items.length>0?session.items.length:null;return {completed,total,percent:total===null?null:Math.round(completed*100/total)};}
 function validateSessions(rows,cutoff,events){
  need(Array.isArray(rows)&&rows.length===11&&iso(cutoff),'SESSIONS_COUNT_TIME');const ids=new Set();
  for(const s of rows){
   need(exact(s,KEYS)&&typeof s.id==='string'&&/^(0[1-9]|10|11)$/.test(s.id)&&!ids.has(s.id),'SESSION_FIELDS_ID');ids.add(s.id);
   for(const k of ['name','scope','currentTask','blocker','nextStep','nextOwner'])need(text(s[k]),'SESSION_TEXT_'+k);
   need(typeof s.denominatorKnown==='boolean'&&Array.isArray(s.items)&&s.items.length<=40&&(!s.denominatorKnown||s.items.length>0),'SESSION_DENOMINATOR');
   const itemIds=new Set();for(const i of s.items){need(exact(i,['id','label','done','evidence'])&&typeof i.id==='string'&&/^[a-z0-9-]{1,80}$/.test(i.id)&&!itemIds.has(i.id)&&text(i.label)&&typeof i.done==='boolean'&&text(i.evidence),'SESSION_ITEM');itemIds.add(i.id);if(i.done)need(i.evidence!=='UNKNOWN','SESSION_DONE_EVIDENCE');}
   need(typeof s.workflow==='string'&&typeof s.activity==='string'&&Object.hasOwn(WORKFLOWS,s.workflow)&&Object.hasOwn(ACTIVITIES,s.activity),'SESSION_WORKFLOW_ACTIVITY');
   need(iso(s.verifiedAt)&&s.verifiedAt<=cutoff,'SESSION_VERIFIED_TIME');
   need(exact(s.dimensions,['code','execution','acceptance'])&&Object.values(s.dimensions).every(text),'SESSION_DIMENSIONS');
   need(Array.isArray(s.sources)&&s.sources.length>0&&s.sources.length<=12,'SESSION_SOURCES');
   for(const p of s.sources)need(exact(p,['path','label','kind'])&&safeEvidenceHref(p.path)!==null&&text(p.label)&&['saved_file','pm_assignment','owner_snapshot'].includes(p.kind),'SESSION_SOURCE');
   if(s.workflow==='user_action'){
    const latest=new Map();for(const e of events||[]){const old=latest.get(e.id);if(!old||e.revision>old.revision)latest.set(e.id,e);}
    need(typeof s.approvalEventKey==='string'&&[...latest.values()].some(e=>e.id+':'+e.revision===s.approvalEventKey&&e.kind==='user_approval'&&e.status==='awaiting'&&e.sourceVerified&&['action','target','risk','responsePath'].every(k=>text(e[k])&&e[k]!=='UNKNOWN')),'SESSION_USER_ACTION_EVIDENCE');
   }else need(s.approvalEventKey===null,'SESSION_UNEXPECTED_APPROVAL');
   if(s.workflow==='complete')need(s.denominatorKnown&&calculate(s).percent===100&&s.activity==='completed','SESSION_COMPLETION');
  }
  return JSON.parse(JSON.stringify(rows));
 }
 function summarize(rows){const counts=Object.fromEntries(Object.keys(WORKFLOWS).map(k=>[k,0]));for(const s of rows)counts[s.workflow]++;return {counts,attention:rows.filter(s=>['environment_blocked','user_action','unconfirmed_wait','dependency_wait','internal_review','unknown'].includes(s.workflow))};}
 return {WORKFLOWS,ACTIVITIES,calculate,validateSessions,summarize,safeEvidenceHref};
});

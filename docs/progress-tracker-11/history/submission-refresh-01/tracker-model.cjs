'use strict';
const crypto=require('node:crypto');
const EVENT_KEYS=['id','revision','kind','status','observedAt','action','target','command','reason','risk','sourceThread','responsePath','sourceVerified','evidence'];
const STATUSES=['awaiting','resolved','superseded','unknown'];
const clone=x=>JSON.parse(JSON.stringify(x));
function need(test,message){if(!test)throw Error(message);}
function plain(x){return x!==null&&typeof x==='object'&&!Array.isArray(x);}
function iso(x){return typeof x==='string'&&/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z$/.test(x)&&Number.isFinite(Date.parse(x))&&new Date(x).toISOString()===x;}
function exact(x,keys){return plain(x)&&Object.keys(x).length===keys.length&&Object.keys(x).every(k=>keys.includes(k));}
function validateEvent(event){
 need(exact(event,EVENT_KEYS),'EVENT_FIELDS');
 need(typeof event.id==='string'&&/^[a-zA-Z0-9][a-zA-Z0-9_.-]{2,119}$/.test(event.id),'EVENT_ID');
 need(Number.isSafeInteger(event.revision)&&event.revision>0,'EVENT_REVISION');
 need(typeof event.kind==='string'&&['user_approval','internal_review'].includes(event.kind),'EVENT_KIND');
 need(typeof event.status==='string'&&STATUSES.includes(event.status),'EVENT_STATUS');
 need(iso(event.observedAt),'EVENT_TIME');need(typeof event.sourceVerified==='boolean','EVENT_VERIFIED');
 for(const k of ['action','target','command','reason','risk','sourceThread','responsePath','evidence'])need(typeof event[k]==='string'&&event[k].trim().length>0&&event[k].length<=2000,'EVENT_TEXT_'+k);
 return Object.fromEntries(EVENT_KEYS.map(k=>[k,event[k]]));
}
function latestEvents(events){const map=new Map();for(const raw of events){const e=validateEvent(raw),prior=map.get(e.id);if(!prior||e.revision>prior.revision)map.set(e.id,e);}return [...map.values()];}
function isPendingApproval(e){return e.kind==='user_approval'&&e.status==='awaiting'&&e.sourceVerified&&['action','target','risk','responsePath'].every(k=>e[k].trim()!=='UNKNOWN');}
function approvalViews(events){const latest=latestEvents(events);return {pending:latest.filter(isPendingApproval),unknown:latest.filter(e=>e.kind==='user_approval'&&(e.status==='unknown'||(e.status==='awaiting'&&!isPendingApproval(e)))),history:events.filter(e=>e.kind==='user_approval'),internal:latest.filter(e=>e.kind==='internal_review')};}
function mergeEvent(events,incoming){const event=validateEvent(incoming),history=events.map(validateEvent),same=history.find(e=>e.id===event.id&&e.revision===event.revision);if(same){need(JSON.stringify(same)===JSON.stringify(event),'EVENT_REVISION_CONFLICT');return {events:history,duplicate:true,notificationKey:null};}const prior=latestEvents(history).find(e=>e.id===event.id);if(prior){need(event.kind===prior.kind&&event.revision>prior.revision,'EVENT_REVISION_ORDER');need(event.observedAt>=prior.observedAt,'EVENT_TIME_ORDER');}return {events:[...history,event],duplicate:false,notificationKey:isPendingApproval(event)?event.id+':'+event.revision:null};}
function validateRequest(r){need(exact(r,['id','observedAt','reason','appRunningObserved','approvalKey']),'REQUEST_FIELDS');need(typeof r.id==='string'&&/^[a-zA-Z0-9_.-]{3,120}$/.test(r.id)&&iso(r.observedAt),'REQUEST_ID_TIME');need(['interval_observation','approval_event'].includes(r.reason),'REQUEST_REASON');need([true,false,null].includes(r.appRunningObserved),'REQUEST_RUNNING');need(r.approvalKey===null||typeof r.approvalKey==='string','REQUEST_APPROVAL');return clone(r);}
function validateState(state){
 need(exact(state,['schemaVersion','contentRevision','projectSnapshotAt','approvalEvidenceCutoffAt','policy','events','refresh','publication']),'STATE_FIELDS');
 need(state.schemaVersion===1&&Number.isSafeInteger(state.contentRevision)&&state.contentRevision>0,'STATE_VERSION');need(iso(state.projectSnapshotAt)&&iso(state.approvalEvidenceCutoffAt),'STATE_TIMES');
 const p=state.policy;need(exact(p,['dueAfterMinutes','heartbeatMinutes','mechanism','schedulerOwner','appRunningDetection','instantApprovalSubscription','noCatchupSupport','evidence']),'POLICY_FIELDS');need(p.dueAfterMinutes===120&&p.heartbeatMinutes===5&&p.mechanism==='coordinator_observed_heartbeat','POLICY_INTERVAL');for(const k of ['appRunningDetection','instantApprovalSubscription','noCatchupSupport'])need(p[k]==='UNVERIFIED','POLICY_UNVERIFIED');need(p.schedulerOwner==='coordinator'&&typeof p.evidence==='string','POLICY_OWNER');
 need(Array.isArray(state.events)&&state.events.length<=500,'EVENT_COUNT');const seen=new Map();for(const e of state.events){const valid=validateEvent(e),key=e.id+':'+e.revision;need(!seen.has(key),'EVENT_DUPLICATE_IN_STATE');seen.set(key,valid);}for(const id of new Set(state.events.map(e=>e.id))){const rows=state.events.filter(e=>e.id===id).sort((a,b)=>a.revision-b.revision);for(let i=1;i<rows.length;i++)need(rows[i].kind===rows[0].kind&&rows[i].observedAt>=rows[i-1].observedAt,'EVENT_HISTORY_ORDER');}
 need(exact(state.refresh,['pending','completed']),'REFRESH_FIELDS');need(Array.isArray(state.refresh.completed)&&state.refresh.completed.length<=500,'REFRESH_COMPLETED');
 if(state.refresh.pending!==null){const q=state.refresh.pending;need(exact(q,['request','coalescedIds']),'PENDING_FIELDS');validateRequest(q.request);need(Array.isArray(q.coalescedIds)&&q.coalescedIds.length<=500&&q.coalescedIds.every(x=>typeof x==='string')&&new Set(q.coalescedIds).size===q.coalescedIds.length,'PENDING_IDS');need(q.coalescedIds.includes(q.request.id),'PENDING_CURRENT_ID');}
 for(const item of state.refresh.completed){need(exact(item,['requestIds','completedAt','publicationRevision']),'COMPLETED_FIELDS');need(Array.isArray(item.requestIds)&&item.requestIds.every(x=>typeof x==='string')&&iso(item.completedAt)&&Number.isSafeInteger(item.publicationRevision)&&item.publicationRevision>0,'COMPLETED_VALUES');}
 const pub=state.publication;need(exact(pub,['revision','lastSuccessfulContentUpdateAt','artifactSha256','sourceDigest']),'PUBLICATION_FIELDS');need(Number.isSafeInteger(pub.revision)&&pub.revision>=0,'PUBLICATION_REVISION');need(pub.lastSuccessfulContentUpdateAt===null||iso(pub.lastSuccessfulContentUpdateAt),'PUBLICATION_TIME');for(const k of ['artifactSha256','sourceDigest'])need(pub[k]===null||typeof pub[k]==='string'&&/^[a-f0-9]{64}$/.test(pub[k]),'PUBLICATION_HASH');
 return clone(state);
}
function enqueueRefresh(input,raw){const state=validateState(input),r=validateRequest(raw);if(r.appRunningObserved!==true)return {state,queued:false,reason:'APP_RUNNING_NOT_VERIFIED'};if(r.reason==='interval_observation'){const last=state.publication.lastSuccessfulContentUpdateAt;if(last===null)return {state,queued:false,reason:'LAST_SUCCESS_UNKNOWN'};if(Date.parse(r.observedAt)-Date.parse(last)<120*60000)return {state,queued:false,reason:'NOT_DUE'};}else need(state.events.some(e=>e.kind==='user_approval'&&e.sourceVerified&&e.id+':'+e.revision===r.approvalKey),'APPROVAL_EVENT_NOT_VERIFIED');
 if(state.refresh.completed.some(c=>c.requestIds.includes(r.id)))return {state,queued:false,reason:'ALREADY_COMPLETED'};
 const q=state.refresh.pending;if(q?.coalescedIds.includes(r.id))return {state,queued:false,reason:'DUPLICATE_REQUEST'};
 if(q){need(q.coalescedIds.length<500,'COALESCED_LIMIT');q.coalescedIds.push(r.id);if(r.observedAt>=q.request.observedAt)q.request=r;}else state.refresh.pending={request:r,coalescedIds:[r.id]};return {state,queued:true,reason:'ONE_COALESCED_REQUEST'};
}
function semanticDigest(state){const copy=clone(state);delete copy.publication;return crypto.createHash('sha256').update(JSON.stringify(copy)).digest('hex');}
function inlineJson(value){return JSON.stringify(value).replace(/[<>&\u2028\u2029]/g,c=>({'<':'\\u003c','>':'\\u003e','&':'\\u0026','\u2028':'\\u2028','\u2029':'\\u2029'}[c]));}
function preparePublication(input,html,time){const state=validateState(input);need(iso(time),'PUBLICATION_OPERATION_TIME');const nextRevision=state.publication.revision+1;if(state.refresh.pending){need(state.refresh.completed.length<500,'COMPLETED_LIMIT');state.refresh.completed.push({requestIds:state.refresh.pending.coalescedIds,completedAt:time,publicationRevision:nextRevision});state.refresh.pending=null;}
 const sourceDigest=semanticDigest(state);state.publication={revision:nextRevision,lastSuccessfulContentUpdateAt:time,artifactSha256:null,sourceDigest};const view=clone(state);delete view.publication.artifactSha256;
 const marker=/\/\* TRACKER_STATE_START \*\/[\s\S]*?\/\* TRACKER_STATE_END \*\//g;need([...html.matchAll(marker)].length===1,'INLINE_MARKER_COUNT');const output=html.replace(marker,()=>`/* TRACKER_STATE_START */\nconst TRACKER_STATE=${inlineJson(view)};\n/* TRACKER_STATE_END */`);state.publication.artifactSha256=crypto.createHash('sha256').update(output).digest('hex');return {state,html:output,sourceDigest};}
module.exports={validateEvent,validateState,latestEvents,isPendingApproval,approvalViews,mergeEvent,enqueueRefresh,preparePublication,semanticDigest,inlineJson};

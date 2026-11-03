'use strict';
// Explicit owner maintenance only. No timer, app detector, subscription or network.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),vm=require('node:vm');
const {validateState,preparePublication,publicationBinding,validateInput,contentInput,canonical,templateBody}=require('./tracker-model.cjs');
const paths={state:path.join(__dirname,'tracker-state.json'),html:path.join(__dirname,'index.html'),input:path.join(__dirname,'tracker-input.json'),template:path.join(__dirname,'tracker-template.html')};
function readPublished(io){const current=validateState(JSON.parse(io.readFileSync(paths.state,'utf8'))),html=io.readFileSync(paths.html,'utf8');return {...publicationBinding(current,html),html};}
function inspect(io=fs){const checked=readPublished(io);return {status:'CURRENT',lastSuccessfulContentUpdateAt:checked.lastSuccessfulContentUpdateAt,publicationRevision:checked.publicationRevision,artifactSha256:checked.artifactSha256};}
function publish(io=fs,clock=()=>new Date().toISOString()){
 // Published state is never a draft. A damaged baseline is an error, not a repair request.
 const checked=readPublished(io),current=checked.state,input=JSON.parse(io.readFileSync(paths.input,'utf8')),template=io.readFileSync(paths.template,'utf8'),candidate=validateInput(input,current.publication);
 if(canonical(contentInput(current))===canonical(contentInput(candidate))&&templateBody(template)===templateBody(checked.html))return {status:'NO_CHANGE',lastSuccessfulContentUpdateAt:checked.lastSuccessfulContentUpdateAt,publicationRevision:checked.publicationRevision};
 const at=clock();if(Date.parse(at)<Date.parse(checked.lastSuccessfulContentUpdateAt))throw Error('PUBLICATION_CLOCK_BEFORE_BASELINE');const prepared=preparePublication(candidate,template,at);const scripts=[...prepared.html.matchAll(/<script>([\s\S]*?)<\/script>/g)];if(scripts.length!==1)throw Error('SCRIPT_COUNT');new vm.Script(scripts[0][1]);
 const resultPath=path.join(__dirname,'tracker-publication-'+at.replace(/[^0-9]/g,'')+'.json');if(io.existsSync(resultPath))throw Error('PUBLICATION_RESULT_EXISTS');
 io.writeFileSync(paths.html,prepared.html);const htmlReadback=io.readFileSync(paths.html,'utf8'),actual=crypto.createHash('sha256').update(htmlReadback).digest('hex');if(actual!==prepared.state.publication.artifactSha256)throw Error('HTML_READBACK_MISMATCH');
 // Normalize the draft before committing the success marker; never erase request history.
 const normalizedInput=contentInput(prepared.state);io.writeFileSync(paths.input,JSON.stringify(normalizedInput,null,2)+'\n');if(canonical(JSON.parse(io.readFileSync(paths.input,'utf8')))!==canonical(normalizedInput))throw Error('INPUT_READBACK_MISMATCH');
 io.writeFileSync(paths.state,JSON.stringify(prepared.state,null,2)+'\n');const saved=validateState(JSON.parse(io.readFileSync(paths.state,'utf8')));publicationBinding(saved,htmlReadback);
 const result={status:'SUCCESS',operationAt:at,timeSemantics:'Timestamp of the operation whose HTML/draft writes, exact readbacks and published marker completed; not a browser load or scheduler observation',artifact:paths.html,artifactSha256:actual,statePath:paths.state,inputPath:paths.input,stateSha256:crypto.createHash('sha256').update(io.readFileSync(paths.state)).digest('hex'),publicationRevision:saved.publication.revision,schedulerChanged:false,nativeExecuted:false};io.writeFileSync(resultPath,JSON.stringify(result,null,2)+'\n',{flag:'wx'});return {...result,resultPath};
}
if(require.main===module){try{console.log(JSON.stringify(process.argv[2]==='--inspect'?inspect():publish(),null,2));}catch(e){console.error(JSON.stringify({status:'UNKNOWN',reason:e.message}));process.exitCode=process.argv[2]==='--inspect'?2:1;}}
module.exports={publish,inspect,paths};

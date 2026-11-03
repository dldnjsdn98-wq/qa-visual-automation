'use strict';
// Explicit owner maintenance only. No timer, app detector, subscription or network.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),vm=require('node:vm');
const {validateState,preparePublication,semanticDigest}=require('./tracker-model.cjs');
function publish(){const statePath=path.join(__dirname,'tracker-state.json'),htmlPath=path.join(__dirname,'index.html');const current=validateState(JSON.parse(fs.readFileSync(statePath,'utf8'))),oldHtml=fs.readFileSync(htmlPath,'utf8'),oldHash=crypto.createHash('sha256').update(oldHtml).digest('hex');
 if(current.refresh.pending===null&&current.publication.sourceDigest===semanticDigest(current)&&current.publication.artifactSha256===oldHash)return {status:'NO_CHANGE',lastSuccessfulContentUpdateAt:current.publication.lastSuccessfulContentUpdateAt};
 const at=new Date().toISOString(),prepared=preparePublication(current,oldHtml,at);const scripts=[...prepared.html.matchAll(/<script>([\s\S]*?)<\/script>/g)];if(scripts.length!==1)throw Error('SCRIPT_COUNT');new vm.Script(scripts[0][1]);
 const resultPath=path.join(__dirname,'tracker-publication-'+at.replace(/[^0-9]/g,'')+'.json');if(fs.existsSync(resultPath))throw Error('PUBLICATION_RESULT_EXISTS');
 fs.writeFileSync(htmlPath,prepared.html);const actual=crypto.createHash('sha256').update(fs.readFileSync(htmlPath)).digest('hex');if(actual!==prepared.state.publication.artifactSha256)throw Error('HTML_READBACK_MISMATCH');
 // Success marker is written only after the HTML write and exact readback succeed.
 fs.writeFileSync(statePath,JSON.stringify(prepared.state,null,2)+'\n');const saved=validateState(JSON.parse(fs.readFileSync(statePath,'utf8')));if(saved.publication.artifactSha256!==actual)throw Error('STATE_READBACK_MISMATCH');
 const result={status:'SUCCESS',operationAt:at,timeSemantics:'Timestamp of the operation whose HTML write/readback and success marker completed; not a browser load or global scheduler observation',artifact:htmlPath,artifactSha256:actual,statePath,stateSha256:crypto.createHash('sha256').update(fs.readFileSync(statePath)).digest('hex'),publicationRevision:saved.publication.revision,schedulerChanged:false,nativeExecuted:false};fs.writeFileSync(resultPath,JSON.stringify(result,null,2)+'\n',{flag:'wx'});return {...result,resultPath};}
if(require.main===module){try{console.log(JSON.stringify(publish(),null,2));}catch(e){console.error(e.message);process.exitCode=1;}}
module.exports={publish};

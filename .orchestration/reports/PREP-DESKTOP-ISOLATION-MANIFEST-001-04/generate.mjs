// New prospective generator over saved data only. No materialization/resolver APIs.
import fs from 'node:fs';
import crypto from 'node:crypto';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {performance} from 'node:perf_hooks';
import {readBounded} from './io.mjs';
import {CAPS,requireThat as check,relative,rootArgument,below,fold,certifyGraph,registerNamespace,budgetPath,parseSavedJSON} from './model.mjs';
const started=performance.now(),repo='C:/Dev/qa-visual-automation';
const own=path.dirname(fileURLToPath(import.meta.url));
check(process.argv.length===6 && process.argv[2]==='--root' && process.argv[4]==='--ui-sha256','CLI_ARGUMENTS');
const root=rootArgument(process.argv[3]),uiSha=process.argv[5];
check(/^[a-f0-9]{64}$/.test(uiSha),'UI_PIN');
const evidence='.orchestration/reports/PLAN-DESKTOP-DEPENDENCY-COPY-001-04/';
const pins=[
 ['.orchestration/reports/ARCH-DESKTOP-PROOF-ISOLATION-001-02.md','4f620219fe35295b9be471ad272fc925c0e5ec943828505fe68dc1b56f5cb702'],
 ['.orchestration/handoffs/ARCH-DESKTOP-PROOF-ISOLATION-001-02.md','3e5ce545c4f2c86e3b1f0139e5618b25884c3187da4d520032eb0aba7e2b7afe'],
 ['.orchestration/reports/REVIEW-DESKTOP-PROOF-ISOLATION-001-08.md','442cbbf79f3f2d9548f22e3bad36a9225b14f9c3025b0b40e680c3cfe1187105'],
 ['.orchestration/handoffs/REVIEW-DESKTOP-PROOF-ISOLATION-001-08.md','04be7676e05380bcf27135568bf241fe52a8067bdb7bd9840048ee12c6f76611'],
 ['.orchestration/reports/REVIEW-DESKTOP-DEPENDENCY-COPY-001-08-r2.md','a4afafd84278f2b8f9729f96f7601e4a485ae7d6e186873c7e7380b54609d2b1'],
 ['.orchestration/handoffs/REVIEW-DESKTOP-DEPENDENCY-COPY-001-08-r2.md','b4a934f11e6221770b2cc44abdbb50d268e5e923c9848b7f4d8ca617834c9cc3'],
 ['docs/architecture/desktop-local-contract-r3.md','2b4ee1f81fc877d074903ccbfea05afef164ea6e2e007031ef2023a78be2e0e3'],
 [evidence+'evidence-manifest.json','62af2ef98e8dc800250891fdd1662e30f5aca994a4c51bcc88c1b953c1dca976']];
const inputPins=[],readCache=new Map();let readBytes=0;
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
function readPinned(full,expected){
 if(readCache.has(full)){check(readCache.get(full).hash===expected,'DUPLICATE_PIN_CONFLICT');return readCache.get(full).buffer;}
 const stat=fs.lstatSync(full);check(stat.isFile()&&!stat.isSymbolicLink(),'INPUT_REGULAR');
 check(stat.size<=CAPS.inputBytes-readBytes,'INPUT_SIZE');const buffer=readBounded(full,CAPS.inputBytes-readBytes);readBytes+=buffer.length;
 check(readBytes<=CAPS.inputBytes && performance.now()-started<=CAPS.generatorMs,'INPUT_BUDGET');
 check(sha(buffer)===expected,'INPUT_SHA256:'+full);
 inputPins.push({path:full,size:buffer.length,sha256:expected});readCache.set(full,{buffer,hash:expected});return buffer;
}
for(const [p,h] of pins)readPinned(repo+'/'+p,h);
const originalManifest=parseSavedJSON(readCache.get(repo+'/'+evidence+'evidence-manifest.json').buffer.toString('utf8'));
check(originalManifest.entries.length===16,'ORIGINAL_MANIFEST_SIZE');
const entryNames=new Set();
for(const e of originalManifest.entries){
 relative(e.file);check(!e.file.includes('/')&&!entryNames.has(e.file),'MANIFEST_LEAF');entryNames.add(e.file);
 const buffer=readPinned(repo+'/'+evidence+e.file,e.sha256);check(buffer.length===e.size,'INPUT_SIZE_PIN');
}
const saved=name=>parseSavedJSON(readCache.get(repo+'/'+evidence+name).buffer.toString('utf8'));
const graph=saved('graph.json'),files=saved('files.json'),binding=saved('lock-binding.json'),summary=saved('summary.json');
const ui=parseSavedJSON(readPinned(own+'/ui-inputs.json',uiSha).toString('utf8'));
check(graph.nodes.length===121&&graph.links.length===172&&graph.edges.length===243&&graph.roots.length===12,'PINNED_POPULATIONS');
check(files.length===14099&&binding.contexts.length===121&&binding.checks.length===160,'PINNED_FILE_BINDINGS');
check(graph.nodes.length<=CAPS.nodes&&graph.edges.length<=CAPS.edges&&graph.links.length<=CAPS.aliases&&files.length<=CAPS.files,'GRAPH_BUDGET');
const m=certifyGraph(graph,binding),contextsByNode=new Map(binding.contexts.map(c=>[c.node,c]));
check(contextsByNode.size===121,'SNAPSHOT_CONTEXT_UNIQUE');
const physical=graph.nodes.map(n=>{
 const c=contextsByNode.get(n.id);check(c&&c.virtualInstance===n.virtualInstance,'SNAPSHOT_CONTEXT');
 budgetPath(root,m.canonical.get(n.id));return {node:n.id,sourceRoot:n.source,name:n.name,version:n.version,virtualInstance:n.virtualInstance,
 contextKey:m.contexts.get(n.virtualInstance),snapshotKey:c.snapshotKey,destinationSuffix:m.canonical.get(n.id),
 sourceProviders:graph.edges.filter(e=>e.from===n.id&&e.target).map(e=>({slot:e.name,node:e.target})),identityBasis:'EXACT_SAVED_SOURCE_ROOT_AND_CONTEXT_NOT_HASH'};
});
const namespace=physical.map(p=>[p.destinationSuffix,'directory']);
const payload=files.map(f=>{
 const n=m.byId.get(f.node);check(n,'FILE_NODE');
 const suffix=below(f.path,n.source),destinationSuffix=m.canonical.get(f.node)+'/'+suffix;
 check(Number.isSafeInteger(f.size)&&f.size>=0&&f.size<=CAPS.fileBytes&&/^[a-f0-9]{64}$/.test(f.sha256),'FILE_SIZE_HASH');
 for(const k of ['dev','ino','nlink','mode','mtimeNs','ctimeNs','birthtimeNs'])check(typeof f[k]==='string'&&/^\d+$/.test(f[k]),'SOURCE_IDENTITY_FIELD');
 check(BigInt(f.nlink)>1n,'SAVED_HARDLINK_BASELINE');
 budgetPath(root,destinationSuffix);namespace.push([destinationSuffix,'file']);
 return {node:f.node,source:{...f},packageSuffix:suffix,destinationSuffix,
 category:/\.(node|dll)$/i.test(suffix)?'NATIVE_PAYLOAD':'PHYSICAL_PAYLOAD',
 sourceAclBaseline:'UNKNOWN',destinationRequired:{regular:true,nlink:1,sourceFileIdDistinct:true,pairwiseFileIdDistinct:true},status:'NOT_MATERIALIZED'};
});
const byNodeFiles=new Map(graph.nodes.map(n=>[n.id,payload.filter(f=>f.node===n.id)]));
check([...byNodeFiles.values()].every(a=>a.length>0),'EMPTY_PACKAGE_PAYLOAD_UNSUPPORTED');
const aliasSeen=new Set();
const aliases=graph.links.map((l,index)=>{
 const n=m.bySource.get(l.target);check(n,'ALIAS_TARGET_SOURCE_IDENTITY');
 const destinationSuffix=m.translate(l.entry);check(!aliasSeen.has(fold(destinationSuffix)),'ALIAS_DUPLICATE');aliasSeen.add(fold(destinationSuffix));
 check(destinationSuffix!==m.canonical.get(n.id),'ALIAS_SELF');
 const isRoot=!l.entry.startsWith('frontend/node_modules/.pnpm/');
 const edges=graph.edges.map((e,i)=>({e,i})).filter(({e})=>e.target&&e.entry===l.entry);
 const roots=graph.roots.map((r,i)=>({r,i})).filter(({r})=>r.entry===l.entry);
 check(isRoot?roots.length===1&&edges.length===0:edges.length===1&&roots.length===0,'ALIAS_PROVENANCE_CARDINALITY');
 for(const {e} of edges)check(e.target===n.id,'EDGE_ALIAS_TARGET');
 for(const {r} of roots)check(r.node===n.id,'ROOT_ALIAS_TARGET');
 namespace.push([destinationSuffix,'alias']);budgetPath(root,destinationSuffix);
 const ingress=byNodeFiles.get(n.id).map(f=>({file:f.source.path,suffix:destinationSuffix+'/'+f.packageSuffix}));
 for(const f of ingress)budgetPath(root,f.suffix);
 return {id:'a'+String(index).padStart(3,'0'),sourceEntry:l.entry,sourceTarget:l.target,savedKind:l.kind,
 destinationSuffix,targetNode:n.id,targetSuffix:m.canonical.get(n.id),kind:'PROPOSED_IO_REPARSE_TAG_MOUNT_POINT',
 adoption:'UNADOPTED_CURRENT_POLICY_FORBIDS_LINKS',provenance:{category:isRoot?'IMPORTER':'CONTEXT',
 edgeIndices:edges.map(({i})=>i),rootIndices:roots.map(({i})=>i)},
 ingressPayloadPaths:{count:ingress.length,maxUtf16:Math.max(...ingress.map(f=>(root+'/'+f.suffix).length)),
 longest:ingress.reduce((a,b)=>a.suffix.length>=b.suffix.length?a:b).suffix},status:'NOT_MATERIALIZED'};
});
for(const e of graph.edges.filter(e=>e.target))check(aliases.some(a=>a.sourceEntry===e.entry&&a.targetNode===e.target),'MISSING_PRESENT_ALIAS');
for(const c of binding.checks){const e=graph.edges.find(e=>e.from===c.from&&e.name===c.name&&e.target===c.to);check(e&&m.byId.get(c.to)?.version===c.observedVersion&&m.byId.get(c.to)?.virtualInstance===c.virtualInstance&&contextsByNode.get(c.to)?.snapshotKey===c.expectedSnapshot,'POSITIVE_SNAPSHOT_BINDING');}
const expectedUI=['app/globals.css','app/layout.tsx','app/page.tsx','components/catalog.tsx','components/common.tsx','components/screenshots.tsx','components/strings.tsx','components/workspace.tsx','lib/api.ts','lib/navigation.ts','lib/types.ts','next-env.d.ts','next.config.ts','package-lock.json','package.json','tests/api.test.ts','tests/components.test.tsx','tests/integration/contract.test.ts','tests/setup.ts','tsconfig.json','vitest.config.mts'];
check(ui.inputs.length===expectedUI.length,'UI_EXACT_COUNT');
const uiInputs=ui.inputs.map((i,index)=>{
 check(i.destinationSuffix===expectedUI[index]&&Number.isSafeInteger(i.size)&&i.size>=0&&i.size<=1048576&&/^[a-f0-9]{64}$/.test(i.sha256),'UI_EXACT_LIST_SIZE_HASH');
 for(const k of ['dev','ino','nlink','mode','size','mtimeNs','ctimeNs','birthtimeNs'])check(typeof i.identity[k]==='string'&&/^\d+$/.test(i.identity[k]),'UI_IDENTITY');
 relative(i.destinationSuffix);check(i.source==='frontend/'+i.destinationSuffix,'UI_PREFIX');budgetPath(root,i.destinationSuffix);
 namespace.push([i.destinationSuffix,'file']);return {...i,category:'UI_CONFIG_INPUT',status:'NOT_MATERIALIZED'};
});
check(payload.length+uiInputs.length<=CAPS.files&&uiInputs.reduce((s,i)=>s+i.size,0)<=4194304,'AGGREGATE_FILE_UI_BUDGET');
check(ui.copyOnlyDeltas.length===3&&ui.copyOnlyDeltas.every(d=>['next.config.ts','next-env.d.ts','tsconfig.json'].includes(d.file)&&d.status==='PROPOSED_NOT_APPLIED'),'DELTA_TARGET_WHITELIST');
for(const d of ui.copyOnlyDeltas)budgetPath(root,d.file);
budgetPath(root,ui.copyOnlyDeltas.find(d=>d.file==='tsconfig.json').set['compilerOptions.tsBuildInfoFile'].replace(/^\.\//,''));
const namespaceObjects=registerNamespace(namespace);
const negative=graph.edges.map((e,index)=>({e,index})).filter(({e})=>!e.target).map(({e,index})=>{
 check(e.target===null&&e.optional===true&&e.entry===null,'OBSERVED_NEGATIVE_SHAPE');
 return {edgeIndex:index,from:e.from,slot:e.name,sourceObservation:'WITNESSED_DECLARED_GRAPH_ABSENCE',
 preservedRecord:e,scope:'SAVED_GRAPH_CANDIDATES_ONLY_NOT_FULL_RUNTIME',
 prospectiveCandidates:e.candidates.map(p=>{try{const translatedSuffix=m.translate(p);budgetPath(root,translatedSuffix);return {source:p,translatedSuffix,status:'DECLARATIVE_PATH_ONLY'};}catch(err){return {source:p,status:'UNBOUND_NAMESPACE_UNKNOWN',reason:err.message};}}),
 finalNegativeCertificate:'UNKNOWN'};
});
const observedSkips=binding.skipped.filter(s=>s.observedAbsent===true),unknownSkips=binding.skipped.filter(s=>s.observedAbsent===false);
check(negative.length===83&&observedSkips.length===56&&unknownSkips.length===1,'NEGATIVE_POPULATIONS');
const u=unknownSkips[0];check(u.from==='n048'&&u.name==='@types/node'&&u.value==='24.13.6'&&u.optional===true,'UNKNOWN_EXACT_SLOT');
check(!graph.edges.some(e=>e.from===u.from&&e.name===u.name),'UNKNOWN_MISSING_DECLARED_EDGE');
const totalBytes=payload.reduce((s,f)=>s+f.source.size,0),uiBytes=uiInputs.reduce((s,i)=>s+i.size,0);
check(totalBytes===417985270&&summary.source.bytes===totalBytes,'SAVED_BYTES');
check(totalBytes+uiBytes<=CAPS.bytes,'FIXTURE_BYTES');
const nlinkHistogram=Object.fromEntries([...new Set(files.map(f=>f.nlink))].sort((a,b)=>Number(a)-Number(b)).map(k=>[k,files.filter(f=>f.nlink===k).length]));
const categories=[
 {category:'PHYSICAL_PAYLOAD',policy:'Immutable regular CREATE_NEW files; no reparse; destination nlink1; independent IDs',maxUtf16:Math.max(...payload.map(f=>(root+'/'+f.destinationSuffix).length)),certificate:'DECLARATIVE_SAVED_FILE_PATHS_ONLY'},
 {category:'ALIAS_ENTRY',policy:'172 exact proposed directory junction ingress objects only; currently forbidden',maxUtf16:Math.max(...aliases.map(a=>(root+'/'+a.destinationSuffix).length)),certificate:'DECLARATIVE_UNADOPTED'},
 {category:'ALIAS_INGRESS_PAYLOAD',policy:'Every listed alias crossed with its known target payload suffixes; arbitrary subpaths UNKNOWN',maxUtf16:Math.max(...aliases.map(a=>a.ingressPayloadPaths.maxUtf16)),certificate:'DECLARATIVE_KNOWN_SUFFIXES_ONLY'},
 {category:'UI_CONFIG_INPUT',policy:'21 explicit tracked files; copied deltas not applied; no .env or existing caches',maxUtf16:Math.max(...uiInputs.map(i=>(root+'/'+i.destinationSuffix).length)),certificate:'BOUNDED_CURRENT_TEXT_METADATA_ONLY'},
 ...[['GENERATED_OUTPUT','.next'],['EXPORT_OUTPUT','out'],['CACHE','.proof-cache'],['TEMP','.proof-temp'],['JOURNAL','.proof-journal'],['LOG','.proof-log']].map(([category,prefix])=>({category,prefix,maxAdditionalSuffixUtf16:CAPS.path-root.length-prefix.length-2,certificate:'UNKNOWN_NOT_ENUMERATED',policy:'Future exact generated-file whitelist and immutable-namespace separation required; no prefix grants arbitrary reads/writes'})),
 {category:'NATIVE_PAYLOAD',policy:'Six saved .node/DLL payloads keep package suffixes; DLL/import/load certificate UNKNOWN',count:payload.filter(f=>f.category==='NATIVE_PAYLOAD').length,certificate:'UNKNOWN_NATIVE_ABI_LOADER_AND_HOST_EXCEPTIONS'}];
const blockers=[
 ['CURRENT_NO_LINK','Proposed172 aliases are unadopted; current no-link/no-shared-write policy unchanged'],
 ['N048_UNKNOWN','Optional n048 sharp -> @types/node snapshot slot has no declared observation; disposition required before materialization'],
 ['FULL_RUNTIME_CLOSURE','CJS/ESM,exports/imports,self-reference,TS/typesVersions,Next/Webpack,computed/relative/global/ancestor/private-hoist lookups UNKNOWN; missing alias is not absence'],
 ['CANONICAL_CACHE_IDENTITY','Algebraic equality of targets is not a runtime module-cache/condition certificate'],
 ['LIVE_SOURCE_BASELINE','Saved per-file IDs/nlink/hashes are not current dependency/ACL attestation; native owner/ACL baseline missing'],
 ['WINDOWS_PROTECTION','Stable object/ancestor/target handles,raw tags,flush/reopen,identity/race protection under32 handles UNQUALIFIED;03 owns capability package'],
 ['CHILD_CONFINEMENT','Destination-only child/transitive reads/writes,no-egress,limited host Node/OS exception enforcement UNKNOWN; cwd/temp/Job/posthash are insufficient'],
 ['GENERATED_PATHS','Output/cache/temp/journal/native search and arbitrary ingress/subpaths lack complete path/inventory certificate'],
 ['PRODUCT_LOCK_MISMATCH','Proof pnpm identity remains separate from mismatched npm product lock; release reproducibility unresolved'],
 ['UI_COPY_DELTA','Static-export config and generated type-input deltas are proposed only; copied typecheck/build unqualified']
].map(([code,reason])=>({code,status:'BLOCKING_NOT_MATERIALIZED',reason}));
const result={schemaVersion:1,task:'PREP-DESKTOP-ISOLATION-MANIFEST-001',owner:'04',status:'NOT_MATERIALIZED',
 staticResult:'DECLARATIVE_MAPPING_READY_FOR_REVIEW',executionGo:false,root:{exact:root,uuidChars:36,utf16Length:80,created:false,reserved:false,existenceChecked:false},
 inputPins,caps:CAPS,physical,aliases,files:payload,uiInputs,copyOnlyDeltas:ui.copyOnlyDeltas,
 negativeWitnesses:negative,snapshotSkips:{observed:observedSkips,unknown:unknownSkips,absenceInferredFromMissingAlias:false},categories,blockers,
 totals:{physical:physical.length,contexts:m.contexts.size,aliases:aliases.length,contextAliases:aliases.filter(a=>a.provenance.category==='CONTEXT').length,
 importerAliases:aliases.filter(a=>a.provenance.category==='IMPORTER').length,files:payload.length,bytes:totalBytes,uiFiles:uiInputs.length,uiBytes,
 positiveBindings:binding.checks.length,graphNegatives:negative.length,snapshotObservedAbsences:observedSkips.length,snapshotUnknowns:unknownSkips.length,namespaceObjects,nlinkHistogram,
 ingressKnownFilePaths:aliases.reduce((s,a)=>s+a.ingressPayloadPaths.count,0)},
 enforcement:{implemented:false,materialization:'NOT_RUN',destinationFileIds:'NOT_RUN',sourceAcl:'UNKNOWN',runtime:'NOT_RUN',remainingFixtureByteAllowance:CAPS.bytes-totalBytes-uiBytes,
 preCreationFreeSpace:'payload+UI+8GiB reserve and128MiB checkpoints; NOT_RUN',generatedBudgets:'Within total4GiB/80000 files,depth24,path240; actual enforcement NOT_RUN'},
 attribution:{generator:'NEW_STATIC_SAVED_DATA_ONLY',historical02Path239237:'NOT_REVALIDATED_RETROACTIVELY',sourceInventory:'HISTORICAL_OWNER04',r2Findings:'CLOSED_DOCUMENT_CORRECTION_ONLY',desktopP3AC:'ALL_12_NOT_RUN',phase3:'IN_PROGRESS',exportProof:'BLOCKED'}};
check(performance.now()-started<=CAPS.generatorMs,'GENERATOR_DEADLINE');
const output=JSON.stringify(result,null,2)+'\n';check(Buffer.byteLength(output)<=CAPS.outputBytes,'OUTPUT_BUDGET');
check(performance.now()-started<=CAPS.generatorMs,'SERIALIZATION_DEADLINE');
fs.writeFileSync(own+'/manifest.json',output,{flag:'wx'});
check(performance.now()-started<=CAPS.generatorMs,'PUBLICATION_DEADLINE');
const diagnostic=JSON.stringify({status:result.status,staticResult:result.staticResult,totals:result.totals,pathCategories:categories,elapsedMs:Math.ceil(performance.now()-started)})+'\n';check(Buffer.byteLength(diagnostic)<=16384,'STDOUT_BUDGET');process.stdout.write(diagnostic);

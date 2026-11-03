// Static JSON/schema/provenance checks and in-memory rejection cases only.
import fs from 'node:fs';
import crypto from 'node:crypto';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {performance} from 'node:perf_hooks';
import {readBounded} from './io.mjs';
import {CAPS,relative,rootArgument,below,fold,mapping,certifyGraph,certifyUIDeltas,GENERATED_PREFIXES,generatedDeclarations,certifyGeneratedCategories,registerNamespace,budgetPath,parseSavedJSON,requireThat as check} from './model.mjs';
const start=performance.now(),own=path.dirname(fileURLToPath(import.meta.url));
check(process.argv.length===4 && process.argv[2]==='--output-root' && own.replaceAll('\\','/')==='C:/Dev/qa-visual-automation/.orchestration/reports/PREP-DESKTOP-ISOLATION-MANIFEST-001-04-r2' && process.argv[3]===own.replaceAll('\\','/'),'R2_OUTPUT_ROOT_BINDING');
const repo='C:/Dev/qa-visual-automation',base=repo+'/.orchestration/reports/PLAN-DESKTOP-DEPENDENCY-COPY-001-04/';
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
let readBytes=0;const readCache=new Map();
const read=p=>{const key=p.replaceAll('\\','/');if(readCache.has(key))return readCache.get(key);const bytes=readBounded(p,CAPS.inputBytes-readBytes);readBytes+=bytes.length;readCache.set(key,bytes);return bytes;};
const json=p=>parseSavedJSON(read(p).toString('utf8'));
const schema=json(own+'/schema.json'),manifest=json(own+'/manifest.json');
const graph=json(base+'graph.json'),sourceFiles=json(base+'files.json'),binding=json(base+'lock-binding.json'),ui=json(own+'/ui-inputs.json');
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function shape(value,s,label='$'){
 if(s.$ref){check(s.$ref.startsWith('#/$defs/'),'SCHEMA_REF');return shape(value,schema.$defs[s.$ref.slice(8)],label);}
 if(s.oneOf){let matches=0;for(const branch of s.oneOf){try{shape(value,branch,label);matches++;}catch{}}check(matches===1,'SCHEMA_ONEOF:'+label);}
 if(typeof value==='string'&&'maxLength'in s)check([...value].length<=s.maxLength,'SCHEMA_STRING_MAX:'+label);
 if('const'in s)check(same(value,s.const),'SCHEMA_CONST:'+label);
 if(s.enum)check(s.enum.some(v=>same(v,value)),'SCHEMA_ENUM:'+label);
 if(s.type){const actual=Array.isArray(value)?'array':value===null?'null':typeof value;
  check(s.type==='integer'?Number.isSafeInteger(value):actual===s.type,'SCHEMA_TYPE:'+label);}
 if(typeof value==='string'&&s.pattern)check(new RegExp(s.pattern,'u').test(value),'SCHEMA_PATTERN:'+label);
 if(typeof value==='number'){if('minimum'in s)check(value>=s.minimum,'SCHEMA_MIN:'+label);if('maximum'in s)check(value<=s.maximum,'SCHEMA_MAX:'+label);}
 if(Array.isArray(value)){if('minItems'in s)check(value.length>=s.minItems,'SCHEMA_ARRAY_MIN:'+label);if('maxItems'in s)check(value.length<=s.maxItems,'SCHEMA_ARRAY_MAX:'+label);if(s.items)value.forEach((v,i)=>shape(v,s.items,label+'['+i+']'));}
 else if(value!==null&&typeof value==='object'){
  for(const k of s.required||[])check(Object.hasOwn(value,k),'SCHEMA_REQUIRED:'+label+'.'+k);
  if(s.additionalProperties===false)for(const k of Object.keys(value))check(Object.hasOwn(s.properties||{},k),'SCHEMA_UNKNOWN_PROPERTY:'+label+'.'+k);
  for(const [k,v]of Object.entries(s.properties||{}))if(Object.hasOwn(value,k))shape(value[k],v,label+'.'+k);
 }
}
const originalFiles=new Map(sourceFiles.map(f=>[f.path,f]));
check(originalFiles.size===sourceFiles.length,'SAVED_SOURCE_DUPLICATE');
const m=certifyGraph(graph,binding),ctx=new Map(binding.contexts.map(c=>[c.node,c]));
function certify(v){
 shape(v,schema);rootArgument(v.root.exact);check(same(v.caps,CAPS),'CAPS_CHANGED');
 const entries=[],nodeIds=new Set(),seenFiles=new Set();
 for(const p of v.physical){const n=m.byId.get(p.node);check(n&&!nodeIds.has(p.node),'PHYSICAL_NODE_SET');nodeIds.add(p.node);
  check(p.sourceRoot===n.source&&p.name===n.name&&p.version===n.version&&p.virtualInstance===n.virtualInstance&&p.snapshotKey===ctx.get(n.id).snapshotKey&&p.contextKey===m.contexts.get(n.virtualInstance)&&p.destinationSuffix===m.canonical.get(n.id),'PHYSICAL_EXACT_IDENTITY');
  check(same(p.sourceProviders,graph.edges.filter(e=>e.from===p.node&&e.target).map(e=>({slot:e.name,node:e.target}))),'PROVIDER_SET');entries.push([p.destinationSuffix,'directory']);}
 const fileGroups=new Map(graph.nodes.map(n=>[n.id,[]]));
 for(const f of v.files){const original=originalFiles.get(f.source.path);check(original&&!seenFiles.has(original.path)&&same(f.source,original),'SOURCE_PER_FILE_BASELINE');seenFiles.add(original.path);
  check(f.node===original.node&&f.packageSuffix===below(original.path,m.byId.get(f.node).source)&&f.destinationSuffix===m.canonical.get(f.node)+'/'+f.packageSuffix,'FILE_EXACT_MAPPING');
  check(f.category===(/\.(node|dll)$/i.test(f.packageSuffix)?'NATIVE_PAYLOAD':'PHYSICAL_PAYLOAD'),'FILE_CATEGORY');
  budgetPath(v.root.exact,f.destinationSuffix);entries.push([f.destinationSuffix,'file']);fileGroups.get(f.node).push(f);
 }
 const linkEntries=new Map(graph.links.map(l=>[l.entry,l])),seenAliases=new Set();
 let ingressKnownFilePaths=0,ingressMax=0;
 for(const a of v.aliases){const l=linkEntries.get(a.sourceEntry),n=l&&m.bySource.get(l.target);
  check(l&&!seenAliases.has(a.sourceEntry)&&a.sourceTarget===l.target&&a.savedKind===l.kind&&a.targetNode===n.id&&a.targetSuffix===m.canonical.get(n.id)&&a.destinationSuffix===m.translate(l.entry),'ALIAS_EXACT_PROVENANCE');seenAliases.add(a.sourceEntry);
  const edgeIndices=graph.edges.map((e,i)=>[e,i]).filter(([e])=>e.target&&e.entry===l.entry).map(([,i])=>i);
  const rootIndices=graph.roots.map((r,i)=>[r,i]).filter(([r])=>r.entry===l.entry).map(([,i])=>i);
  const isRoot=!l.entry.startsWith('frontend/node_modules/.pnpm/');
  check(same(a.provenance,{category:isRoot?'IMPORTER':'CONTEXT',edgeIndices,rootIndices}),'ALIAS_SLOT_PROVENANCE');
  const targetFiles=fileGroups.get(a.targetNode);let longest='';
  for(const f of targetFiles){const suffix=a.destinationSuffix+'/'+f.packageSuffix;budgetPath(v.root.exact,suffix);if(suffix.length>longest.length)longest=suffix;}
  const maximum=(v.root.exact+'/'+longest).length;
  check(a.ingressPayloadPaths.count===targetFiles.length&&a.ingressPayloadPaths.maxUtf16===maximum&&a.ingressPayloadPaths.longest===longest,'INGRESS_PATH_CERTIFICATE');
  ingressKnownFilePaths+=targetFiles.length;ingressMax=Math.max(ingressMax,maximum);entries.push([a.destinationSuffix,'alias']);budgetPath(v.root.exact,a.destinationSuffix);
 }
 check(seenAliases.size===graph.links.length&&seenFiles.size===sourceFiles.length&&nodeIds.size===graph.nodes.length,'EXACT_SETS');
 for(const e of graph.edges.filter(e=>e.target))check(v.aliases.some(a=>a.sourceEntry===e.entry&&a.targetNode===e.target),'MISSING_PRESENT_ALIAS');
 for(const r of graph.roots)check(v.aliases.some(a=>a.sourceEntry===r.entry&&a.targetNode===r.node),'MISSING_IMPORTER_ALIAS');
 for(let i=0;i<v.uiInputs.length;i++){const input=v.uiInputs[i];check(same(input,{...ui.inputs[i],category:'UI_CONFIG_INPUT',status:'NOT_MATERIALIZED'}),'UI_SAVED_MAPPING');budgetPath(v.root.exact,input.destinationSuffix);entries.push([input.destinationSuffix,'file']);}
 check(same(v.copyOnlyDeltas,ui.copyOnlyDeltas),'UI_DELTA_CHANGED');certifyUIDeltas(v.copyOnlyDeltas);
 const namespaceObjects=registerNamespace(entries);
 const graphNegatives=graph.edges.map((e,i)=>[e,i]).filter(([e])=>!e.target);
 check(v.negativeWitnesses.length===graphNegatives.length,'NEGATIVE_SET');
 for(let i=0;i<v.negativeWitnesses.length;i++){const w=v.negativeWitnesses[i],[e,index]=graphNegatives[i];
  check(w.edgeIndex===index&&w.from===e.from&&w.slot===e.name&&same(w.preservedRecord,e),'NEGATIVE_WITNESS_SCOPE');
  const candidates=e.candidates.map(source=>{try{const translatedSuffix=m.translate(source);budgetPath(v.root.exact,translatedSuffix);return {source,translatedSuffix,status:'DECLARATIVE_PATH_ONLY'};}catch(err){return {source,status:'UNBOUND_NAMESPACE_UNKNOWN',reason:err.message};}});
  check(same(w.prospectiveCandidates,candidates),'NEGATIVE_TRANSLATION_STATUS');
 }
 check(same(v.snapshotSkips.observed,binding.skipped.filter(s=>s.observedAbsent===true))&&same(v.snapshotSkips.unknown,binding.skipped.filter(s=>s.observedAbsent===false)),'UNKNOWN_RECLASSIFICATION');
 const histogram={};for(const f of sourceFiles)histogram[f.nlink]=(histogram[f.nlink]||0)+1;
 check(same(v.totals.nlinkHistogram,histogram),'NLINK_HISTOGRAM');
 const sums={physical:v.physical.length,contexts:m.contexts.size,aliases:v.aliases.length,
 contextAliases:v.aliases.filter(a=>a.provenance.category==='CONTEXT').length,importerAliases:v.aliases.filter(a=>a.provenance.category==='IMPORTER').length,
 files:v.files.length,bytes:v.files.reduce((s,f)=>s+f.source.size,0),uiFiles:v.uiInputs.length,uiBytes:v.uiInputs.reduce((s,i)=>s+i.size,0),positiveBindings:binding.checks.length,
 graphNegatives:graphNegatives.length,snapshotObservedAbsences:56,snapshotUnknowns:1,namespaceObjects,ingressKnownFilePaths};
 for(const[k,count]of Object.entries(sums))check(v.totals[k]===count,'SUMMARY:'+k);
 check(v.enforcement.remainingFixtureByteAllowance===CAPS.bytes-sums.bytes-sums.uiBytes,'AGGREGATE_BYTE_ALLOWANCE');
 const c=new Map(v.categories.map(c=>[c.category,c]));check(c.size===11,'CATEGORY_UNIQUE');
 check(c.get('PHYSICAL_PAYLOAD').maxUtf16===Math.max(...v.files.map(f=>(v.root.exact+'/'+f.destinationSuffix).length)),'PHYSICAL_MAX');
 check(c.get('ALIAS_ENTRY').maxUtf16===Math.max(...v.aliases.map(a=>(v.root.exact+'/'+a.destinationSuffix).length)),'ALIAS_ENTRY_MAX');
 check(c.get('ALIAS_INGRESS_PAYLOAD').maxUtf16===ingressMax,'INGRESS_MAX');
 check(c.get('UI_CONFIG_INPUT').maxUtf16===Math.max(...v.uiInputs.map(i=>(v.root.exact+'/'+i.destinationSuffix).length)),'UI_MAX');
 certifyGeneratedCategories(v.root.exact,v.categories);
 check(c.get('NATIVE_PAYLOAD').count===v.files.filter(f=>f.category==='NATIVE_PAYLOAD').length,'NATIVE_SAVED_COUNT');
 check(new Set(v.blockers.map(b=>b.code)).size===10,'BLOCKER_SET');
 check(sums.files+sums.uiFiles<=CAPS.files&&sums.bytes+sums.uiBytes<=CAPS.bytes,'AGGREGATE_BUDGET');
 check(performance.now()-start<=CAPS.generatorMs,'VERIFY_DEADLINE');return sums;
}
const originalEvidenceManifest=json(base+'evidence-manifest.json');
const allowedPins=new Set([
 ...originalEvidenceManifest.entries.map(e=>{relative(e.file);check(!e.file.includes('/'),'MANIFEST_LEAF');return base+e.file;}),base+'evidence-manifest.json',own.replaceAll('\\','/')+'/ui-inputs.json',
 repo+'/.orchestration/reports/ARCH-DESKTOP-PROOF-ISOLATION-001-02.md',repo+'/.orchestration/handoffs/ARCH-DESKTOP-PROOF-ISOLATION-001-02.md',
 repo+'/.orchestration/reports/REVIEW-DESKTOP-PROOF-ISOLATION-001-08.md',repo+'/.orchestration/handoffs/REVIEW-DESKTOP-PROOF-ISOLATION-001-08.md',
 repo+'/.orchestration/reports/REVIEW-DESKTOP-DEPENDENCY-COPY-001-08-r2.md',repo+'/.orchestration/handoffs/REVIEW-DESKTOP-DEPENDENCY-COPY-001-08-r2.md',repo+'/docs/architecture/desktop-local-contract-r3.md']);
const seenPins=new Set();
for(const p of manifest.inputPins){const spelling=p.path.replaceAll('\\','/');check(allowedPins.has(spelling)&&!seenPins.has(spelling),'INPUT_PIN_SCOPE');seenPins.add(spelling);const b=read(p.path);check(b.length===p.size&&hash(b)===p.sha256,'PRESERVED_INPUT_PIN');}
check(seenPins.size===allowedPins.size,'INPUT_PIN_SET');
const totals=certify(manifest),cases=[];
function rejectCase(name,fn,expected){let actual=null;try{fn();}catch(err){actual=err.message;}
 check(actual&&(!expected||actual.includes(expected)),'REJECTION_CASE_FAILED:'+name);cases.push({name,expected:expected||'REJECT',actual,result:'PASS_REJECTED_IN_MEMORY'});}
function mutated(name,change){const copy=structuredClone(manifest);change(copy);rejectCase(name,()=>certify(copy));}
rejectCase('uuid placeholder',()=>rootArgument(manifest.root.exact.replace(/11111111-1111-4111-8111-111111111111$/,'<uuid>')),'UUID36_V4');
rejectCase('component escape',()=>relative('x/../payload'),'COMPONENT_CONTAINMENT');
rejectCase('ADS',()=>relative('x/file:stream'),'ADS_OR_INVALID_COMPONENT');
rejectCase('reserved extension',()=>relative('x/CON.txt'),'RESERVED_COMPONENT');
rejectCase('superscript device',()=>relative('x/COM¹.log'),'RESERVED_COMPONENT');
rejectCase('trailing dot',()=>relative('x/file.'),'TRAILING_DOT_SPACE');
rejectCase('unpaired surrogate',()=>relative('x/\ud800'),'PATH_STRING_OR_SURROGATE');
rejectCase('nonASCII Windows-case unknown',()=>relative('x/é.js'),'NON_ASCII_WINDOWS_CASE_UNQUALIFIED');
rejectCase('package prefix lookalike',()=>below('foo/package-extra/a','foo/package'),'STRICT_COMPONENT_PREFIX');
rejectCase('case collision',()=>registerNamespace([['x/A.js','file'],['x/a.js','file']]),'CASE_OR_OBJECT_COLLISION');
rejectCase('file ancestor collision',()=>registerNamespace([['x/assets','file'],['x/assets/icon','file']]),'CASE_OR_OBJECT_COLLISION');
rejectCase('alias descendant physical write',()=>registerNamespace([['x/pkg','alias'],['x/pkg/a.js','file']]),'CASE_OR_OBJECT_COLLISION');
rejectCase('unknown virtual context',()=>m.translate('frontend/node_modules/.pnpm/not-recorded/node_modules/a'),'UNBOUND_CONTEXT');
rejectCase('unaccounted importer is UNKNOWN',()=>m.translate('frontend/node_modules/no-provider'),'UNACCOUNTED_IMPORTER_NAMESPACE');
rejectCase('absolute ingress cap',()=>budgetPath(manifest.root.exact,'x/'.repeat(12)+'a'.repeat(150)),'PATH_CAP');
rejectCase('JSON duplicate key',()=>parseSavedJSON('{"x":1,"x":2}'),'JSON_DUPLICATE_KEY');
mutated('forged execution GO',v=>{v.executionGo=true;});
mutated('wrong same-byte source identity',v=>{v.files[0].source.ino='1';});
mutated('normalized source nlink2',v=>{v.files[0].source.nlink='2';});
mutated('missing alias is not absence',v=>{v.aliases.pop();});
mutated('alias wrong provider',v=>{v.aliases[0].targetNode='n008';});
mutated('unknown skip promoted to absence',v=>{v.snapshotSkips.unknown[0].observedAbsent=true;});
mutated('wrong summary',v=>{v.totals.bytes++;});
rejectCase('source case ambiguity despite compact IDs',()=>mapping([{id:'n200',name:'a',virtualInstance:'Ctx',source:'frontend/node_modules/.pnpm/Ctx/node_modules/a'},
 {id:'n199',name:'a',virtualInstance:'ctx',source:'frontend/node_modules/.pnpm/ctx/node_modules/a'}]),'SOURCE_CASE_AMBIGUITY');
const duplicateChecks=structuredClone(binding);duplicateChecks.checks[1]=structuredClone(duplicateChecks.checks[0]);
rejectCase('duplicate positive binding drops another edge',()=>certifyGraph(graph,duplicateChecks),'CHECK_EDGE_BIJECTION');
const wrongConsumer=structuredClone(graph);wrongConsumer.edges[0].from='n001';
rejectCase('consumer changed with original slot',()=>certifyGraph(wrongConsumer,binding),'CONSUMER_FIRST_CANDIDATE');
const wrongNegative=structuredClone(graph);wrongNegative.edges.find(e=>e.target===null).target=false;
rejectCase('false target is not observed null negative',()=>certifyGraph(wrongNegative,binding),'POSITIVE_EXACT_SHAPE');
const badSkips=structuredClone(binding);badSkips.skipped[0].observedAbsent='true';
rejectCase('nonboolean skip cannot disappear from partition',()=>certifyGraph(graph,badSkips),'SKIP_EXACT_PARTITION');
const duplicateDeltas=structuredClone(ui.copyOnlyDeltas);duplicateDeltas[1]=structuredClone(duplicateDeltas[0]);
rejectCase('duplicate delta target',()=>certifyUIDeltas(duplicateDeltas),'DELTA_TARGET_BIJECTION');
const overwritePayloadDelta=structuredClone(ui.copyOnlyDeltas);overwritePayloadDelta.find(d=>d.file==='tsconfig.json').set['compilerOptions.tsBuildInfoFile']='./app/page.tsx';
rejectCase('cache delta overwrites UI',()=>certifyUIDeltas(overwritePayloadDelta),'DELTA_CACHE_CATEGORY');
const synthetic=mapping([{id:'n200',name:'a',virtualInstance:'v',source:'frontend/node_modules/.pnpm/v/node_modules/a'},
 {id:'n199',name:'b',virtualInstance:'v',source:'frontend/node_modules/.pnpm/v/node_modules/b'}]);
check(synthetic.contexts.get('v')==='n199'&&synthetic.canonical.get('n200')!==synthetic.canonical.get('n199'),'MULTIPACKAGE_CONTEXT');
cases.push({name:'synthetic shared context multiple package roots',result:'PASS_SYNTHETIC_ONLY_NOT_SAVED_OBSERVATION'});
const shared=['n000','n001','n002'].map(from=>graph.edges.find(e=>e.from===from&&e.name==='@testing-library/dom').target);
check(shared.every(n=>n==='n013')&&new Set(shared.map(n=>m.canonical.get(n))).size===1,'SHARED_N013');
for(const[a,b]of [['n014','n067'],['n047','n100'],['n040','n080']])check(m.canonical.get(a)!==m.canonical.get(b),'DISTINCT_INSTANCES');

// Fresh r2 bounded finding003 cases. No generated files or branches are created.
const newGeneratedCases=[];
for(const declaration of generatedDeclarations(manifest.root.exact)){
  shape(declaration,schema.properties.categories.items);certifyGeneratedCategories(manifest.root.exact,generatedDeclarations(manifest.root.exact));
  const record={name:'normal generated prefix '+declaration.category,result:'PASS_NORMAL_DECLARATION',prefix:declaration.prefix,
    absoluteUtf16:budgetPath(manifest.root.exact,declaration.prefix),allowance:declaration.maxAdditionalSuffixUtf16};
  cases.push(record);newGeneratedCases.push(record);
}
function generatedCase(name,mutate,semanticExpected){
  const categories=structuredClone(manifest.categories);const temp=categories.find(c=>c.category==='TEMP');mutate(temp,categories);
  const before=cases.length;rejectCase(name+' semantic',()=>certifyGeneratedCategories(manifest.root.exact,categories),semanticExpected);newGeneratedCases.push(cases[before]);
  const schemaBefore=cases.length;rejectCase(name+' schema',()=>{for(const c of categories)shape(c,schema.properties.categories.items);},'SCHEMA_ONEOF:');newGeneratedCases.push(cases[schemaBefore]);
}
generatedCase('missing prefix',c=>{delete c.prefix;},'GENERATED_REQUIRED_FIELDS');
generatedCase('missing residual',c=>{delete c.maxAdditionalSuffixUtf16;},'GENERATED_REQUIRED_FIELDS');
generatedCase('drift prefix',c=>{c.prefix='.proof-temp2';c.maxAdditionalSuffixUtf16=CAPS.path-manifest.root.exact.length-c.prefix.length-2;},'GENERATED_EXACT_PREFIX');
generatedCase('review TEMP200 residual -42',c=>{c.prefix='x'.repeat(200);c.maxAdditionalSuffixUtf16=-42;},'PATH_CAP');
generatedCase('deep25 prefix',c=>{c.prefix=Array(25).fill('x').join('/');c.maxAdditionalSuffixUtf16=CAPS.path-manifest.root.exact.length-c.prefix.length-2;},'DEPTH_CAP');
generatedCase('negative residual',c=>{c.maxAdditionalSuffixUtf16=-1;},'GENERATED_ALLOWANCE_SAFE_NONNEGATIVE');
generatedCase('fractional residual',c=>{c.maxAdditionalSuffixUtf16=0.5;},'GENERATED_ALLOWANCE_SAFE_NONNEGATIVE');
generatedCase('string residual',c=>{c.maxAdditionalSuffixUtf16='147';},'GENERATED_ALLOWANCE_SAFE_NONNEGATIVE');
generatedCase('boolean residual',c=>{c.maxAdditionalSuffixUtf16=true;},'GENERATED_ALLOWANCE_SAFE_NONNEGATIVE');
generatedCase('null residual',c=>{c.maxAdditionalSuffixUtf16=null;},'GENERATED_ALLOWANCE_SAFE_NONNEGATIVE');
generatedCase('Infinity residual',c=>{c.maxAdditionalSuffixUtf16=Infinity;},'GENERATED_ALLOWANCE_SAFE_NONNEGATIVE');
generatedCase('NaN residual',c=>{c.maxAdditionalSuffixUtf16=NaN;},'GENERATED_ALLOWANCE_SAFE_NONNEGATIVE');
generatedCase('unsafe integer residual',c=>{c.maxAdditionalSuffixUtf16=Number.MAX_SAFE_INTEGER+1;},'GENERATED_ALLOWANCE_SAFE_NONNEGATIVE');
generatedCase('wrong finite residual formula',c=>{c.maxAdditionalSuffixUtf16=146;},'GENERATED_EXACT_RESIDUAL');
generatedCase('other allowed category prefix',c=>{c.prefix='.next';c.maxAdditionalSuffixUtf16=153;},'GENERATED_EXACT_PREFIX');
generatedCase('oversized residual declaration',c=>{c.maxAdditionalSuffixUtf16=241;},'GENERATED_ALLOWANCE_SAFE_NONNEGATIVE');
generatedCase('invalid prefix type',c=>{c.prefix=200;},'PATH_SPELLING');
generatedCase('missing certificate',c=>{delete c.certificate;},'GENERATED_ENUMERATION_STAYS_UNKNOWN');
for(const [name,mutate,expected] of [
 ['review TEMP200/-42 full manifest',v=>{const c=v.categories.find(c=>c.category==='TEMP');c.prefix='x'.repeat(200);c.maxAdditionalSuffixUtf16=-42;},'SCHEMA_ONEOF:'],
 ['generated category missing full manifest',v=>{v.categories=v.categories.filter(c=>c.category!=='TEMP');},'SCHEMA_ARRAY_MIN:'],
 ['generated category duplicate full manifest',v=>{const c=v.categories.find(c=>c.category==='LOG');c.category='TEMP';c.prefix='.proof-temp';c.maxAdditionalSuffixUtf16=147;},'CATEGORY_UNIQUE']
]){const copy={...manifest,categories:structuredClone(manifest.categories)};mutate(copy);const before=cases.length;rejectCase(name,()=>certify(copy),expected);newGeneratedCases.push(cases[before]);}
const reviewCounterexample={prefixUnits:200,declaredAbsoluteUnits:80+1+200,pathCap:240,residual:240-80-200-2,
  result:'REJECTED_BY_SCHEMA_AND_SEMANTIC_AND_FULL_MANIFEST',generatedFiles:'NOT_ENUMERATED_UNKNOWN'};

const result={status:'PASS_STATIC_ONLY',manifestSha256:hash(read(own+'/manifest.json')),schemaSha256:hash(read(own+'/schema.json')),
 counts:totals,cases,caseSummary:{total:cases.length,rejected:cases.filter(c=>c.result==='PASS_REJECTED_IN_MEMORY').length,normalDeclarations:cases.filter(c=>c.result==='PASS_NORMAL_DECLARATION').length,syntheticAccepted:cases.filter(c=>c.result==='PASS_SYNTHETIC_ONLY_NOT_SAVED_OBSERVATION').length},r2Finding003:{normalCases:6,newCases:newGeneratedCases,newRejected:newGeneratedCases.filter(c=>c.result==='PASS_REJECTED_IN_MEMORY').length,reviewCounterexample,findingClosure:"PENDING_INDEPENDENT_REVIEW",generatedFileWhitelist:"UNKNOWN"},sourceAndInputPins:'PRESERVED_SAVED_BYTES_ONLY',schemaValidation:'Built-in-only interpreter of the schema keywords used here, including oneOf and maxLength; no external validator or package imported',
 runtime:'NOT_RUN',materialization:'NOT_RUN',independentReview:'PENDING',executionGo:false,elapsedMs:Math.ceil(performance.now()-start)};
const output=JSON.stringify(result,null,2)+'\n';check(Buffer.byteLength(output)<=CAPS.outputBytes&&performance.now()-start<=CAPS.generatorMs,'VALIDATION_PUBLICATION_BUDGET');
fs.writeFileSync(own+'/validation.json',output,{flag:'wx'});check(performance.now()-start<=CAPS.generatorMs,'VALIDATION_POSTWRITE_DEADLINE');
process.stdout.write(JSON.stringify({status:result.status,counts:totals,caseSummary:result.caseSummary,finding003:{normal:6,rejected:result.r2Finding003.newRejected},elapsedMs:result.elapsedMs})+'\n');

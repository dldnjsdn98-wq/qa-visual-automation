// NEW r2 source derivation and saved-artifact integrity only; no old writer execution.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';
const repo='C:/Dev/qa-visual-automation';
const own=path.dirname(fileURLToPath(import.meta.url));
const expectedOwn=repo+'/.orchestration/reports/PREP-DESKTOP-ISOLATION-MANIFEST-001-04-r2';
if(own.replaceAll('\\','/')!==expectedOwn)throw Error('R2_OUTPUT_ROOT_BINDING');
const old=repo+'/.orchestration/reports/PREP-DESKTOP-ISOLATION-MANIFEST-001-04';
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
let totalRead=0;const cache=new Map(),pins=[];
function readPinned(file,expected,size){
 if(cache.has(file)){if(cache.get(file).sha256!==expected)throw Error('PIN_CONFLICT');return cache.get(file).bytes;}
 const leaf=fs.lstatSync(file);if(!leaf.isFile()||leaf.isSymbolicLink()||leaf.size>67108864-totalRead)throw Error('PREP_INPUT_LIMIT');
 const fd=fs.openSync(file,'r');let bytes;
 try{const before=fs.fstatSync(fd);if(before.size>67108864-totalRead)throw Error('PREP_READ_CAP');const buffer=Buffer.alloc(before.size+1);let offset=0;
  while(offset<buffer.length){const n=fs.readSync(fd,buffer,offset,buffer.length-offset,null);if(!n)break;offset+=n;}
  const after=fs.fstatSync(fd);if(offset!==before.size||before.size!==after.size||before.ino!==after.ino||before.dev!==after.dev)throw Error('PREP_READ_CHANGED');bytes=buffer.subarray(0,offset);
 }finally{fs.closeSync(fd);}
 totalRead+=bytes.length;if(hash(bytes)!==expected||(size!==undefined&&bytes.length!==size))throw Error('PIN_SIZE_HASH:'+file);
 cache.set(file,{bytes,sha256:expected});pins.push({path:file,size:bytes.length,sha256:expected});return bytes;
}
const authorityPath=repo+'/.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-rework-r2-01.md';
const authoritySha='4bc92bf1507d2fa2781a2288b374130436634ce94b37b868bd56cb766d6d2d02';
readPinned(authorityPath,authoritySha);
const reviewPath=repo+'/.orchestration/reports/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08.md';
readPinned(reviewPath,'44ce670ef9db5f61221d1f7704d3e2a3746b01dd4d677ab81a4eb841cabb7478');
readPinned(repo+'/.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08.md','2bf273ec616bed1b70da16737a6022902a693f93e3c49b121d7bd2415ad29db2');
readPinned(repo+'/.orchestration/reports/PREP-DESKTOP-ISOLATION-MANIFEST-001-04.md','6eb7944c97957ac73b965bb9b20e6914947e0806c50ee904325b8eb75a0db24f');
readPinned(repo+'/.orchestration/handoffs/PREP-DESKTOP-ISOLATION-MANIFEST-001-04.md','a5d248c95ac38c48b024bfb6b0f34c94ca69aa9a216ae17ee116e7d8c3decea8');
const index=JSON.parse(readPinned(old+'/package-index.json','42b97a5ebb72ce936b8123af3d73a07cc5845783b034583ad61ad730985d34c2'));
if(index.entries.length!==26||index.inputPins.length!==25)throw Error('OLD_PACKAGE_COUNTS');
for(const entry of index.entries){if(!/^[A-Za-z0-9_.-]+$/.test(entry.file))throw Error('OLD_LEAF');readPinned(old+'/'+entry.file,entry.sha256,entry.size);}
for(const pin of index.inputPins)readPinned(pin.path,pin.sha256,pin.size);
const source=name=>cache.get(old+'/'+name).bytes.toString('utf8');
const anchors=[];
function replaceOne(text,before,after,file,label){if(text.split(before).length!==2)throw Error('ANCHOR_NOT_UNIQUE:'+file+':'+label);anchors.push({file,label,before,after});return text.replace(before,after);}
const write=(name,bytes)=>{if(!/^[A-Za-z0-9_.-]+$/.test(name))throw Error('OWN_LEAF');fs.writeFileSync(own+'/'+name,bytes,{flag:'wx'});};
const helper=`
// R2 finding003: declared prefixes are known; generated file enumeration remains UNKNOWN.
export const GENERATED_PREFIXES=Object.freeze({
  GENERATED_OUTPUT:'.next', EXPORT_OUTPUT:'out', CACHE:'.proof-cache',
  TEMP:'.proof-temp', JOURNAL:'.proof-journal', LOG:'.proof-log'
});
export function certifyGeneratedCategories(root,categories) {
  rootArgument(root);
  const declarations=categories.filter(c=>Object.hasOwn(GENERATED_PREFIXES,c.category));
  requireThat(declarations.length===6&&new Set(declarations.map(c=>c.category)).size===6,'GENERATED_EXACT_SIX');
  for(const category of declarations){
    requireThat(Object.hasOwn(category,'prefix')&&Object.hasOwn(category,'maxAdditionalSuffixUtf16'),'GENERATED_REQUIRED_FIELDS');
    budgetPath(root,category.prefix); // Absolute UTF-16 and D-relative depth admission before exact-map comparison.
    requireThat(category.prefix===GENERATED_PREFIXES[category.category],'GENERATED_EXACT_PREFIX');
    const allowance=category.maxAdditionalSuffixUtf16;
    requireThat(Number.isSafeInteger(allowance)&&allowance>=0&&allowance<=CAPS.path,'GENERATED_ALLOWANCE_SAFE_NONNEGATIVE');
    requireThat(allowance===CAPS.path-root.length-category.prefix.length-2,'GENERATED_EXACT_RESIDUAL');
    requireThat(category.certificate==='UNKNOWN_NOT_ENUMERATED','GENERATED_ENUMERATION_STAYS_UNKNOWN');
  }
  return declarations;
}
export function generatedDeclarations(root) {
  const categories=Object.entries(GENERATED_PREFIXES).map(([category,prefix])=>({category,prefix,
    maxAdditionalSuffixUtf16:CAPS.path-root.length-prefix.length-2,certificate:'UNKNOWN_NOT_ENUMERATED',
    policy:'Future exact generated-file whitelist and immutable-namespace separation required; no prefix grants arbitrary reads/writes'}));
  certifyGeneratedCategories(root,categories);return categories;
}
`;
write('model.mjs',source('model.mjs')+helper);
anchors.push({file:'model.mjs',label:'new generated category helper',before:'No generated-prefix helper in old model; existing budgetPath preserved.',after:helper});
write('io.mjs',source('io.mjs'));
write('ui-inputs.json',cache.get(old+'/ui-inputs.json').bytes);
write('constraints.json',cache.get(old+'/constraints.json').bytes); // Pinned historical constraints, no03 r2 input.
let generate=source('generate.mjs');
generate=replaceOne(generate,'certifyUIDeltas,registerNamespace','certifyUIDeltas,generatedDeclarations,registerNamespace','generate.mjs','import helper');
generate=replaceOne(generate,"check(process.argv.length===6 && process.argv[2]==='--root' && process.argv[4]==='--ui-sha256','CLI_ARGUMENTS');",
 `check(process.argv.length===8 && process.argv[2]==='--root' && process.argv[4]==='--ui-sha256' && process.argv[6]==='--output-root','CLI_ARGUMENTS');
check(own.replaceAll('\\\\','/')==='${expectedOwn}' && process.argv[7]===own.replaceAll('\\\\','/'),'R2_OUTPUT_ROOT_BINDING');`,
 'generate.mjs','new output binding');
const oldGenerated="...[['GENERATED_OUTPUT','.next'],['EXPORT_OUTPUT','out'],['CACHE','.proof-cache'],['TEMP','.proof-temp'],['JOURNAL','.proof-journal'],['LOG','.proof-log']].map(([category,prefix])=>({category,prefix,maxAdditionalSuffixUtf16:CAPS.path-root.length-prefix.length-2,certificate:'UNKNOWN_NOT_ENUMERATED',policy:'Future exact generated-file whitelist and immutable-namespace separation required; no prefix grants arbitrary reads/writes'}))";
generate=replaceOne(generate,oldGenerated,'...generatedDeclarations(root)','generate.mjs','exact generated map and budget admission');
write('generate.mjs',generate);
const schema=JSON.parse(source('schema.json')),baseCategory=schema.properties.categories.items;
const map={GENERATED_OUTPUT:'.next',EXPORT_OUTPUT:'out',CACHE:'.proof-cache',TEMP:'.proof-temp',JOURNAL:'.proof-journal',LOG:'.proof-log'};
const ordinary=structuredClone(baseCategory);
ordinary.properties.category.enum=ordinary.properties.category.enum.filter(c=>!Object.hasOwn(map,c));
schema.properties.categories.items={oneOf:[ordinary,...Object.entries(map).map(([category,prefix])=>{
 const branch=structuredClone(baseCategory),allowance=240-80-prefix.length-2;
 branch.required.push('prefix','maxAdditionalSuffixUtf16');branch.properties.category={const:category};
 branch.properties.prefix={type:'string',const:prefix,maxLength:prefix.length};
 branch.properties.maxAdditionalSuffixUtf16={type:'integer',minimum:0,maximum:158,const:allowance};
 branch.properties.certificate={const:'UNKNOWN_NOT_ENUMERATED'};return branch;
})]};
schema.$id='urn:qa-visual:prep-isolation-manifest:04:r2:003';
anchors.push({file:'schema.json',label:'category schema oneOf',before:baseCategory,after:schema.properties.categories.items});
write('schema.json',JSON.stringify(schema,null,2)+'\n');
let validator=source('validate.mjs');
validator=replaceOne(validator,'certifyUIDeltas,registerNamespace','certifyUIDeltas,GENERATED_PREFIXES,generatedDeclarations,certifyGeneratedCategories,registerNamespace','validate.mjs','import helper');
validator=replaceOne(validator,"const start=performance.now(),own=path.dirname(fileURLToPath(import.meta.url));",
 `const start=performance.now(),own=path.dirname(fileURLToPath(import.meta.url));
check(process.argv.length===4 && process.argv[2]==='--output-root' && own.replaceAll('\\\\','/')==='${expectedOwn}' && process.argv[3]===own.replaceAll('\\\\','/'),'R2_OUTPUT_ROOT_BINDING');`,
 'validate.mjs','new output binding');
validator=replaceOne(validator," if(s.$ref){check(s.$ref.startsWith('#/$defs/'),'SCHEMA_REF');return shape(value,schema.$defs[s.$ref.slice(8)],label);}",
 ` if(s.$ref){check(s.$ref.startsWith('#/$defs/'),'SCHEMA_REF');return shape(value,schema.$defs[s.$ref.slice(8)],label);}
 if(s.oneOf){let matches=0;for(const branch of s.oneOf){try{shape(value,branch,label);matches++;}catch{}}check(matches===1,'SCHEMA_ONEOF:'+label);}
 if(typeof value==='string'&&'maxLength'in s)check([...value].length<=s.maxLength,'SCHEMA_STRING_MAX:'+label);`,
 'validate.mjs','execute new schema keywords');
const oldValidator=" for(const name of ['GENERATED_OUTPUT','EXPORT_OUTPUT','CACHE','TEMP','JOURNAL','LOG']){const category=c.get(name);relative(category.prefix);check(category.maxAdditionalSuffixUtf16===CAPS.path-v.root.exact.length-category.prefix.length-2&&category.certificate==='UNKNOWN_NOT_ENUMERATED','GENERATED_UNKNOWN_CAP');}";
validator=replaceOne(validator,oldValidator,' certifyGeneratedCategories(v.root.exact,v.categories);','validate.mjs','absolute exact prefix and safe residual');
const caseCode=`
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
  const schemaBefore=cases.length;rejectCase(name+' schema',()=>{for(const c of categories)shape(c,schema.properties.categories.items);});newGeneratedCases.push(cases[schemaBefore]);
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
for(const [name,mutate] of [
 ['review TEMP200/-42 full manifest',v=>{const c=v.categories.find(c=>c.category==='TEMP');c.prefix='x'.repeat(200);c.maxAdditionalSuffixUtf16=-42;}],
 ['generated category missing full manifest',v=>{v.categories=v.categories.filter(c=>c.category!=='TEMP');}],
 ['generated category duplicate full manifest',v=>{v.categories.find(c=>c.category==='LOG').category='TEMP';}]
]){const before=cases.length;mutated(name,mutate);newGeneratedCases.push(cases[before]);}
const reviewCounterexample={prefixUnits:200,declaredAbsoluteUnits:80+1+200,pathCap:240,residual:240-80-200-2,
  result:'REJECTED_BY_SCHEMA_AND_SEMANTIC_AND_FULL_MANIFEST',generatedFiles:'NOT_ENUMERATED_UNKNOWN'};
`;
validator=replaceOne(validator,"const result={status:'PASS_STATIC_ONLY'",caseCode+"\nconst result={status:'PASS_STATIC_ONLY'",'validate.mjs','fresh003 cases');
validator=replaceOne(validator,' counts:totals,cases,sourceAndInputPins:',
 ' counts:totals,cases,r2Finding003:{normalCases:6,newCases:newGeneratedCases,reviewCounterexample,findingClosure:"PENDING_INDEPENDENT_REVIEW",generatedFileWhitelist:"UNKNOWN"},sourceAndInputPins:',
 'validate.mjs','finding003 case ledger');
write('validate.mjs',validator);
write('anchors.json',JSON.stringify({status:'NOT_MATERIALIZED',finding:'R08-ISOLATION-PREP-003',oldRoot:old,newRoot:expectedOwn,anchors},null,2)+'\n');
write('preservation.json',JSON.stringify({status:'PASS_SAVED_ARTIFACT_INTEGRITY_ONLY',oldLeafCount:26,oldInputCount:25,
 oldLeafBytes:index.totalBytes,oldIndexSha256:'42b97a5ebb72ce936b8123af3d73a07cc5845783b034583ad61ad730985d34c2',
 oldRoot:old,oldEntries:index.entries,oldInputPins:index.inputPins,readPins:pins,totalReadBytes:totalRead,
 sourceLiveState:'NOT_RESCANNED',oldWriters:'NOT_RUN',uiResnapshot:'NOT_RUN',old03Outcome:'HISTORICAL_PINNED_REFERENCE_ONLY'},null,2)+'\n');
write('r2-authority.json',JSON.stringify({status:'NOT_MATERIALIZED',task:'PREP-DESKTOP-ISOLATION-MANIFEST-001',finding:'R08-ISOLATION-PREP-003',
 authority:{path:authorityPath,sha256:authoritySha},review:{path:reviewPath,sha256:'44ce670ef9db5f61221d1f7704d3e2a3746b01dd4d677ab81a4eb841cabb7478'},
 outputRoot:expectedOwn,difficulty:'medium',requested:'gpt-6.1-sol/medium',actual:'unverified',closure:'PENDING_INDEPENDENT_REVIEW',executionGo:false},null,2)+'\n');
process.stdout.write(JSON.stringify({status:'NEW_R2_SOURCE_PREPARED',oldLeafCount:26,oldInputCount:25,totalReadBytes:totalRead,outputRoot:expectedOwn})+'\n');

// Saved records and OWN artifact publication only; never visits prospective D.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {readBounded} from './io.mjs';
import {parseSavedJSON,requireThat as check,CAPS,relative} from './model.mjs';
const repo='C:/Dev/qa-visual-automation',own=path.dirname(fileURLToPath(import.meta.url));
const base=repo+'/.orchestration/reports/PLAN-DESKTOP-DEPENDENCY-COPY-001-04/';
const digest=b=>crypto.createHash('sha256').update(b).digest('hex');
const graphBytes=readBounded(base+'graph.json',CAPS.inputBytes);
check(digest(graphBytes)==='12f2941ced2d561c57bf8c8c2c770a71d76c4345b54d3b72268128ea1361d543','SAVED_GRAPH_PIN');
const graph=parseSavedJSON(graphBytes.toString('utf8'));
const manifestBytes=readBounded(own+'/manifest.json',CAPS.inputBytes),manifest=parseSavedJSON(manifestBytes.toString('utf8'));
const validation=parseSavedJSON(readBounded(own+'/validation.json',1048576).toString('utf8'));
check(validation.status==='PASS_STATIC_ONLY'&&validation.manifestSha256===digest(manifestBytes),'PUBLICATION_VALIDATION');
const selected=graph.controls.filter(c=>['frontend/node_modules/.pnpm/lock.yaml','frontend/node_modules/.modules.yaml'].includes(c.path));
check(selected.length===2,'PROOF_CONTROL_SELECTION');
const excludedWrappers=graph.controls.filter(c=>c.path.startsWith('frontend/node_modules/.bin/'));
check(excludedWrappers.length===9,'EXCLUDED_WRAPPER_COUNT');
const futureEntrypoints=['node_modules/.pnpm/n010/node_modules/typescript/bin/tsc','node_modules/.pnpm/n007/node_modules/next/dist/bin/next'];
check(futureEntrypoints.every(s=>manifest.files.some(f=>f.destinationSuffix===s)),'DECLARATIVE_CLI_FILE_SET');
const authority=repo+'/.orchestration/handoffs/PM-desktop-isolation-preparation-disposition-20261001-01.md';
const authorityBytes=readBounded(authority,1048576),authorityHash=digest(authorityBytes);
check(authorityHash==='bb3794d1f69750c5963e5ec90a9cc229e66dcb3c6c9427f6906d5a299c1e5d74','PM_AUTHORITY_PIN');
const capabilityPins=[
 {path:repo+'/.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03.md',sha256:'02101fce1ac2ac92e32048c27e800c375d8fef8dc65a71fb58384d88d6e469dd'},
 {path:repo+'/.orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03.md',sha256:'6cde04a5070e2f76dbc9166e1b04277cb5352b49bd150ff27c89f818ae30b31a'}];
for(const p of capabilityPins)check(digest(readBounded(p.path,1048576))===p.sha256,'CAPABILITY_OWNER_DOC_PIN');
const constraints={status:'NOT_MATERIALIZED',executionGo:false,
 proofOnlyIdentity:{controls:selected,attribution:'Historical graph.controls; NOT newly read live lock/metadata; not release policy'},
 excludedWrappers:excludedWrappers.map(c=>({source:c.path,size:c.size,sha256:c.sha256,disposition:'EXCLUDED_FROM_COPY_AND_EXECUTION',reason:'Absolute source NODE_PATH / inherited source tooling'})),
 exclusions:['.env*','original .bin','global storeDir','.ignored','private-hoist .pnpm/node_modules not in accounted namespace','.vite*','source generated types/build caches','profiles/userdata','outside-root computed lookups'],
 futureEntrypoints:{canonicalCopiedCliSuffixes:futureEntrypoints,status:'PROPOSED_NOT_RUN',
 hostNode:{path:'C:/Program Files/nodejs/node.exe',sha256:'3602f2bb1a10f2cbab4c36886218a33c1ab3db87290e73b033c46c77147d0237',attribution:'Hash read in this turn; host used solely for own static JSON/syntax tools; not a copied dependency'},
 requiredEnvironment:'No NODE_PATH/NODE_OPTIONS loader/preload/global injections; immutable payload/alias ancestry; reviewed task-only caches/temp; real child confinement/no-egress and limited host/OS exceptions required',
 resolverFlags:'No preserve-symlinks/preserve-symlinks-main or unreviewed resolver changes'},
 authority:{path:authority,sha256:authorityHash},
 generatedBranches:'Prospective .next/out/.proof-cache/.proof-temp/.proof-journal/.proof-log declarations grant no writes; exact generated whitelist/quota enforcement pending',
 materializationFailurePolicy:'INCOMPLETE; retain journal/root, stop admission, positively close handles/children; no overwrite/resume/cleanup/version/install/permission fallback',
 staticFailurePolicy:'Nonzero exit and retained OWN command log; no READY on any failed validation/publication; create-new artifacts only, no automatic retry/cleanup',
 capabilityOwnerOutcome:{pins:capabilityPins,verdict:'NO_ADMISSIBLE_ROUTE_FOR_CURRENT_COMPLETE_CLONE_ALIAS_ROUTE',reason:'172 individual guards exceed32; root guard is nonrecursive; no qualified child read/write confinement',attribution:'Backend03 submitted owner outcome and PM message; docs pinned here; independent review PENDING; not universal Windows impossibility or04 independent capability test'},
 limitations:['Ordinary saved/UI pathname reads are not Windows stable-handle/reparse/ACL proof','UI snapshot producer initial advisory pre-stat read cap, not a race-proof hard limit; executed source preserved','Algebraic shared targets are not runtime cache identities','03 code/evidence directory not read or modified; report/handoff pinned only','60s monotonic checks are cooperative checkpoints, not preemptive synchronous-I/O timeout; serialized byte cap is not peak-memory proof'],
 gates:{conditionAdoption:'UNADOPTED',preparationReview:'PENDING',nativeProbes:'NOT_ACTIVATED',materialization:'NOT_RUN',compilerExport:'NOT_RUN',all12AC:'NOT_RUN',phase3:'IN_PROGRESS',exportProof:'BLOCKED'}};
fs.writeFileSync(own+'/constraints.json',JSON.stringify(constraints,null,2)+'\n',{flag:'wx'});
const names=fs.readdirSync(own).filter(n=>n!=='package-index.json').sort();check(names.length<=64,'OWN_ARTIFACT_COUNT');
let totalBytes=0;const entries=names.map(file=>{relative(file);check(!file.includes('/'),'OWN_LEAF');const bytes=readBounded(own+'/'+file,CAPS.inputBytes-totalBytes);totalBytes+=bytes.length;return{file,size:bytes.length,sha256:digest(bytes)};});
const index={status:'NOT_MATERIALIZED',staticResult:'READY_FOR_REVIEW_NOT_RUNTIME_GO',executionGo:false,
 packageRoot:own.replaceAll('\\','/'),entries,totalBytes,
 primaryManifest:'manifest.json',schema:'schema.json',validation:'validation.json',constraints:'constraints.json',
 preservedOwnPreliminary:['manifest-initial-01.json','manifest-intermediate-02.json','validation-initial-02.json','validation-intermediate-03.json','validate-command-output-01.txt','generate-command-output.txt','inventory-ui-executed-01.mjs'],
 inputPins:manifest.inputPins,authority:constraints.authority,outputIndexSelfHash:'Computed externally; not embedded'};
fs.writeFileSync(own+'/package-index.json',JSON.stringify(index,null,2)+'\n',{flag:'wx'});
process.stdout.write(JSON.stringify({status:index.status,artifacts:entries.length,totalBytes,inputPins:manifest.inputPins.length,validationSha256:digest(readBounded(own+'/validation.json',1048576))})+'\n');

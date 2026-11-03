// NEW r2 publication/preservation only. Does not execute or overwrite old writers.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {readBounded} from './io.mjs';
import {CAPS,parseSavedJSON,requireThat as check,relative,certifyGeneratedCategories} from './model.mjs';
const repo='C:/Dev/qa-visual-automation',own=path.dirname(fileURLToPath(import.meta.url));
const root=own.replaceAll('\\','/'),expected=repo+'/.orchestration/reports/PREP-DESKTOP-ISOLATION-MANIFEST-001-04-r2';
check(process.argv.length===4&&process.argv[2]==='--output-root'&&process.argv[3]===root&&root===expected,'R2_OUTPUT_ROOT_BINDING');
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const json=file=>parseSavedJSON(readBounded(file,CAPS.inputBytes).toString('utf8'));
const preserved=json(own+'/preservation.json'),old=preserved.oldRoot;
let oldPhaseBytes=0;
for(const entry of preserved.oldEntries){relative(entry.file);check(!entry.file.includes('/'),'OLD_LEAF');const bytes=readBounded(old+'/'+entry.file,CAPS.inputBytes-oldPhaseBytes);oldPhaseBytes+=bytes.length;check(bytes.length===entry.size&&sha(bytes)===entry.sha256,'OLD_LEAF_PRESERVATION');}
for(const pin of preserved.oldInputPins){const bytes=readBounded(pin.path,CAPS.inputBytes-oldPhaseBytes);oldPhaseBytes+=bytes.length;check(bytes.length===pin.size&&sha(bytes)===pin.sha256,'OLD_INPUT_PRESERVATION');}
check(preserved.oldEntries.length===26&&preserved.oldInputPins.length===25,'OLD_INTEGRITY_COUNTS');
const oldIndexBytes=readBounded(old+'/package-index.json',1048576);check(sha(oldIndexBytes)===preserved.oldIndexSha256,'OLD_INDEX_PRESERVATION');
const manifestBytes=readBounded(own+'/manifest.json',CAPS.inputBytes),manifest=parseSavedJSON(manifestBytes.toString('utf8'));
const oldManifest=json(old+'/manifest.json'),schema=json(own+'/schema.json'),oldSchema=json(old+'/schema.json');
const validation=json(own+'/validation.json');
check(validation.status==='PASS_STATIC_ONLY'&&validation.manifestSha256===sha(manifestBytes)&&validation.schemaSha256===sha(readBounded(own+'/schema.json',1048576)),'R2_VALIDATION_BINDING');
certifyGeneratedCategories(manifest.root.exact,manifest.categories);
for(const key of ['root','caps','physical','aliases','files','uiInputs','copyOnlyDeltas','negativeWitnesses','snapshotSkips','categories','blockers','totals','enforcement','attribution'])check(JSON.stringify(manifest[key])===JSON.stringify(oldManifest[key]),'UNCHANGED_MANIFEST_SECTION:'+key);
check(JSON.stringify(manifest.inputPins.map(p=>({...p,path:p.path.replaceAll('\\','/').replace(expected+'/',old+'/')})))===JSON.stringify(oldManifest.inputPins.map(p=>({...p,path:p.path.replaceAll('\\','/')}))),'ONLY_UI_INPUT_PATH_REBOUND');
const priorSchema=structuredClone(oldSchema),newSchema=structuredClone(schema);delete priorSchema.$id;delete newSchema.$id;delete priorSchema.properties.categories.items;delete newSchema.properties.categories.items;
check(JSON.stringify(priorSchema)===JSON.stringify(newSchema),'SCHEMA_SCOPE_ONLY_CATEGORY_ITEMS');
check(sha(readBounded(own+'/ui-inputs.json',1048576))==='18ff4baaa14deba25f11c102bab9ab1b6464bb9b95fe20d13ce0cfdd464a230d','FROZEN_UI');
check(sha(readBounded(own+'/constraints.json',1048576))==='cd8f292b7f110d8eb31fcb9405294c758d5d22d058e85dabf0a10886aebd4eac','HISTORICAL_CONSTRAINTS_PRESERVED');
const anchorDefinitions=[
 ['generate.mjs','generatedDeclarations(root)',"...[['GENERATED_OUTPUT','.next']"],
 ['model.mjs','export const GENERATED_PREFIXES','export function budgetPath'],
 ['validate.mjs','certifyGeneratedCategories(v.root.exact,v.categories)'," for(const name of ['GENERATED_OUTPUT'"],
 ['validate.mjs','if(s.oneOf)','function shape'],
 ['validate.mjs','const newGeneratedCases','const result={status:']
];
const anchors=anchorDefinitions.map(([file,newToken,oldToken])=>{
 const before=readBounded(old+'/'+file,1048576).toString('utf8').split(/\r?\n/),after=readBounded(own+'/'+file,1048576).toString('utf8').split(/\r?\n/);
 const oldLine=before.findIndex(l=>l.includes(oldToken)),newLine=after.findIndex(l=>l.includes(newToken));check(oldLine>=0&&newLine>=0,'FINAL_ANCHOR');
 return {file,oldLine:oldLine+1,oldExcerpt:before.slice(Math.max(0,oldLine-1),oldLine+3).join('\n'),newLine:newLine+1,newExcerpt:after.slice(Math.max(0,newLine-1),newLine+4).join('\n'),
  oldSha256:sha(readBounded(old+'/'+file,1048576)),newSha256:sha(readBounded(own+'/'+file,1048576))};
});
const finalRecord={status:'PASS_STATIC_PUBLICATION_ONLY',finding:'R08-ISOLATION-PREP-003',closure:'PENDING_INDEPENDENT_REVIEW',
 oldLeafCount:26,oldInputCount:25,oldPhaseBytes,oldIndexSha256:preserved.oldIndexSha256,
 unchangedManifestSections:['root','caps','physical','aliases','files','uiInputs','copyOnlyDeltas','negativeWitnesses','snapshotSkips','categories','blockers','totals','enforcement','attribution'],
 manifestDifference:'Only inputPins frozenUI path rebound toNEWr2 own directory; declarations unchanged, validator stronger',
 schemaDifference:'Only categories.items oneOf constraints and$id; rest unchanged',anchors,
 finalSchemaBranches:schema.properties.categories.items.oneOf.slice(1),authority:json(own+'/r2-authority.json'),
 generatedWhitelist:'UNKNOWN_NOT_ENUMERATED',runtime:'NOT_RUN',executionGo:false};
fs.writeFileSync(own+'/final-preservation-and-anchors.json',JSON.stringify(finalRecord,null,2)+'\n',{flag:'wx'});
const names=fs.readdirSync(own).filter(f=>f!=='package-index.json').sort();check(names.length<=64,'NEW_OWN_ARTIFACT_COUNT');
let newPhaseBytes=0;const entries=names.map(file=>{relative(file);check(!file.includes('/'),'NEW_OWN_LEAF');const bytes=readBounded(own+'/'+file,CAPS.inputBytes-newPhaseBytes);newPhaseBytes+=bytes.length;return{file,size:bytes.length,sha256:sha(bytes)};});
const index={status:'NOT_MATERIALIZED',task:'PREP-DESKTOP-ISOLATION-MANIFEST-001',revision:'r2-finding003',outputRoot:root,executionGo:false,
 staticResult:'READY_FOR_REVIEW_NOT_FINDING_CLOSED',entries,totalBytes:newPhaseBytes,
 inputPins:manifest.inputPins,authority:json(own+'/r2-authority.json'),oldPackagePreservation:{indexSha256:preserved.oldIndexSha256,leaves:26,inputs:25,oldPhaseBytes},
 schema:'schema.json',manifest:'manifest.json',validation:'validation.json',constraints:'constraints.json',
 phases:'Separate bounded old-artifact and new-artifact hash phases; ordinary I/O only, not Windows qualification',selfHash:'Computed externally; omitted'};
fs.writeFileSync(own+'/package-index.json',JSON.stringify(index,null,2)+'\n',{flag:'wx'});
process.stdout.write(JSON.stringify({status:index.status,artifacts:entries.length,newBytes:newPhaseBytes,oldLeafCount:26,oldInputCount:25,oldPhaseBytes,caseSummary:validation.caseSummary,finding003:validation.r2Finding003.newRejected,closure:index.staticResult})+'\n');

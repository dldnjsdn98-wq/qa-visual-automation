// Explicit, bounded frontend inputs. Not a package/dependency tree collector.
import fs from 'node:fs';
import crypto from 'node:crypto';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const own=path.dirname(fileURLToPath(import.meta.url));
const repo='C:/Dev/qa-visual-automation';
const files=[
 'app/globals.css','app/layout.tsx','app/page.tsx','components/catalog.tsx',
 'components/common.tsx','components/screenshots.tsx','components/strings.tsx',
 'components/workspace.tsx','lib/api.ts','lib/navigation.ts','lib/types.ts',
 'next-env.d.ts','next.config.ts','package-lock.json','package.json',
 'tests/api.test.ts','tests/components.test.tsx','tests/integration/contract.test.ts',
 'tests/setup.ts','tsconfig.json','vitest.config.mts'];
const digest=b=>crypto.createHash('sha256').update(b).digest('hex');
let bytes=0;
const inputs=files.map(suffix=>{
 const source='frontend/'+suffix,full=repo+'/'+source;
 // Every explicit ancestor is inspected; no arbitrary traversal.
 const parts=full.split('/'); for(let i=2;i<=parts.length;i++){
  const s=fs.lstatSync(parts.slice(0,i).join('/'));
  if(s.isSymbolicLink())throw Error('UI_REPARSE:'+source);
 }
 const pre=fs.lstatSync(full,{bigint:true});
 if(!pre.isFile() || pre.size>1048576n)throw Error('UI_FILE_CAP:'+source);
 const buffer=fs.readFileSync(full); bytes+=buffer.length;
 if(bytes>4194304)throw Error('UI_TOTAL_CAP');
 const post=fs.lstatSync(full,{bigint:true});
 const identity=s=>Object.fromEntries(['dev','ino','nlink','mode','size','mtimeNs','ctimeNs','birthtimeNs'].map(k=>[k,String(s[k])]));
 if(JSON.stringify(identity(pre))!==JSON.stringify(identity(post)))throw Error('UI_CHANGED:'+source);
 return {source,destinationSuffix:suffix,size:buffer.length,sha256:digest(buffer),
  identity:identity(pre),aclBaseline:'UNKNOWN',copyIntent:suffix==='package-lock.json'?'HISTORICAL_NONAUTHORITATIVE_ONLY':'PROSPECTIVE',
  ...( ['next-env.d.ts','next.config.ts','package.json','tsconfig.json','vitest.config.mts'].includes(suffix)?{text:buffer.toString('utf8')}:{} )};
});
const result={status:'NOT_MATERIALIZED',scope:'21 explicitly tracked frontend files only',
 excluded:['.env*','node_modules','existing .next/types','tsconfig.tsbuildinfo','public (not in tracked list)','Dockerfile','.dockerignore','README.md'],
 trackedListCommand:'git ls-files frontend',inputs,bytes,
 limits:{files:128,fileBytes:1048576,bytes:4194304},limitations:['Pathname metadata/hash snapshot only; not race/ACL proof','No current dependency preservation attestation'],
 copyOnlyDeltas:[
 {file:'next.config.ts',before:'import type { NextConfig } from "next";\nconst nextConfig: NextConfig = { output: "standalone" };\nexport default nextConfig;',after:'import type { NextConfig } from "next";\nconst nextConfig: NextConfig = { output: "export" };\nexport default nextConfig;',status:'PROPOSED_NOT_APPLIED',reason:'Proof-only static export target; not an installed product decision'},
 {file:'next-env.d.ts',removeExactLines:['import "./.next/types/routes.d.ts";','import "./.next/types/root-params.d.ts";'],status:'PROPOSED_NOT_APPLIED',reason:'Existing generated type files are excluded; later copied typecheck must use reviewed generated-input policy'},
 {file:'tsconfig.json',set:{'compilerOptions.tsBuildInfoFile':'./.proof-cache/tsc.tsbuildinfo'},status:'PROPOSED_NOT_APPLIED',reason:'Bound copied incremental output to explicit generated category'}]};
fs.writeFileSync(own+'/ui-inputs.json',JSON.stringify(result,null,2)+'\n',{flag:'wx'});
process.stdout.write(JSON.stringify({status:'SAVED_BOUNDED_UI_INPUTS',files:inputs.length,bytes})+'\n');

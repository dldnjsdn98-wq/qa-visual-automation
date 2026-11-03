// Pure declarations only. No filesystem, resolver, package or native APIs.
export const ROOT_BASE = 'C:/Dev/qa-visual-automation/.pytest_cache/i/';
export const CAPS = Object.freeze({nodes:256, edges:4096, aliases:512, files:80000,
  bytes:4294967296, fileBytes:134217728, depth:24, path:240, handles:32,
  materializerVerifierMs:600000, generatorMs:60000, inputBytes:67108864,
  outputBytes:67108864, inputRecords:80000, jsonDepth:128, pathString:4096});
export function requireThat(ok, code) { if (!ok) throw new Error(code); }
export function relative(p) {
  requireThat(typeof p === 'string' && p.length > 0 && !p.includes('\\'), 'PATH_SPELLING');
  requireThat(p.length <= CAPS.pathString && p.isWellFormed(), 'PATH_STRING_OR_SURROGATE');
  const parts=p.split('/');
  for (const part of parts) {
    requireThat(part !== '' && part !== '.' && part !== '..', 'COMPONENT_CONTAINMENT');
    requireThat(!/[\x00-\x1f\x7f<>:"|?*]/u.test(part), 'ADS_OR_INVALID_COMPONENT');
    requireThat(!/[ .]$/u.test(part), 'TRAILING_DOT_SPACE');
    requireThat(!/^(CON|PRN|AUX|NUL|COM[1-9¹²³]|LPT[1-9¹²³])(?:\.|$)/iu.test(part), 'RESERVED_COMPONENT');
    requireThat(/^[\x20-\x7e]+$/u.test(part), 'NON_ASCII_WINDOWS_CASE_UNQUALIFIED');
    requireThat(part.length <= 255, 'COMPONENT_LENGTH');
  }
  return p;
}
export function rootArgument(root) {
  requireThat(typeof root === 'string' && root.startsWith(ROOT_BASE), 'ROOT_BASE');
  const uuid=root.slice(ROOT_BASE.length);
  requireThat(/^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/u.test(uuid), 'UUID36_V4');
  requireThat(uuid.length === 36 && root.length === 80, 'ROOT_LENGTH');
  relative(root.slice(3));
  return root;
}
export function below(p, base) {
  relative(p); relative(base);
  requireThat(p.startsWith(base+'/'), 'STRICT_COMPONENT_PREFIX');
  return relative(p.slice(base.length+1));
}
export function fold(p) { return p.toUpperCase(); } // Conservative collision key, never changes output spelling.
export function absolute(root, suffix) { relative(suffix); return root+'/'+suffix; }
export function packageSlot(name) {
  relative(name);
  requireThat(/^(@[^/]+\/[^/]+|[^/@][^/]*)$/u.test(name), 'PACKAGE_SLOT');
  return name;
}
export function mapping(nodes, importers=[]) {
  const byId=new Map(), bySource=new Map(), contexts=new Map(), destinations=new Map();
  const sourceCase=new Set(),contextCase=new Map();
  for(const n of nodes){
    requireThat(/^n\d{3}$/u.test(n.id) && !byId.has(n.id), 'NODE_ID');
    relative(n.virtualInstance); requireThat(!n.virtualInstance.includes('/'), 'VIRTUAL_CONTEXT');
    packageSlot(n.name);
    const expected='frontend/node_modules/.pnpm/'+n.virtualInstance+'/node_modules/'+n.name;
    requireThat(n.source === expected && !bySource.has(n.source), 'SOURCE_ROOT_IDENTITY');
    requireThat(!sourceCase.has(fold(n.source)), 'SOURCE_CASE_AMBIGUITY');sourceCase.add(fold(n.source));
    const contextSpelling=contextCase.get(fold(n.virtualInstance));
    requireThat(!contextSpelling||contextSpelling===n.virtualInstance,'SOURCE_CONTEXT_CASE_AMBIGUITY');contextCase.set(fold(n.virtualInstance),n.virtualInstance);
    byId.set(n.id,n); bySource.set(n.source,n);
    const prior=contexts.get(n.virtualInstance);
    contexts.set(n.virtualInstance, prior && prior < n.id ? prior : n.id);
  }
  const keyOwners=new Map();
  for(const [v,k] of contexts){requireThat(!keyOwners.has(k), 'CONTEXT_KEY_INJECTIVITY'); keyOwners.set(k,v);}
  const canonical=new Map();
  for(const n of nodes){
    const c='node_modules/.pnpm/'+contexts.get(n.virtualInstance)+'/node_modules/'+n.name;
    relative(c); requireThat(!destinations.has(fold(c)), 'PHYSICAL_ROOT_COLLISION');
    destinations.set(fold(c),n.id); canonical.set(n.id,c);
  }
  const importerEntries=new Set(importers.map(r=>r.entry));
  function translate(p){
    relative(p); if(p==='frontend')return '';
    requireThat(p.startsWith('frontend/'), 'OUTSIDE_FRONTEND');
    const rest=p.slice(9);
    if(rest.startsWith('node_modules/.pnpm/')){
      const components=rest.split('/'); const v=components[2];
      requireThat(contexts.has(v), 'UNBOUND_CONTEXT');
      components[2]=contexts.get(v); return relative(components.join('/'));
    }
    requireThat(!rest.startsWith('node_modules/.pnpm'), 'AMBIGUOUS_CONTEXT');
    requireThat([...importerEntries].some(entry=>p===entry||p.startsWith(entry+'/')), 'UNACCOUNTED_IMPORTER_NAMESPACE');
    return relative(rest);
  }
  return {byId,bySource,contexts,canonical,translate};
}
export function certifyGraph(graph,binding) {
  const map=mapping(graph.nodes,graph.roots),edgeKeys=new Set();
  for(const r of graph.roots){packageSlot(r.name);requireThat(r.entry==='frontend/node_modules/'+r.name&&map.byId.has(r.node)&&map.byId.get(r.node).name===r.name,'IMPORTER_EXACT_SLOT');}
  for(const e of graph.edges){
    const consumer=map.byId.get(e.from);requireThat(consumer&&typeof e.optional==='boolean'&&typeof e.peer==='boolean','EDGE_CONSUMER_SHAPE');packageSlot(e.name);
    const key=e.from+'\0'+e.name;requireThat(!edgeKeys.has(key),'EDGE_DUPLICATE_SLOT');edgeKeys.add(key);
    requireThat(Array.isArray(e.candidates)&&e.candidates.length>0&&e.candidates[0]===consumer.source+'/node_modules/'+e.name,'CONSUMER_FIRST_CANDIDATE');
    const declared=e.peer?consumer.peers?.[e.name]:(consumer.optionalDependencies?.[e.name]??consumer.dependencies?.[e.name]);
    requireThat(typeof declared==='string'&&declared===e.requiredRange,'DECLARED_SLOT_RANGE');
    if(e.target===null){requireThat(e.entry===null&&e.optional===true,'NEGATIVE_EXACT_SHAPE');continue;}
    requireThat(typeof e.target==='string'&&map.byId.has(e.target),'POSITIVE_EXACT_SHAPE');
    requireThat(e.entry==='frontend/node_modules/.pnpm/'+consumer.virtualInstance+'/node_modules/'+e.name&&e.candidates.includes(e.entry),'CONSUMER_CONTEXT_SLOT');
    requireThat(map.byId.get(e.target).name===e.name||e.requiredRange.startsWith('npm:'),'PROVIDER_PACKAGE_SLOT');
  }
  const present=new Map(graph.edges.filter(e=>e.target!==null).map(e=>[e.from+'\0'+e.name,e]));
  const checks=new Set(),contexts=new Map(binding.contexts.map(c=>[c.node,c]));
  for(const c of binding.checks){const key=c.from+'\0'+c.name,e=present.get(key);requireThat(e&&!checks.has(key),'CHECK_EDGE_BIJECTION');checks.add(key);
    const provider=map.byId.get(c.to);requireThat(provider&&e.target===c.to&&provider.version===c.observedVersion&&provider.virtualInstance===c.virtualInstance&&contexts.get(c.to)?.snapshotKey===c.expectedSnapshot,'CHECK_PROVIDER_CONTEXT');}
  requireThat(checks.size===present.size,'CHECK_EDGE_COVERAGE');
  requireThat(binding.skipped.length===57&&binding.skipped.every(s=>typeof s.observedAbsent==='boolean'&&s.optional===true&&map.byId.has(s.from)),'SKIP_EXACT_PARTITION');
  return map;
}
export function certifyUIDeltas(deltas) {
  requireThat(Array.isArray(deltas)&&deltas.length===3,'DELTA_EXACT_COUNT');
  const targets=new Map(deltas.map(d=>[d.file,d]));
  requireThat(targets.size===3&&['next.config.ts','next-env.d.ts','tsconfig.json'].every(t=>targets.has(t)),'DELTA_TARGET_BIJECTION');
  requireThat(deltas.every(d=>d.status==='PROPOSED_NOT_APPLIED'),'DELTA_STATUS');
  requireThat(targets.get('tsconfig.json').set?.['compilerOptions.tsBuildInfoFile']==='./.proof-cache/tsc.tsbuildinfo','DELTA_CACHE_CATEGORY');
  requireThat(JSON.stringify(targets.get('next-env.d.ts').removeExactLines)===JSON.stringify(['import "./.next/types/routes.d.ts";','import "./.next/types/root-params.d.ts";']),'DELTA_GENERATED_INPUT_EXACT');
  const config=targets.get('next.config.ts');
  requireThat(typeof config.before==='string'&&config.after===config.before.replace('output: "standalone"','output: "export"')&&config.before.includes('output: "standalone"'),'DELTA_EXPORT_ONLY');
}
// A new generic JSON syntax/duplicate-key guard, not the historical lock scalar parser.
export function parseSavedJSON(text) {
  let i=0;
  function ws(){while(/\s/u.test(text[i]||'')&&i<text.length)i++;}
  function string(){
    const start=i;requireThat(text[i++]==='"','JSON_STRING');
    while(i<text.length){if(text[i]==='\\'){i+=2;continue;}if(text[i++]==='"')return JSON.parse(text.slice(start,i));}
    throw Error('JSON_STRING_END');
  }
  function value(depth){
    requireThat(depth<=CAPS.jsonDepth,'JSON_DEPTH');ws();
    if(text[i]==='{'){
      i++;ws();const keys=new Set();if(text[i]==='}'){i++;return;}
      while(true){ws();const key=string();requireThat(!keys.has(key),'JSON_DUPLICATE_KEY');keys.add(key);ws();requireThat(text[i++]===':','JSON_COLON');value(depth+1);ws();const end=text[i++];if(end==='}')return;requireThat(end===',','JSON_OBJECT_SEPARATOR');}
    }
    if(text[i]==='['){i++;ws();if(text[i]===']'){i++;return;}let count=0;while(true){requireThat(++count<=CAPS.inputRecords,'JSON_ARRAY_CAP');value(depth+1);ws();const end=text[i++];if(end===']')return;requireThat(end===',','JSON_ARRAY_SEPARATOR');}}
    if(text[i]==='"'){string();return;}
    const token=/^(?:true|false|null|-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?)/u.exec(text.slice(i));requireThat(token,'JSON_SCALAR');i+=token[0].length;
  }
  requireThat(text.length<=CAPS.inputBytes,'JSON_TEXT_CAP');value(0);ws();requireThat(i===text.length,'JSON_TRAILING');return JSON.parse(text);
}
export function registerNamespace(entries) {
  const occupied=new Map();
  function add(path,kind){
    relative(path); const key=fold(path),old=occupied.get(key);
    requireThat(!old || (old.path===path && old.kind==='directory' && kind==='directory'), 'CASE_OR_OBJECT_COLLISION');
    occupied.set(key,{path,kind});
  }
  for(const [p,kind] of entries){
    const parts=relative(p).split('/');
    for(let i=1;i<parts.length;i++) add(parts.slice(0,i).join('/'),'directory');
    add(p,kind);
  }
  return occupied.size;
}
export function budgetPath(root,suffix) {
  const p=absolute(root,suffix); requireThat(p.length<=CAPS.path, 'PATH_CAP');
  requireThat(suffix.split('/').length<=CAPS.depth, 'DEPTH_CAP'); return p.length;
}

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

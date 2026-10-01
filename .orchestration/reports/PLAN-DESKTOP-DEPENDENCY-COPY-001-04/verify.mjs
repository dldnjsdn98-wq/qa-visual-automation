// Evidence/schema/metadata validation only. No package import or materialization.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
const repo = process.cwd();
const dir = path.join(repo, '.orchestration/reports/PLAN-DESKTOP-DEPENDENCY-COPY-001-04');
const hash = bytes => crypto.createHash('sha256').update(bytes).digest('hex');
const read = name => JSON.parse(fs.readFileSync(path.join(dir, name), 'utf8'));
const graph = read('graph.json'), files = read('files.json'), projection = read('projection.json'), binding = read('lock-binding.json');
const failures = [], requireCondition = (ok, why) => { if (!ok) failures.push(why); };
requireCondition(graph.nodes.length === 121 && graph.edges.length === 243 && files.length === 14099, 'graph counts');
requireCondition(graph.failures.length === 0 && graph.sourceMetadataChanges.length === 0, 'collector/source observation');
requireCondition(graph.cycles.length === 0 && graph.links.length === 172 && graph.missing.length === 83, 'links/absence/cycle count');
requireCondition(binding.result === 'DECLARED_LOCK_EDGE_BINDING_MATCH' && binding.contexts.length === 121 && binding.conflicts.length === 0, 'lock binding');
requireCondition(projection.result === 'NO_GO_FOR_THIS_PROJECTION' && projection.duplicates.length === 21, 'projection rejection');
requireCondition(projection.conflicts.filter(c => c.code === 'PAYLOAD_PATH_CAP').length === 4, 'path rejections');
let checked = 0;
for (const item of [...graph.controls, ...files]) {
  const full = path.join(repo, item.path), s = fs.statSync(full, { bigint: true });
  const same = Number(s.size) === item.size && String(s.dev) === item.dev && String(s.ino) === item.ino &&
    String(s.nlink) === item.nlink && String(s.mtimeNs) === item.mtimeNs && String(s.ctimeNs) === item.ctimeNs;
  requireCondition(same, 'original metadata changed: ' + item.path); checked++;
}
for (const node of graph.nodes) requireCondition(fs.realpathSync(path.join(repo, node.source)).toLowerCase() === path.join(repo,node.source).toLowerCase(), 'source root changed: ' + node.id);
const oldPins = [
  ['.orchestration/reports/PROOF-DESKTOP-EXPORT-001-04.md','fcb16ef81fad2c8a2271b1b570573cf7e24d6acc81e904e13b07761953672cf7'],
  ['.orchestration/handoffs/PROOF-DESKTOP-EXPORT-001-04.md','8c57a0a3d8dbe5f332d9fedb94ab16d63d8212ca2bb168f2a62e213d27f5b881'],
  ['.orchestration/reports/PROOF-DESKTOP-EXPORT-001-04/evidence-manifest.json','05acfa50337bd1e2ecb2f126104b438cb310704fe2edd7c0609e7cc83be8acb2'],
];
for (const [file, expected] of oldPins) requireCondition(hash(fs.readFileSync(path.join(repo,file))) === expected, 'prior pin changed: ' + file);
const prior = JSON.parse(fs.readFileSync(path.join(repo,oldPins[2][0]), 'utf8'));
for (const item of prior.entries) {
  const bytes = fs.readFileSync(path.join(repo,'.orchestration/reports/PROOF-DESKTOP-EXPORT-001-04',item.file));
  requireCondition(bytes.length === item.size && hash(bytes) === item.sha256, 'prior evidence changed: ' + item.file);
}
const markdown = ['.orchestration/reports/PLAN-DESKTOP-DEPENDENCY-COPY-001-04.md', '.orchestration/handoffs/PLAN-DESKTOP-DEPENDENCY-COPY-001-04.md',
  '.orchestration/reports/PLAN-DESKTOP-DEPENDENCY-COPY-001-04/commands.md', '.orchestration/reports/PLAN-DESKTOP-DEPENDENCY-COPY-001-04/sidecar-inputs.md'];
for (const file of markdown) {
  const lines = fs.readFileSync(path.join(repo,file),'utf8').split(/\r?\n/);
  requireCondition(!lines.some(l => /[ \t]+$/.test(l)), 'whitespace: ' + file);
  requireCondition(lines.filter(l => /^```/.test(l)).length % 2 === 0, 'code fences: ' + file);
}
const validation = { result: failures.length ? 'FAIL' : 'PASS', checkedOriginalMetadata:checked,
  sourceContentHashReadCount:files.length, finalSourceCheck:'metadata/path identity only; no second full content hash or ACL/race qualification',
  priorProofPins:'3 hashes and 11 evidence entries checked', graphAndProjectionConsistency:'static JSON invariants',
  failures, dependencyImport:'NOT_RUN', copy:'NOT_RUN', destinationIdentity:'NOT_RUN', typecheck:'NOT_RUN', build:'NOT_RUN' };
fs.writeFileSync(path.join(dir,'validation.json'), JSON.stringify(validation,null,2)+'\n');
const entries = fs.readdirSync(dir).filter(n => n !== 'evidence-manifest.json').sort().map(name => {
  const full=path.join(dir,name);
  requireCondition(fs.lstatSync(full).isFile() && !fs.lstatSync(full).isSymbolicLink(), 'unexpected evidence entry: ' + name);
  const bytes=fs.readFileSync(full); return {file:name,size:bytes.length,sha256:hash(bytes)};
});
fs.writeFileSync(path.join(dir,'evidence-manifest.json'),JSON.stringify({task:'PLAN-DESKTOP-DEPENDENCY-COPY-001',entries},null,2)+'\n');
console.log(JSON.stringify({result:validation.result,checkedOriginalMetadata:checked,failures:failures.slice(0,10),evidenceFiles:entries.length,
  manifestSha256:hash(fs.readFileSync(path.join(dir,'evidence-manifest.json')))},null,2));
process.exitCode=failures.length ? 1 : 0;

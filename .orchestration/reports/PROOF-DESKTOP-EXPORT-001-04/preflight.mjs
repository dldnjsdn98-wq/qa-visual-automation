import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';

// Bounded read-only source/tool inspection. No copy, install, compiler or build.
const repo = fs.realpathSync(process.cwd());
if (repo.toLowerCase() !== 'c:\\dev\\qa-visual-automation') throw new Error('unexpected cwd');
const evidence = path.join(repo, '.orchestration/reports/PROOF-DESKTOP-EXPORT-001-04');
const id = crypto.randomUUID();
const disposable = path.join(repo, '.pytest_cache/desktop-export-04', id);
for (const relative of ['.pytest_cache', '.pytest_cache/desktop-export-04', '.orchestration', '.orchestration/reports', '.orchestration/reports/PROOF-DESKTOP-EXPORT-001-04']) {
  const ancestor = path.join(repo, relative);
  if (fs.existsSync(ancestor) && (fs.lstatSync(ancestor).isSymbolicLink() || fs.realpathSync(ancestor).toLowerCase() !== ancestor.toLowerCase())) throw new Error('unsafe destination ancestor');
}
if (fs.existsSync(disposable)) throw new Error('refuse existing proof root');
fs.mkdirSync(disposable, { recursive: true });
const sha = value => crypto.createHash('sha256').update(value).digest('hex');
function metadata(file) {
  const s = fs.statSync(file, { bigint: true });
  return { path: path.relative(repo, file).replaceAll('\\', '/'),
    size: String(s.size), mtimeNs: String(s.mtimeNs), ctimeNs: String(s.ctimeNs),
    birthtimeNs: String(s.birthtimeNs), dev: String(s.dev), ino: String(s.ino),
    nlink: String(s.nlink), mode: String(s.mode), sha256: sha(fs.readFileSync(file)) };
}
const inputs = [
  'AGENTS.md', 'docs/prompts/04_frontend.md',
  '.orchestration/handoffs/CR-DESKTOP-001-contract-disposition-09.md',
  'docs/architecture/desktop-local-contract-r3.md',
  '.orchestration/reports/FEAS-DESKTOP-SHELL-001-04.md',
  '.orchestration/reports/IMPACT-DESKTOP-UI-001-04-github-oss-addendum.md',
  'frontend/package.json', 'frontend/package-lock.json', 'frontend/tsconfig.json',
  'frontend/next.config.ts', 'frontend/next-env.d.ts', 'frontend/vitest.config.mts',
];
// UI enumeration never follows a reparse/symbolic link.
const sourceLinks = [];
function walk(dir) {
  for (const name of fs.readdirSync(dir).sort()) {
    if (/^(\.env.*|\.git|node_modules|\.next|out|.*cache.*)$/i.test(name)) continue;
    const file = path.join(dir, name), s = fs.lstatSync(file);
    if (s.isSymbolicLink()) { sourceLinks.push({ path: file, target: fs.readlinkSync(file) }); continue; }
    if (s.isDirectory()) walk(file);
    else if (s.isFile()) inputs.push(path.relative(repo, file));
  }
}
for (const name of ['app', 'components', 'lib', 'tests', 'public']) {
  const dir = path.join(repo, 'frontend', name);
  if (fs.existsSync(dir)) {
    if (fs.lstatSync(dir).isSymbolicLink()) sourceLinks.push({ path: dir, target: fs.readlinkSync(dir) });
    else walk(dir);
  }
}
const depRoot = path.join(repo, 'frontend/node_modules');
const dependencies = [], nestedLinks = [];
for (const name of ['next', 'typescript', 'react', 'react-dom', 'jsdom', 'vitest']) {
  const entry = path.join(depRoot, name), stat = fs.lstatSync(entry);
  const target = stat.isSymbolicLink() ? fs.readlinkSync(entry) : entry;
  const resolved = path.resolve(target);
  if (!resolved.toLowerCase().startsWith(depRoot.toLowerCase() + path.sep)) throw new Error('dependency target outside intended root');
  if (fs.lstatSync(resolved).isSymbolicLink()) throw new Error('nested unresolved link at package root');
  const packagePath = path.join(resolved, 'package.json');
  const pkg = JSON.parse(fs.readFileSync(packagePath, 'utf8'));
  dependencies.push({ name, entry, isLink: stat.isSymbolicLink(), target: resolved,
    version: pkg.version, engines: pkg.engines ?? null, packageMetadata: metadata(packagePath) });
  inputs.push(path.relative(repo, packagePath));
  const siblings = path.dirname(resolved);
  for (const sibling of fs.readdirSync(siblings).sort()) {
    const p = path.join(siblings, sibling), st = fs.lstatSync(p);
    if (st.isSymbolicLink()) nestedLinks.push({ path: p, target: fs.readlinkSync(p) });
  }
}
const before = [...new Set(inputs)].sort().map(p => metadata(path.join(repo, p)));
const after = before.map(p => metadata(path.join(repo, p.path)));
const preserved = JSON.stringify(before) === JSON.stringify(after);
const lock = JSON.parse(fs.readFileSync(path.join(repo, 'frontend/package-lock.json'), 'utf8'));
const lockVersions = Object.fromEntries(dependencies.map(d => [d.name, lock.packages?.['node_modules/' + d.name]?.version ?? null]));
const result = {
  task: 'PROOF-DESKTOP-EXPORT-001', owner: '04', dateKst: '2026-09-30',
  requestedModel: 'gpt-6.1-sol', requestedReasoning: 'medium', actualModel: 'unverified',
  command: 'node .orchestration/reports/PROOF-DESKTOP-EXPORT-001-04/preflight.mjs',
  cwd: repo, disposableRoot: disposable, plannedUi: path.join(disposable, 'ui'),
  node: { executable: process.execPath, version: process.version, versions: process.versions,
    platform: process.platform, arch: process.arch, metadata: metadata(process.execPath) },
  dependencies, lockVersions, nestedLinks, sourceLinks,
  sourceMetadataPreserved: preserved, originalManifestFiles: before.length,
  isolation: 'NOT_ESTABLISHED', copy: 'NOT_RUN', typecheck: 'NOT_RUN', export: 'NOT_RUN',
  reason: 'Installed dependency entry points and dependency edges are junctions; no approved link-free physical dependency closure has been established. Stop before copying or compiler execution. No linked target, source or shared dependency was written.',
  excludedCopyInputs: ['.env*', 'credentials', '.git', 'user data', '.next', 'out', 'cache', 'tsconfig.tsbuildinfo'],
};
for (const [name, value] of [['source-before.json', before], ['source-after.json', after], ['preflight.json', result]]) {
  fs.writeFileSync(path.join(evidence, name), JSON.stringify(value, null, 2) + '\n');
}
fs.writeFileSync(path.join(disposable, 'PREFLIGHT-NOT-RUN.txt'), result.reason + '\n');
console.log(JSON.stringify({ disposableRoot: disposable, sourceFiles: before.length,
  preserved, dependencyLinks: dependencies.filter(d => d.isLink).length,
  nestedLinks: nestedLinks.length, isolation: result.isolation, typecheck: result.typecheck, export: result.export }, null, 2));
if (!preserved) process.exitCode = 2;

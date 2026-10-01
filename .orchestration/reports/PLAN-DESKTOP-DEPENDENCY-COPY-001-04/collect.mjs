import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
const repo = fs.realpathSync(process.cwd());
if (repo.toLowerCase() !== 'c:\\dev\\qa-visual-automation') throw new Error('unexpected cwd');
const deps = path.join(repo, 'frontend/node_modules');
const store = path.join(deps, '.pnpm');
const output = path.join(repo, '.orchestration/reports/PLAN-DESKTOP-DEPENDENCY-COPY-001-04');
const started = Date.now();
const caps = { nodes: 256, edges: 4096, files: 40000, bytes: 2 * 1024 ** 3, depth: 40, ms: 600000 };
const rel = p => path.relative(repo, p).replaceAll('\\', '/');
const within = (p, root) => p.toLowerCase() === root.toLowerCase() || p.toLowerCase().startsWith(root.toLowerCase() + path.sep);
const digest = bytes => crypto.createHash('sha256').update(bytes).digest('hex');
const nodes = [], edges = [], links = [], files = [], failures = [], missing = [], controls = [];
const nodeByPath = new Map();
let byteTotal = 0;
function check() {
  if (Date.now() - started > caps.ms || nodes.length > caps.nodes || edges.length > caps.edges || files.length > caps.files || byteTotal > caps.bytes) throw new Error('inventory budget exceeded');
}
function safe(p) {
  const normalized = path.resolve(p);
  if (!within(normalized, deps)) throw new Error('source path escape: ' + rel(normalized));
  let current = deps;
  for (const piece of path.relative(deps, normalized).split(path.sep).filter(Boolean)) {
    current = path.join(current, piece);
    if (!fs.existsSync(current)) return null;
    const st = fs.lstatSync(current);
    if (st.isSymbolicLink()) {
      const target = path.resolve(path.dirname(current), fs.readlinkSync(current));
      if (!within(target, store)) throw new Error('link target outside virtual store: ' + rel(current));
      links.push({ entry: rel(current), target: rel(target), kind: 'lstat-symbolic-link/junction' });
      const resolved = fs.realpathSync(current);
      if (!within(resolved, store)) throw new Error('resolved link escape: ' + rel(current));
      current = resolved;
    }
  }
  const result = fs.realpathSync(normalized);
  if (!within(result, deps)) throw new Error('realpath outside source root');
  return result;
}
function recordFile(p, nodeId = null) {
  check();
  const before = fs.statSync(p, { bigint: true });
  const bytes = fs.readFileSync(p);
  const after = fs.statSync(p, { bigint: true });
  if (before.ino !== after.ino || before.dev !== after.dev || before.size !== after.size || before.mtimeNs !== after.mtimeNs || before.ctimeNs !== after.ctimeNs) throw new Error('source mutation during read: ' + rel(p));
  byteTotal += bytes.length;
  const record = { path: rel(p), node: nodeId, size: bytes.length, sha256: digest(bytes),
    dev: String(after.dev), ino: String(after.ino), nlink: String(after.nlink),
    mtimeNs: String(after.mtimeNs), ctimeNs: String(after.ctimeNs), birthtimeNs: String(after.birthtimeNs), mode: String(after.mode) };
  (nodeId === null ? controls : files).push(record);
  return bytes;
}
function contents(node, dir, depth = 0) {
  if (depth > caps.depth) throw new Error('source depth budget exceeded');
  for (const name of fs.readdirSync(dir).sort()) {
    if (name === 'node_modules') continue; // Edges are accounted by resolution, not recursive link traversal.
    if (/^(\.env.*|\.git|\.cache|\.next|out)$/i.test(name)) throw new Error('unexpected excluded package content: ' + rel(path.join(dir, name)));
    const p = path.join(dir, name), st = fs.lstatSync(p);
    if (st.isSymbolicLink()) { const target = safe(p); failures.push({ code: 'PACKAGE_CONTENT_LINK', node: node.id, entry: rel(p), target: target && rel(target) }); continue; }
    if (st.isDirectory()) contents(node, p, depth + 1);
    else if (st.isFile()) recordFile(p, node.id);
    else throw new Error('unsupported special file: ' + rel(p));
  }
}
function add(p, reason) {
  const physical = safe(p);
  if (!physical || !fs.existsSync(path.join(physical, 'package.json'))) return null;
  if (nodeByPath.has(physical.toLowerCase())) return nodeByPath.get(physical.toLowerCase());
  const pkg = JSON.parse(fs.readFileSync(path.join(physical, 'package.json'), 'utf8'));
  const id = 'n' + String(nodes.length).padStart(3, '0');
  const node = { id, source: rel(physical), name: pkg.name, version: pkg.version, reason,
    virtualInstance: within(physical, store) ? path.relative(store, physical).split(path.sep)[0] : null,
    dependencies: pkg.dependencies || {}, optionalDependencies: pkg.optionalDependencies || {},
    peers: pkg.peerDependencies || {}, peerMeta: pkg.peerDependenciesMeta || {},
    bin: pkg.bin || null, exports: pkg.exports ?? null, imports: pkg.imports ?? null,
    main: pkg.main ?? null, moduleType: pkg.type ?? null, os: pkg.os ?? null, cpu: pkg.cpu ?? null };
  nodes.push(node); nodeByPath.set(physical.toLowerCase(), id); check();
  contents(node, physical);
  return id;
}
function lookup(from, name) {
  if (!/^(@[^/]+\/)?[^/]+$/.test(name)) throw new Error('non-bare dependency key');
  let dir = path.join(repo, from.source);
  const candidates = [];
  while (within(dir, path.join(repo, 'frontend'))) {
    if (path.basename(dir) !== 'node_modules') {
      const p = path.join(dir, 'node_modules', name);
      candidates.push(rel(p));
      if (within(p, deps) && fs.existsSync(p)) return { target: add(p, 'dependency'), entry: rel(p), candidates };
    }
    const parent = path.dirname(dir); if (parent === dir) break; dir = parent;
  }
  return { target: null, entry: null, candidates };
}
const rootPkg = JSON.parse(recordFile(path.join(repo, 'frontend/package.json')).toString('utf8'));
for (const p of ['frontend/node_modules/.pnpm/lock.yaml', 'frontend/node_modules/.modules.yaml', 'frontend/package-lock.json', 'AGENTS.md', '.orchestration/handoffs/CR-DESKTOP-001-export-pin-copy-disposition-10.md']) recordFile(path.join(repo, p));
for (const [p, expected] of [['frontend/node_modules/.pnpm/lock.yaml', '3ead58a377d1728351dc23bde6bcc6c64c666de020cf213c69c2ec08b2701d18'], ['frontend/node_modules/.modules.yaml', '41f81f64cf5dc35d28f28f9f126a0afce116bb357e4a5756192107c3f3ee6653']]) {
  if (controls.find(x => x.path === p)?.sha256 !== expected) throw new Error('PM pin mismatch');
}
const roots = [];
try {
  for (const [name, range] of Object.entries({ ...rootPkg.dependencies, ...rootPkg.devDependencies }).sort()) {
    const id = add(path.join(deps, name), 'frontend declared importer root');
    roots.push({ name, requested: range, node: id, entry: rel(path.join(deps, name)) });
    if (!id) failures.push({ code: 'MISSING_IMPORTER_ROOT', name });
  }
  for (let i = 0; i < nodes.length; i++) {
    const node = nodes[i];
    const names = new Set([...Object.keys(node.dependencies), ...Object.keys(node.optionalDependencies), ...Object.keys(node.peers)]);
    for (const name of [...names].sort()) {
      const optional = Object.hasOwn(node.optionalDependencies, name) || node.peerMeta[name]?.optional === true;
      const result = lookup(node, name);
      const edge = { from: node.id, name, requiredRange: node.optionalDependencies[name] ?? node.dependencies[name] ?? node.peers[name],
        peer: Object.hasOwn(node.peers, name), optional, ...result };
      edges.push(edge); check();
      if (!result.target) { missing.push(edge); if (!optional) failures.push({ code: 'MISSING_REQUIRED_EDGE', from: node.id, name }); }
    }
  }
} catch (error) { failures.push({ code: 'COLLECTOR_STOP', reason: String(error) }); }

const wrappers = [];
const binDir = path.join(deps, '.bin');
for (const stem of ['next', 'tsc', 'tsserver']) for (const ext of ['', '.cmd', '.ps1']) {
  const p = path.join(binDir, stem + ext);
  if (!fs.existsSync(p)) { wrappers.push({ path: rel(p), exists: false }); continue; }
  if (fs.lstatSync(p).isSymbolicLink()) { wrappers.push({ path: rel(p), link: true, target: fs.readlinkSync(p) }); continue; }
  const bytes = recordFile(p); wrappers.push({ path: rel(p), exists: true,
    text: bytes.length <= 16384 ? bytes.toString('utf8') : 'OVERSIZE', sha256: digest(bytes) });
}
// Tarjan SCC: graph traversal only, no package imports.
let index = 0; const indices = new Map(), low = new Map(), active = new Set(), stack = [], components = [];
function visit(id) {
  indices.set(id, index); low.set(id, index++); stack.push(id); active.add(id);
  for (const edge of edges.filter(e => e.from === id && e.target)) {
    if (!indices.has(edge.target)) { visit(edge.target); low.set(id, Math.min(low.get(id), low.get(edge.target))); }
    else if (active.has(edge.target)) low.set(id, Math.min(low.get(id), indices.get(edge.target)));
  }
  if (low.get(id) === indices.get(id)) { const component = []; let x; do { x = stack.pop(); active.delete(x); component.push(x); } while (x !== id); components.push(component.sort()); }
}
for (const node of nodes) if (!indices.has(node.id)) visit(node.id);
const cycles = components.filter(c => c.length > 1 || edges.some(e => e.from === c[0] && e.target === c[0]));
const changes = [];
for (const item of [...controls, ...files]) {
  const s = fs.statSync(path.join(repo, item.path), { bigint: true });
  if (String(s.ino) !== item.ino || String(s.dev) !== item.dev || Number(s.size) !== item.size || String(s.mtimeNs) !== item.mtimeNs || String(s.ctimeNs) !== item.ctimeNs || String(s.nlink) !== item.nlink) changes.push(item.path);
}
const result = { task: 'PLAN-DESKTOP-DEPENDENCY-COPY-001', cwd: repo, caps,
  roots, nodes, edges, cycles, missing, failures, wrappers,
  links: [...new Map(links.map(l => [l.entry, l])).values()].sort((a,b)=>a.entry.localeCompare(b.entry)),
  controls, sourceMetadataChanges: changes,
  summary: { nodes: nodes.length, edges: edges.length, files: files.length, bytes: files.reduce((s,f)=>s+f.size,0),
    controls: controls.length, cycleComponents: cycles.length, failures: failures.length, elapsedMs: Date.now() - started },
  execution: { collector: 'STATIC_FILESYSTEM_ONLY', copy: 'NOT_RUN', compiler: 'NOT_RUN', dependencyImport: 'NOT_RUN' } };
fs.writeFileSync(path.join(output, 'graph.json'), JSON.stringify(result, null, 2) + '\n');
fs.writeFileSync(path.join(output, 'files.json'), JSON.stringify(files, null, 2) + '\n');
console.log(JSON.stringify({ ...result.summary, cycles, failures, sourceMetadataChanges: changes }, null, 2));

// Parser limited to the already pinned lock's importer/snapshot scalar maps.
// It is not a general YAML parser and never evaluates dependency code.
import fs from 'node:fs';
import path from 'node:path';
const dir = '.orchestration/reports/PLAN-DESKTOP-DEPENDENCY-COPY-001-04';
const graph = JSON.parse(fs.readFileSync(path.join(dir, 'graph.json'), 'utf8'));
const text = fs.readFileSync('frontend/node_modules/.pnpm/lock.yaml', 'utf8');
const scalar = value => value.startsWith("'") && value.endsWith("'") ? value.slice(1, -1).replaceAll("''", "'") : value;
const importers = {}, snapshots = new Map();
let section = '', rootName = '', snapshot = null, kind = '';
for (const line of text.split(/\r?\n/)) {
  if (/^\S/.test(line)) { section = line.split(':')[0]; snapshot = null; }
  if (section === 'importers') {
    const key = line.match(/^      (.+):$/);
    if (key) rootName = scalar(key[1]);
    const version = line.match(/^        version: (.+)$/);
    if (version) importers[rootName] = scalar(version[1]);
  }
  if (section === 'snapshots') {
    const key = line.match(/^  (\S.*):(?: \{\})?$/);
    if (key) { snapshot = { key: scalar(key[1]), dependencies: {}, optionalDependencies: {} }; snapshots.set(snapshot.key, snapshot); kind = ''; }
    const map = line.match(/^    (dependencies|optionalDependencies):$/);
    if (map) kind = map[1];
    else if (/^    \S/.test(line)) kind = '';
    const pair = line.match(/^      (.+?): (.+)$/);
    if (snapshot && kind && pair) snapshot[kind][scalar(pair[1])] = scalar(pair[2]);
  }
}
const assigned = new Map(), queue = [], conflicts = [], checks = [], skipped = [];
function assign(node, key) {
  if (!snapshots.has(key)) { conflicts.push({ code: 'MISSING_LOCK_SNAPSHOT', node, key }); return; }
  if (assigned.has(node) && assigned.get(node) !== key) { conflicts.push({ code: 'MULTIPLE_LOCK_CONTEXTS_FOR_INSTANCE', node, existing: assigned.get(node), key }); return; }
  if (!assigned.has(node)) { assigned.set(node, key); queue.push(node); }
}
for (const root of graph.roots) if (root.node) assign(root.node, root.name + '@' + importers[root.name]);
for (let i = 0; i < queue.length; i++) {
  const from = queue[i], snap = snapshots.get(assigned.get(from));
  for (const [name, value] of Object.entries({ ...snap.dependencies, ...snap.optionalDependencies })) {
    const edge = graph.edges.find(e => e.from === from && e.name === name);
    if (!edge?.target) {
      const optional = Object.hasOwn(snap.optionalDependencies, name);
      skipped.push({ from, name, value, optional, observedAbsent: !!edge && !edge.target });
      if (!optional) conflicts.push({ code: 'LOCK_EDGE_NOT_OBSERVED', from, name, value });
      continue;
    }
    const target = graph.nodes.find(n => n.id === edge.target), expected = name + '@' + value;
    checks.push({ from, name, to: target.id, expectedSnapshot: expected,
      observedVersion: target.version, virtualInstance: target.virtualInstance });
    if (value.split('(')[0] !== target.version) conflicts.push({ code: 'LOCK_VERSION_MISMATCH', from, name, value, observed: target.version });
    assign(target.id, expected);
  }
}
const unbound = graph.nodes.filter(n => !assigned.has(n.id)).map(n => ({ node: n.id, name: n.name, version: n.version, source: n.source }));
const result = { importer: '.', lockfileVersion: '9.0', parserScope: 'pinned scalar importer/snapshot maps only',
  contexts: [...assigned].map(([node, snapshotKey]) => ({ node, snapshotKey, virtualInstance: graph.nodes.find(n => n.id === node).virtualInstance })),
  checks, skipped, unbound, conflicts,
  summary: { assigned: assigned.size, observedNodes: graph.nodes.length, checks: checks.length, skipped: skipped.length, unbound: unbound.length, conflicts: conflicts.length },
  result: conflicts.length || unbound.length ? 'INCOMPLETE' : 'DECLARED_LOCK_EDGE_BINDING_MATCH' };
fs.writeFileSync(path.join(dir, 'lock-binding.json'), JSON.stringify(result, null, 2) + '\n');
console.log(JSON.stringify({ ...result.summary, result: result.result, firstConflicts: conflicts.slice(0, 10), unbound: unbound.slice(0, 5) }, null, 2));

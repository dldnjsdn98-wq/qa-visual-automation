// Static graph-only candidate projection. Does not copy files, resolve/import
// package code, make links, or create any destination tree.
import fs from 'node:fs';
import path from 'node:path';
const dir = '.orchestration/reports/PLAN-DESKTOP-DEPENDENCY-COPY-001-04';
const graph = JSON.parse(fs.readFileSync(path.join(dir, 'graph.json'), 'utf8'));
const files = JSON.parse(fs.readFileSync(path.join(dir, 'files.json'), 'utf8'));
const caps = { occurrences: 512, files: 80000, bytes: 4 * 1024 ** 3, pathChars: 240, depth: 24, ms: 60000 };
const started = Date.now(), placements = new Map(), decisions = [], conflicts = [];
const byNode = new Map(graph.nodes.map(n => [n.id, n]));
const plannedPrefix = 'C:/Dev/qa-visual-automation/.pytest_cache/desktop-export-04/<uuid>/ui/';
function lookup(consumer, name) {
  let current = consumer;
  while (current === '.' || current.startsWith('node_modules')) {
    if (path.posix.basename(current) !== 'node_modules') {
      const slot = path.posix.join(current, 'node_modules', name);
      if (placements.has(slot)) return { slot, node: placements.get(slot).node };
    }
    if (current === '.') break;
    current = path.posix.dirname(current);
  }
  return null;
}
function place(slot, node, ancestry) {
  if (placements.has(slot)) {
    if (placements.get(slot).node !== node) conflicts.push({ code: 'OCCURRENCE_COLLISION', slot, node, existing: placements.get(slot).node });
    return;
  }
  placements.set(slot, { node, slot, ancestry });
}
for (const root of graph.roots) if (root.node) place('node_modules/' + root.name, root.node, []);
try {
  for (const occurrence of placements.values()) {
    if (placements.size > caps.occurrences || Date.now() - started > caps.ms) throw new Error('projection resource cap exceeded');
    for (const edge of graph.edges.filter(e => e.from === occurrence.node && e.target)) {
      const existing = lookup(occurrence.slot, edge.name);
      if (existing?.node === edge.target) {
        decisions.push({ consumer: occurrence.slot, edge, disposition: 'REUSE_EXISTING_EXACT_CANDIDATE', destination: existing.slot }); continue;
      }
      if ([...occurrence.ancestry, occurrence.node].includes(edge.target)) {
        conflicts.push({ code: 'UNRESOLVED_CYCLE', consumer: occurrence.slot, edge, shadow: existing }); continue;
      }
      const slot = occurrence.slot + '/node_modules/' + edge.name;
      if (plannedPrefix.length + slot.length > caps.pathChars || occurrence.ancestry.length >= caps.depth) {
        conflicts.push({ code: 'DESTINATION_PATH_OR_DEPTH_CAP', consumer: occurrence.slot, edge, slot }); continue;
      }
      place(slot, edge.target, [...occurrence.ancestry, occurrence.node]);
      decisions.push({ consumer: occurrence.slot, edge, disposition: 'PHYSICAL_CHILD_PROPOSED', destination: slot });
    }
  }
} catch (error) { conflicts.push({ code: 'PROJECTION_STOP', reason: String(error) }); }
// Re-evaluate every edge against the final, not placement-order, tree.
for (const occurrence of placements.values()) for (const edge of graph.edges.filter(e => e.from === occurrence.node)) {
  const actual = lookup(occurrence.slot, edge.name);
  if (edge.target && actual?.node !== edge.target) conflicts.push({ code: 'FINAL_EDGE_MISMATCH', consumer: occurrence.slot, edge, actual });
  if (!edge.target && actual) conflicts.push({ code: 'OPTIONAL_ABSENCE_CHANGED', consumer: occurrence.slot, edge, actual });
}
const duplicates = graph.nodes.map(node => ({ node: node.id, name: node.name,
  source: node.source, occurrences: [...placements.values()].filter(p => p.node === node.id).map(p => p.slot) })).filter(x => x.occurrences.length > 1);
for (const duplicate of duplicates) conflicts.push({ code: 'SHARED_SOURCE_INSTANCE_SPLIT', ...duplicate });
let proposedFiles = 0, proposedBytes = 0;
const filePlans = [];
for (const occurrence of placements.values()) {
  const node = byNode.get(occurrence.node);
  for (const file of files.filter(f => f.node === occurrence.node)) {
    const suffix = file.path.slice(node.source.length + 1), destination = occurrence.slot + '/' + suffix;
    filePlans.push({ source: file.path, sourceNode: occurrence.node, destination,
      size: file.size, sha256: file.sha256 }); proposedFiles++; proposedBytes += file.size;
    if (plannedPrefix.length + destination.length > caps.pathChars) conflicts.push({ code: 'PAYLOAD_PATH_CAP', destination });
  }
}
if (proposedFiles > caps.files || proposedBytes > caps.bytes) conflicts.push({ code: 'COPY_BYTES_OR_FILES_CAP', proposedFiles, proposedBytes });
const result = { strategy: 'Explicit importer placements + consumer-local exact children; existing candidate reuse only on exact node identity; no implicit hoist',
  caps, plannedPrefix, placements: [...placements.values()], decisions, duplicates, conflicts,
  summary: { occurrences: placements.size, proposedFiles, proposedBytes, duplicateInstances: duplicates.length, conflicts: conflicts.length },
  result: conflicts.length || graph.failures.length || graph.sourceMetadataChanges.length ? 'NO_GO_FOR_THIS_PROJECTION' : 'UNKNOWN_FULL_RESOLVER_AND_IDENTITY_PROOF_NOT_CLOSED',
  materialization: 'NOT_RUN' };
fs.writeFileSync(path.join(dir, 'projection.json'), JSON.stringify(result, null, 2) + '\n');
fs.writeFileSync(path.join(dir, 'proposed-files.json'), JSON.stringify(filePlans, null, 2) + '\n');
console.log(JSON.stringify({ ...result.summary, result: result.result,
  conflictCodes: [...new Set(conflicts.map(c => c.code))], firstConflicts: conflicts.slice(0, 8) }, null, 2));

import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
const repo = process.cwd();
const dir = path.join(repo, '.orchestration/reports/PROOF-DESKTOP-EXPORT-001-04');
const sha = b => crypto.createHash('sha256').update(b).digest('hex');
const failures = [], preserved = [];
const before = JSON.parse(fs.readFileSync(path.join(dir, 'source-before.json'), 'utf8'));
for (const item of before.filter(x => x.path.startsWith('frontend/'))) {
  const full = path.join(repo, item.path), s = fs.statSync(full, { bigint: true });
  const checks = { size: String(s.size), mtimeNs: String(s.mtimeNs), ctimeNs: String(s.ctimeNs),
    birthtimeNs: String(s.birthtimeNs), dev: String(s.dev), ino: String(s.ino),
    nlink: String(s.nlink), mode: String(s.mode), sha256: sha(fs.readFileSync(full)) };
  const same = Object.entries(checks).every(([k, v]) => item[k] === v);
  preserved.push({ path: item.path, match: same });
  if (!same) failures.push('changed original: ' + item.path);
}
const markdown = [
  '.orchestration/reports/PROOF-DESKTOP-EXPORT-001-04.md',
  '.orchestration/handoffs/PROOF-DESKTOP-EXPORT-001-04.md',
  '.orchestration/reports/PROOF-DESKTOP-EXPORT-001-04/commands.md',
];
for (const file of markdown) {
  const text = fs.readFileSync(path.join(repo, file), 'utf8');
  if (text.split(/\r?\n/).some(line => /[ \t]+$/.test(line))) failures.push('trailing whitespace: ' + file);
  if (text.split(/\r?\n/).filter(line => /^```/.test(line)).length % 2) failures.push('unbalanced fences: ' + file);
}
const preflight = JSON.parse(fs.readFileSync(path.join(dir, 'preflight.json'), 'utf8'));
if (fs.existsSync(preflight.plannedUi)) failures.push('unexpected UI copy');
const validation = { originalFrontendMetadata: preserved, originalFrontendFiles: preserved.length,
  originalFrontendPreserved: preserved.every(p => p.match), markdownChecks: 'whitespace and code fences',
  noUiCopy: !fs.existsSync(preflight.plannedUi), failures, result: failures.length ? 'FAIL' : 'PASS',
  productTests: 'NOT_RUN', typecheck: 'NOT_RUN', export: 'NOT_RUN' };
fs.writeFileSync(path.join(dir, 'validation.json'), JSON.stringify(validation, null, 2) + '\n');
const entries = fs.readdirSync(dir).filter(n => n !== 'evidence-manifest.json').sort().map(name => {
  const bytes = fs.readFileSync(path.join(dir, name));
  return { file: name, size: bytes.length, sha256: sha(bytes) };
});
fs.writeFileSync(path.join(dir, 'evidence-manifest.json'), JSON.stringify({task:'PROOF-DESKTOP-EXPORT-001', entries}, null, 2) + '\n');
console.log(JSON.stringify({result:validation.result, originalFrontendFiles:preserved.length,
  failures, evidenceFiles:entries.length, manifestSha256:sha(fs.readFileSync(path.join(dir,'evidence-manifest.json')))}, null, 2));
process.exitCode = failures.length ? 1 : 0;

// Source build only. No download, native compilation, provisioning or application launch.
import { createRequire } from "node:module";
import { readFileSync, existsSync, mkdirSync, renameSync, copyFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, resolve } from "node:path";
const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const read = path => JSON.parse(readFileSync(path, "utf8"));
const policy = read(resolve(root, "bootstrap/trust-policy.json"));
if (policy.schema_version !== 1 || policy.profile !== "closed-startup/1" || policy.production_build_and_launch_authorized !== true ||
  !policy.tuf_root_anchor || !policy.publisher_constraints || !policy.custodian || !policy.root_location_policy) {
  throw new Error("Desktop trust policy is unconfigured; production build prohibited");
}
// Installed V/native pinning remain03's authority; this public gate is not a verifier.
const native = resolve(root, "native/build/Release/qa_b_startup_peer.node");
if (!existsSync(native)) throw new Error("Qualified prebuilt peer addon is unavailable; no native build fallback");
const load = createRequire(import.meta.url);
const pkg = read(resolve(root, "package.json"));
const compilerRoot = resolve(root, "../frontend/node_modules/typescript");
if (read(resolve(compilerRoot, "package.json")).version !== pkg.qaBuildTools.typescript) throw new Error("Compiler version mismatch");
const ts = load(compilerRoot);
const configPath = resolve(root, "tsconfig.json");
const config = ts.readConfigFile(configPath, ts.sys.readFile);
if (config.error) throw new Error("Invalid desktop compiler configuration");
const parsed = ts.parseJsonConfigFileContent(config.config, ts.sys, root);
const program = ts.createProgram(parsed.fileNames, parsed.options);
const diagnostics = [...parsed.errors, ...ts.getPreEmitDiagnostics(program)];
if (diagnostics.length) throw new Error(ts.formatDiagnosticsWithColorAndContext(diagnostics, {
  getCanonicalFileName: name => name, getCurrentDirectory: () => root, getNewLine: () => "\n",
}));
if (program.emit().emitSkipped) throw new Error("Desktop source emit failed");
renameSync(resolve(root, "dist/main/index.js"), resolve(root, "dist/main/index.cjs"));
renameSync(resolve(root, "dist/preload/index.js"), resolve(root, "dist/preload/index.cjs"));
mkdirSync(resolve(root, "dist/native"), { recursive: true });
copyFileSync(native, resolve(root, "dist/native/qa_b_startup_peer.node"));

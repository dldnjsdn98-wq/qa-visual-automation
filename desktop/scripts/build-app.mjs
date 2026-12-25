// Local Electron app shell build only. Preserves closed-startup/1 build.mjs without native addon or trust-policy gate.
import { createRequire } from "node:module";
import { existsSync, readFileSync, renameSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, resolve } from "node:path";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const load = createRequire(import.meta.url);
const compilerRoot = resolve(root, "../frontend/node_modules/typescript");
if (!existsSync(compilerRoot)) {
  throw new Error("Sibling frontend TypeScript compiler not found at ../frontend/node_modules/typescript");
}

const ts = load(compilerRoot);
const configPath = resolve(root, "tsconfig.json");
const config = ts.readConfigFile(configPath, ts.sys.readFile);
if (config.error) {
  throw new Error("Invalid desktop tsconfig.json");
}

const parsed = ts.parseJsonConfigFileContent(config.config, ts.sys, root);
const entryNames = ["main/app.ts", "main/runtime-supervisor.ts", "preload/app.ts"];
const targetEntries = new Set(entryNames.map(name => resolve(root, name).toLowerCase()));
const appFiles = parsed.fileNames.filter(file => targetEntries.has(resolve(file).toLowerCase()));
if (appFiles.length !== entryNames.length) {
  throw new Error(`Expected ${entryNames.join(", ")} in desktop tsconfig.json, found: ${appFiles.join(", ")}`);
}

const program = ts.createProgram(appFiles, parsed.options);
const diagnostics = [...parsed.errors, ...ts.getPreEmitDiagnostics(program)];
if (diagnostics.length) {
  throw new Error(ts.formatDiagnosticsWithColorAndContext(diagnostics, {
    getCanonicalFileName: name => name,
    getCurrentDirectory: () => root,
    getNewLine: () => "\n",
  }));
}

const emitResult = program.emit();
if (emitResult.emitSkipped) {
  throw new Error("Desktop app shell emit failed");
}

for (const rel of ["dist/main/runtime-supervisor", "dist/main/app", "dist/preload/app"]) {
  const jsPath = resolve(root, `${rel}.js`);
  const cjsPath = resolve(root, `${rel}.cjs`);
  if (!existsSync(jsPath)) {
    throw new Error(`Expected emitted file missing: ${jsPath}`);
  }
  renameSync(jsPath, cjsPath);
  if (rel === "dist/main/app") {
    // Node CommonJS resolution does not try the .cjs extension: point the sibling require at the renamed file.
    const source = readFileSync(cjsPath, "utf8");
    const pattern = /require\((["'])\.\/runtime-supervisor\1\)/g;
    if (!pattern.test(source)) {
      throw new Error("Expected require(\"./runtime-supervisor\") in emitted dist/main/app.js");
    }
    writeFileSync(cjsPath, source.replace(pattern, "require(\"./runtime-supervisor.cjs\")"), "utf8");
  }
  if (rel === "dist/preload/app") {
    const source = readFileSync(cjsPath, "utf8");
    if (/require\((["'])\.{1,2}\//.test(source)) {
      throw new Error("Sandboxed preload must not require local modules");
    }
    const wrapped = `(function(exports){\n${source}\n})(typeof exports === "object" && exports !== null ? exports : {});\n`;
    writeFileSync(cjsPath, wrapped, "utf8");
  }
}

console.log("Built desktop app shell: dist/main/app.cjs, dist/main/runtime-supervisor.cjs, dist/preload/app.cjs");

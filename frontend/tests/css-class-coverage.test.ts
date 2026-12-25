// @vitest-environment node
import { readdirSync, readFileSync } from "node:fs";
import { join, relative } from "node:path";
import ts from "typescript";
import { expect, it } from "vitest";

const ROOT = join(__dirname, "..");

function tsxFiles(dir: string): string[] {
  return readdirSync(dir, { withFileTypes: true }).flatMap(entry => {
    const path = join(dir, entry.name);
    return entry.isDirectory() ? tsxFiles(path) : entry.name.endsWith(".tsx") ? [path] : [];
  });
}

interface ClassToken { name: string; prefix: boolean; where: string }

/** Class names a `className` expression can produce. `mode-${x}` becomes the prefix token `mode-`; conditions are skipped. */
function collect(node: ts.Node, where: string, out: ClassToken[]): void {
  const push = (text: string, prefix = false) => { if (text) out.push({ name: text, prefix, where }); };
  if (ts.isStringLiteralLike(node)) node.text.split(/\s+/).forEach(t => push(t));
  else if (ts.isTemplateExpression(node)) {
    const literals = [node.head.text, ...node.templateSpans.map(span => span.literal.text)];
    literals.forEach((text, index) => {
      const tokens = text.split(/\s+/);
      const gluedToNext = index < literals.length - 1 && !/\s$/.test(text) && text !== "";
      // Text glued behind an interpolation (`${a}-${b}`) only continues a dynamic name; it is not a class by itself.
      if (index > 0 && !/^\s/.test(text)) tokens.shift();
      tokens.forEach((t, i) => push(t, gluedToNext && i === tokens.length - 1));
    });
    node.templateSpans.forEach(span => collect(span.expression, where, out));
  } else if (ts.isConditionalExpression(node)) { collect(node.whenTrue, where, out); collect(node.whenFalse, where, out); }
  else if (ts.isBinaryExpression(node)) {
    if (node.operatorToken.kind !== ts.SyntaxKind.AmpersandAmpersandToken) collect(node.left, where, out);
    collect(node.right, where, out);
  } else if (ts.isParenthesizedExpression(node) || ts.isJsxExpression(node)) { if (node.expression) collect(node.expression, where, out); }
}

it("defines every static JSX className in globals.css", () => {
  const css = readFileSync(join(ROOT, "app/globals.css"), "utf8").replace(/\/\*[\s\S]*?\*\//g, "");
  const defined = new Set([...css.matchAll(/\.(-?[A-Za-z_][\w-]*)/g)].map(m => m[1]));
  const tokens: ClassToken[] = [];
  for (const file of [...tsxFiles(join(ROOT, "components")), ...tsxFiles(join(ROOT, "app"))]) {
    const source = ts.createSourceFile(file, readFileSync(file, "utf8"), ts.ScriptTarget.Latest, true, ts.ScriptKind.TSX);
    const visit = (node: ts.Node) => {
      if (ts.isJsxAttribute(node) && node.name.getText(source) === "className" && node.initializer) collect(node.initializer, relative(ROOT, file), tokens);
      ts.forEachChild(node, visit);
    };
    visit(source);
  }
  const missing = tokens.filter(t => (t.prefix ? ![...defined].some(name => name.startsWith(t.name)) : !defined.has(t.name)));
  expect(tokens.length).toBeGreaterThan(300);
  expect(missing.map(t => `${t.where}: ${t.name}${t.prefix ? "*" : ""}`)).toEqual([]);
});

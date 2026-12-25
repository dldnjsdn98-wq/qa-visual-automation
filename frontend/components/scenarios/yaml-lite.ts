/**
 * 카드 요약용 읽기 전용 YAML 부분집합 파서(외부 의존성 없음). 저장·실행 검증은 항상 백엔드(PyYAML)가 담당합니다.
 * 지원: 블록/플로우 매핑·목록, 따옴표·여러 줄 스칼라, `|`/`>` 블록, 주석, 앵커(&)와 별칭(*).
 * 미지원(태그, 병합 키, 복합 키, 다중 문서)은 추측하지 않고 오류를 던집니다.
 */
type Dict = Record<string, unknown>;

const NUMBER_RE = /^[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?$/;
const ESCAPES: Record<string, string> = { "0": "\0", a: "\x07", b: "\b", t: "\t", n: "\n", v: "\v", f: "\f", r: "\r", e: "\x1b", " ": " ", '"': '"', "/": "/", "\\": "\\", N: "\x85", _: "\xa0", L: "\u2028", P: "\u2029" };

const indentOf = (line: string) => line.length - line.trimStart().length;
const isBlank = (line: string) => /^\s*(?:#.*)?$/.test(line);
const isSeqItem = (text: string) => /^-(?:\s|$)/.test(text);
const stripComment = (text: string) => text.replace(/(?:^|\s+)#.*$/, "").trimEnd();
/** Split `key: rest` (plain or quoted key); null when the line is not a mapping entry. */
function splitKey(text: string): { rawKey: string; rest: string } | null {
  const quoted = /^(?:"(?:[^"\\]|\\.)*"|'(?:[^']|'')*')/.exec(text)?.[0];
  if (!quoted && (/^["'[\]{},#&*!|>%@`]/.test(text) || /^\?(?:\s|$)/.test(text))) return null;
  const from = quoted?.length ?? 0;
  const colon = text.slice(from).search(/:(?:\s|$)/);
  if (colon < 0) return null;
  const between = text.slice(from, from + colon);
  if (quoted ? between.trim() !== "" : /\s#/.test(between)) return null;
  return { rawKey: quoted ?? between.trimEnd(), rest: text.slice(from + colon + 1).trimStart() };
}
const newDict = (): Dict => Object.create(null) as Dict;

function resolvePlain(text: string): unknown {
  if (text === "" || text === "~" || /^null$/i.test(text)) return null;
  if (/^(?:true|yes|on)$/i.test(text)) return true;
  if (/^(?:false|no|off)$/i.test(text)) return false;
  return NUMBER_RE.test(text) ? Number(text) : text;
}

class YamlLiteParser {
  private readonly lines: string[];
  private readonly anchors = new Map<string, unknown>();
  private pos = 0;
  /** Inline cursor for flow collections and quoted scalars; lines are appended on demand. */
  private buf = "";
  private at = 0;

  constructor(content: string) {
    this.lines = content.replace(/^\uFEFF/, "").replace(/\r\n?/g, "\n").split("\n");
  }

  parse(): unknown {
    if (this.peek() && /^---\s*(?:#.*)?$/.test(this.lines[this.pos])) this.pos++;
    const value = this.peek() ? this.node(this.indent()) : null;
    if (this.peek() && !/^\.\.\.\s*$/.test(this.lines[this.pos])) this.fail("들여쓰기 또는 문법을 확인하세요.");
    return value;
  }

  private fail(reason: string): never {
    throw new Error(`YAML ${Math.min(this.pos + 1, this.lines.length)}번째 줄 근처: ${reason}`);
  }

  /** Move to the next meaningful line; false at the end of the document. */
  private peek(): boolean {
    while (this.pos < this.lines.length && isBlank(this.lines[this.pos])) this.pos++;
    if (this.pos >= this.lines.length) return false;
    if (/^ *\t/.test(this.lines[this.pos])) this.fail("들여쓰기에 탭 문자를 쓸 수 없습니다. 공백을 사용하세요.");
    return true;
  }
  private indent(): number { return indentOf(this.lines[this.pos]); }

  private node(indent: number): unknown {
    const text = this.lines[this.pos].slice(indent);
    if (isSeqItem(text)) return this.sequence(indent);
    if (splitKey(text)) return this.mapping(indent);
    return this.inline(text, indent - 1);
  }

  private sequence(indent: number): unknown[] {
    const items: unknown[] = [];
    while (this.peek() && this.indent() === indent && isSeqItem(this.lines[this.pos].slice(indent))) {
      const rest = this.lines[this.pos].slice(indent + 1);
      if (isBlank(rest)) {
        this.pos++;
        items.push(this.peek() && this.indent() > indent ? this.node(this.indent()) : null);
        continue;
      }
      const body = rest.trimStart();
      if (isSeqItem(body) || splitKey(body)) {
        // Compact nesting (`- name: a`): blank out the dash and parse the rest as a deeper block.
        const inner = indent + 1 + indentOf(rest);
        this.lines[this.pos] = " ".repeat(inner) + body;
        items.push(this.node(inner));
      } else items.push(this.value(body, indent, false));
    }
    return items;
  }

  private mapping(indent: number): Dict {
    const result = newDict();
    while (this.peek() && this.indent() >= indent) {
      const text = this.lines[this.pos].slice(indent);
      const entry = this.indent() === indent && !isSeqItem(text) ? splitKey(text) : null;
      if (!entry) this.fail("들여쓰기 또는 문법을 확인하세요.");
      if (entry.rawKey === "<<") this.fail("병합 키(<<)는 카드 요약에서 지원하지 않습니다.");
      const key = /^["']/.test(entry.rawKey) ? this.quotedText(entry.rawKey) : entry.rawKey;
      result[key] = this.value(entry.rest, indent, true);
    }
    return result;
  }

  /** Value after `key:` or `- `; `text` is the rest of the current line. */
  private value(text: string, parentIndent: number, allowSameIndentList: boolean): unknown {
    const anchor = /^&([^\s,[\]{}]+)(?:\s+|$)/.exec(text);
    if (anchor) {
      const value = this.value(text.slice(anchor[0].length), parentIndent, allowSameIndentList);
      this.anchors.set(anchor[1], value);
      return value;
    }
    if (isBlank(text)) {
      this.pos++;
      if (!this.peek()) return null;
      const indent = this.indent();
      const nested = indent > parentIndent || (allowSameIndentList && indent === parentIndent && isSeqItem(this.lines[this.pos].slice(indent)));
      return nested ? this.node(indent) : null;
    }
    const block = /^([|>])([-+0-9]*)\s*(?:#.*)?$/.exec(text);
    if (block) return this.blockScalar(block[1] === ">", block[2], parentIndent);
    return this.inline(text, parentIndent);
  }

  /** Flow collection, quoted scalar, alias or (possibly multi-line) plain scalar. */
  private inline(text: string, parentIndent: number): unknown {
    if (/^[[{"']/.test(text)) {
      this.buf = text;
      this.at = 0;
      const value = this.flowValue();
      if (!isBlank(this.buf.slice(this.at))) this.fail("값 뒤에 예상하지 못한 문자가 있습니다.");
      this.pos++;
      return value;
    }
    if (text.startsWith("*")) {
      const value = this.alias(stripComment(text).slice(1));
      this.pos++;
      return value;
    }
    if (/^[!|>%@`&]/.test(text)) this.fail("카드 요약에서 지원하지 않는 YAML 문법입니다.");
    const parts = [stripComment(text)];
    const commented = parts[0] !== text.trimEnd();
    if (/:(?:\s|$)/.test(parts[0])) this.fail("한 줄에 `이름: 값`이 두 번 나옵니다. 값에 콜론이 있으면 따옴표로 감싸세요.");
    this.pos++;
    while (!commented && this.peek() && this.indent() > parentIndent) {
      const next = stripComment(this.lines[this.pos].trim());
      if (/:(?:\s|$)/.test(next)) this.fail("들여쓰기 또는 문법을 확인하세요.");
      parts.push(next);
      this.pos++;
    }
    return parts.length > 1 ? parts.join(" ") : resolvePlain(parts[0]);
  }

  private blockScalar(folded: boolean, header: string, parentIndent: number): string {
    this.pos++;
    const body: string[] = [];
    while (this.pos < this.lines.length && (this.lines[this.pos].trim() === "" || indentOf(this.lines[this.pos]) > parentIndent)) body.push(this.lines[this.pos++]);
    const first = body.find(line => line.trim() !== "");
    const indent = first ? indentOf(first) : 0;
    const text = body.map(line => line.slice(indent)).join("\n").replace(/\n+$/, "");
    const folding = folded ? text.replace(/([^\n])\n(?=[^\n])/g, "$1 ") : text;
    return header.includes("-") || !text ? folding : `${folding}\n`;
  }

  private alias(name: string): unknown {
    if (!this.anchors.has(name)) this.fail(`별칭 *${name}의 원본을 찾을 수 없습니다.`);
    return this.anchors.get(name);
  }

  private more(): boolean {
    if (this.pos + 1 >= this.lines.length) return false;
    this.buf += `\n${this.lines[++this.pos]}`;
    return true;
  }

  private skipFlowSpace(): string {
    for (;;) {
      const gap = /^(?:\s|(?<=\s)#[^\n]*)*/.exec(this.buf.slice(this.at));
      this.at += gap ? gap[0].length : 0;
      if (this.at < this.buf.length) return this.buf[this.at];
      if (!this.more()) this.fail("괄호 [ ] { } 가 닫히지 않았습니다.");
    }
  }

  private flowValue(): unknown {
    const ch = this.skipFlowSpace();
    const anchor = ch === "&" ? /^&([^\s,[\]{}]+)/.exec(this.buf.slice(this.at)) : null;
    if (anchor) {
      this.at += anchor[0].length;
      const value = this.flowValue();
      this.anchors.set(anchor[1], value);
      return value;
    }
    if (ch === "[") return this.flowSequence();
    if (ch === "{") return this.flowMapping();
    if (ch === '"' || ch === "'") return this.quoted(ch);
    const plain = this.flowPlain();
    return plain.startsWith("*") ? this.alias(plain.slice(1)) : resolvePlain(plain);
  }

  /** Plain scalar inside [ ] or { }; it may wrap over several lines. */
  private flowPlain(): string {
    const parts: string[] = [];
    do {
      const rest = this.buf.slice(this.at);
      const end = rest.search(/[,[\]{}\n]|:(?=[\s,[\]{}]|$)|\s#/);
      const raw = end < 0 ? rest : rest.slice(0, end);
      this.at += raw.length;
      parts.push(raw.trim());
    } while (parts[parts.length - 1] !== "" && !/[,:[\]{}]/.test(this.skipFlowSpace()));
    const text = parts.join(" ").trim();
    if (/^[!&|>%@`]/.test(text)) this.fail("카드 요약에서 지원하지 않는 YAML 문법입니다.");
    return text;
  }

  private flowSequence(): unknown[] {
    const items: unknown[] = [];
    this.at++;
    while (this.skipFlowSpace() !== "]") {
      const before = this.at;
      items.push(this.flowValue());
      this.flowSeparator("]", before);
    }
    this.at++;
    return items;
  }

  private flowMapping(): Dict {
    const result = newDict();
    this.at++;
    for (let ch = this.skipFlowSpace(); ch !== "}"; ch = this.skipFlowSpace()) {
      const before = this.at;
      const key = ch === '"' || ch === "'" ? this.quoted(ch) : this.flowPlain();
      let value: unknown = null;
      if (this.skipFlowSpace() === ":") {
        this.at++;
        value = /[,}]/.test(this.skipFlowSpace()) ? null : this.flowValue();
      }
      result[key] = value;
      this.flowSeparator("}", before);
    }
    this.at++;
    return result;
  }

  private flowSeparator(close: string, before: number): void {
    const ch = this.skipFlowSpace();
    if (this.at === before || (ch !== "," && ch !== close)) this.fail("쉼표 또는 괄호 짝을 확인하세요.");
    if (ch === ",") this.at++;
  }

  private quoted(quote: string): string {
    let end = this.at + 1;
    for (;;) {
      if (end >= this.buf.length) {
        if (!this.more()) this.fail("따옴표가 닫히지 않았습니다.");
        continue;
      }
      if (quote === '"' && this.buf[end] === "\\") end += 2;
      else if (this.buf[end] !== quote) end++;
      else if (quote === "'" && this.buf[end + 1] === "'") end += 2;
      else break;
    }
    const raw = this.buf.slice(this.at, end + 1);
    this.at = end + 1;
    return this.quotedText(raw);
  }

  private quotedText(raw: string): string {
    const fold = (_: string, breaks: string) => (breaks.length > 1 ? breaks.slice(1) : " ");
    const body = raw.slice(1, -1).replace(/[ \t]*\n\s*/g, gap => "\n".repeat(gap.split("\n").length - 1));
    if (raw[0] === "'") return body.replace(/(\n+)/g, fold).replace(/''/g, "'");
    return body.replace(/\\(?:x([\da-fA-F]{2})|u([\da-fA-F]{4})|U([\da-fA-F]{8})|(\n+)|([^\n]))|(\n+)/g, (_all, x, u, big, joined, simple, breaks) => {
      if (breaks) return fold("", breaks);
      if (joined) return joined.slice(1);
      if (simple !== undefined) return ESCAPES[simple] ?? this.fail(`알 수 없는 이스케이프 문자 \\${simple}`);
      return String.fromCodePoint(parseInt(x ?? u ?? big, 16));
    });
  }
}

/** Parse the YAML subset used by scenario files; throws an Error with a Korean, line-numbered message when unsupported. */
export function parseYamlLite(content: string): unknown {
  return new YamlLiteParser(content).parse();
}

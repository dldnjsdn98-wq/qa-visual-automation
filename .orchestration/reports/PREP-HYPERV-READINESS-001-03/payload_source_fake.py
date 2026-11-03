"""NOT_RUN: bounded pure adapters for saved predicates and admission/caller.

Complete scoped bodies must match the restricted grammar before adaptation;
unknown statements, extra returns/throws and unmodeled stream consumers fail
closed. No PowerShell/JS is executed. Injected clocks/writers are pure callbacks.
SavedAdmission models only admission through the fixed caller's dispatch gate,
not selected-query execution, initialization, transport or native entry.
"""

import ast
import json
import re


FUNCTIONS = frozenset({"Test-ClockValue", "Test-ScalarAdmission", "Test-ReadAdmission",
                       "Enter-Read", "Check-LocalClock", "Write-ScalarRow", "Set-FirstError"})


class SourceContractError(ValueError):
    pass


def utf16_length(value):
    return len(value.encode("utf-16-le", "surrogatepass")) // 2


def _balanced(text, start, opening, closing):
    """Scan only a bounded function/condition, respecting quoted literals."""
    depth, quote, index = 0, None, start
    while index < len(text):
        char = text[index]
        if quote:
            if char == "`":
                index += 2
                continue
            if char == quote:
                if index + 1 < len(text) and text[index + 1] == quote:
                    index += 2
                    continue
                quote = None
        elif char in "\"'":
            quote = char
        elif char == opening:
            depth += 1
        elif char == closing:
            depth -= 1
            if depth == 0:
                return index
        index += 1
    raise SourceContractError("unclosed bounded condition/function")


def function_body(source, name):
    if name not in FUNCTIONS or len(source) > 150_000:
        raise SourceContractError("function/source outside adapter scope")
    matches = list(re.finditer(r"(?im)^\s*function\s+" + re.escape(name) + r"\b[^\r\n{]*\{", source))
    if len(matches) != 1:
        raise SourceContractError("required single admission function: " + name)
    start = source.index("{", matches[0].start())
    end = _balanced(source, start, "{", "}")
    body = source[start + 1:end]
    if len(body) > 20_000:
        raise SourceContractError("function exceeds adapter budget")
    return body


def _clean(source):
    """Only line comments and ordinary quoted literals; no PS escape syntax."""
    result, quote, index = [], None, 0
    while index < len(source):
        char = source[index]
        if char == "`" or source[index:index+2] in {"<#", "@'", '@"'}:
            raise SourceContractError("unsupported escape/comment/here-string")
        if quote:
            if char in "\r\n":
                raise SourceContractError("multiline literal outside bounded syntax")
            result.append(char)
            if char == quote:
                if index + 1 < len(source) and source[index+1] == quote:
                    result.append(quote)
                    index += 1
                else:
                    quote = None
        elif char in "\"'":
            quote = char
            result.append(char)
        elif char == "#":
            end = source.find("\n", index)
            index = len(source) if end == -1 else end
            result.append("\n")
            continue
        else:
            result.append(char)
        index += 1
    if quote:
        raise SourceContractError("unclosed source literal")
    return "".join(result)


def _compact(source):
    # Keep line/statement boundaries. Removing all whitespace would incorrectly
    # equate a saved `return` line with an unsupported `return if (...)` line.
    # Ignore indentation/blank/comment-only lines, never literal whitespace.
    source = _clean(source)
    lines = []
    for line in source.splitlines():
        tokens = re.findall(r"'(?:[^']|'')*'|\"(?:[^\"]|\"\")*\"|[^\s'\"]+", line)
        if tokens:
            lines.append(" ".join(tokens))
    return "\n".join(lines)


def _signature(source, name, parameters):
    matches = list(re.finditer(r"(?m)^\s*function\s+" + re.escape(name) + r"\b([^\r\n{]*)\{", source))
    if len(matches) != 1 or _compact(matches[0][1]) != _compact(parameters):
        raise SourceContractError("unsupported exact function signature: " + name)


def _condition_branches(body):
    # Consume every statement in order. Searching for isolated if/return anchors
    # would silently skip a leading unconditional return, throw or writer.
    body = _clean(body).strip()
    branches, cursor = [], 0
    while True:
        whitespace = re.match(r"\s*", body[cursor:])
        cursor += whitespace.end()
        match = re.match(r"if\s*\(", body[cursor:])
        if match is None:
            break
        start = cursor + match.end() - 1
        end = _balanced(body, start, "(", ")")
        tail = re.match(r"\s*\{", body[end + 1:])
        if tail is None:
            raise SourceContractError("non-block admission branch")
        block_start = end + 1 + tail.end() - 1
        block_end = _balanced(body, block_start, "{", "}")
        block = body[block_start + 1:block_end]
        literal = re.fullmatch(r"\s*return[ \t]+(?:'([^']*)'|\"([^\"]*)\"|(\$(?:true|false)))\s*;?\s*", block, re.IGNORECASE)
        if literal is None:
            raise SourceContractError("admission branch must return one literal")
        result = literal.group(1) if literal.group(1) is not None else literal.group(2)
        if literal.group(3):
            result = literal.group(3).lower() == "$true"
        branches.append((body[start + 1:end], result))
        cursor = block_end + 1
        if re.match(r"[ \t]*\r?\n", body[cursor:]) is None:
            raise SourceContractError("unsupported predicate statement boundary")
    if not branches:
        raise SourceContractError("no independently evaluable branches")
    final = re.fullmatch(r"\s*return[ \t]+(?:'([^']*)'|\"([^\"]*)\"|(\$(?:true|false)))\s*", body[cursor:])
    if final is None:
        raise SourceContractError("unsupported intervening statement/final return")
    last = final[3].lower() == "$true" if final[3] else (final[1] if final[1] is not None else final[2])
    return branches, last


_VAR = r"\$((?:script:)?[A-Za-z_][A-Za-z0-9_]*)"


def _translate(condition):
    if len(condition) > 2_000:
        raise SourceContractError("condition exceeds adapter budget")
    # PS -and/-or share precedence and group left; Python gives and priority.
    # The bounded grammar accepts one logical operator family per condition.
    # Reject mixtures even inside explicit groups, before any Python lowering;
    # existing saved predicates and writer inversions need no mixed grammar.
    unquoted = re.sub(r"'(?:[^']|'')*'|\"(?:[^\"]|\"\")*\"", "", condition)
    logical_operators = {item.lower() for item in re.findall(r"-(and|or)\b", unquoted, re.IGNORECASE)}
    if len(logical_operators) > 1:
        raise SourceContractError("mixed -and/-or outside bounded PS logical grammar")
    if '"' in condition:
        raise SourceContractError("double-quoted/interpolated conditions outside bounded syntax")
    for literal in re.finditer(r"'(?:[^']|'')*'", condition):
        if literal[0] not in {"'HYPERV-READINESS-001/r3/one'", r"'^[A-Za-z0-9_]{1,64}\z'"}:
            raise SourceContractError("condition literal outside bounded identity/label grammar")
    # Python == cannot stand in for PS implicit string coercion or uncased
    # string comparison. This saved subset uses -eq/-ne only for null/numbers.
    for equality in re.finditer(r"-(?:eq|ne)\s+([^\s()]+)", condition):
        left_literal = re.search(r"(?:\$null|\b[0-9]+)\s*$", condition[:equality.start()])
        if not re.fullmatch(r"\$null|[0-9]+", equality[1]) and left_literal is None:
            raise SourceContractError("unsupported PS implicit equality semantics")
    lexical = re.sub(r"'(?:[^']|'')*'|\"(?:[^\"]|\"\")*\"", "", condition)
    lexical = re.sub(r"\[long\]::MaxValue", "", lexical)
    lexical = re.sub(_VAR + r"(?:\.Length)?", "", lexical)
    lexical = re.sub(r"\[(?:long|string|int|bool)\]", "", lexical)
    lexical = re.sub(r"-(?:isnot|is|notmatch|match|ceq|cne|eq|ne|lt|le|gt|ge|and|or|not)\b", "", lexical)
    if re.search(r"[^0-9\s()]", lexical):
        raise SourceContractError("tokens outside restricted PS condition syntax")
    expression = condition
    expression = re.sub(_VAR + r"\s+-isnot\s+\[(long|string|int|bool)\]",
                        lambda m: "(not kind(" + m[1].replace(":", "_") + ", '" + m[2].lower() + "'))", expression, flags=re.I)
    expression = re.sub(_VAR + r"\s+-is\s+\[(long|string|int|bool)\]",
                        lambda m: "kind(" + m[1].replace(":", "_") + ", '" + m[2].lower() + "')", expression, flags=re.I)
    expression = re.sub(_VAR + r"\s+-(notmatch|match)\s+('(?:[^']|'')*')",
                        lambda m: ("(not " if m[2].lower() == "notmatch" else "(") + "match(" + m[1].replace(":", "_") + ", " + repr(m[3][1:-1].replace("''", "'")) + "))", expression, flags=re.I)
    expression = re.sub(_VAR + r"\.Length\b", lambda m: "units(" + m[1].replace(":", "_") + ")", expression, flags=re.I)
    expression = re.sub(r"\[long\]::MaxValue", "9223372036854775807", expression, flags=re.I)
    expression = re.sub(r"\$(null|true|false)\b", lambda m: {"null": "None", "true": "True", "false": "False"}[m[1].lower()], expression, flags=re.I)
    expression = re.sub(_VAR, lambda m: m[1].replace(":", "_"), expression)
    operators = {"-eq": "==", "-ne": "!=", "-ceq": "==", "-cne": "!=", "-lt": "<", "-le": "<=", "-gt": ">", "-ge": ">=", "-and": "and", "-or": "or", "-not": "not"}
    expression = re.sub(r"-(?:ceq|cne|eq|ne|lt|le|gt|ge|and|or|not)\b", lambda m: operators[m[0].lower()], expression, flags=re.I)
    try:
        tree = ast.parse(expression.strip(), mode="eval")
    except SyntaxError as exc:
        raise SourceContractError("unsupported exact source condition: " + condition) from exc
    if len(list(ast.walk(tree))) > 250:
        raise SourceContractError("expression exceeds node budget")
    _validate_expression(tree.body)
    return tree.body


def _validate_expression(node):
    """Validate even unreachable operands before evaluating any branch."""
    if isinstance(node, ast.Constant) and type(node.value) in {int, str, bool, type(None)}:
        return
    if isinstance(node, ast.Name):
        return
    if isinstance(node, ast.BoolOp) and isinstance(node.op, (ast.And, ast.Or)):
        for item in node.values:
            _validate_expression(item)
        return
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.Not, ast.USub)):
        _validate_expression(node.operand)
        return
    if isinstance(node, ast.Compare) and all(isinstance(op, (ast.Eq, ast.NotEq, ast.Lt, ast.LtE, ast.Gt, ast.GtE)) for op in node.ops):
        for item in [node.left, *node.comparators]:
            _validate_expression(item)
        return
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and not node.keywords:
        if node.func.id == "kind" and len(node.args) == 2 and isinstance(node.args[1], ast.Constant) and node.args[1].value in {"long", "int", "bool", "string"}:
            _validate_expression(node.args[0])
            return
        if node.func.id == "units" and len(node.args) == 1:
            _validate_expression(node.args[0])
            return
        if node.func.id == "match" and len(node.args) == 2 and isinstance(node.args[1], ast.Constant) and node.args[1].value == r"^[A-Za-z0-9_]{1,64}\z":
            _validate_expression(node.args[0])
            return
    raise SourceContractError("unsupported exact expression semantics: " + type(node).__name__)


def _kind(value, name):
    if name in {"long", "int"}:
        bits = 64 if name == "long" else 32
        return type(value) is int and -(2**(bits-1)) <= value <= 2**(bits-1) - 1
    if name == "string":
        return type(value) is str
    if name == "bool":
        return type(value) is bool
    raise SourceContractError("unsupported type")


def _evaluate(node, variables):
    if isinstance(node, ast.Constant) and type(node.value) in {int, str, bool, type(None)}:
        return node.value
    if isinstance(node, ast.Name):
        if node.id not in variables:
            raise SourceContractError("missing source variable: " + node.id)
        return variables[node.id]
    if isinstance(node, ast.BoolOp):
        if isinstance(node.op, ast.And):
            return all(_evaluate(item, variables) for item in node.values)
        if isinstance(node.op, ast.Or):
            return any(_evaluate(item, variables) for item in node.values)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
        return not _evaluate(node.operand, variables)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        return -_evaluate(node.operand, variables)
    if isinstance(node, ast.Subscript):
        container, key = _evaluate(node.value, variables), _evaluate(node.slice, variables)
        if type(container) not in {dict, list, tuple}:
            raise SourceContractError("unsupported source subscript")
        return container[key]
    if isinstance(node, ast.Compare):
        left = _evaluate(node.left, variables)
        for op, comparator in zip(node.ops, node.comparators):
            right = _evaluate(comparator, variables)
            if isinstance(op, ast.Eq):
                passed = left == right
            elif isinstance(op, ast.NotEq):
                passed = left != right
            elif isinstance(op, ast.Lt):
                passed = left < right
            elif isinstance(op, ast.LtE):
                passed = left <= right
            elif isinstance(op, ast.Gt):
                passed = left > right
            elif isinstance(op, ast.GtE):
                passed = left >= right
            else:
                raise SourceContractError("unsupported comparison")
            if not passed:
                return False
            left = right
        return True
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and not node.keywords:
        functions = {"kind": _kind, "units": utf16_length,
                     # .NET absolute end \z maps to Python absolute end \Z.
                     # This is a predicate-only translation, never a PS runtime.
                     "match": lambda value, pattern: type(value) is str and re.search(pattern.replace(r"\z", r"\Z"), value, re.ASCII) is not None}
        if node.func.id in functions:
            return functions[node.func.id](*[_evaluate(arg, variables) for arg in node.args])
    raise SourceContractError("node outside restricted predicate adapter: " + type(node).__name__)


class SavedPredicates:
    def __init__(self, source):
        self.source = source

    def decision(self, name, **variables):
        parameters = {
            "Test-ClockValue": "($now, $p0, $previous, $deadline)",
            "Test-ScalarAdmission": "($label, $value, $rowCount)",
            "Test-ReadAdmission": "($step, $next, $count, $identity, $stop, $writerOk, $priorOk)",
        }
        if name not in parameters:
            raise SourceContractError("not a saved predicate")
        _signature(self.source, name, parameters[name])
        body = function_body(self.source, name)
        environment = {key.replace(":", "_"): value for key, value in variables.items()}
        branches, final = _condition_branches(body)
        # Compile the full bounded program first, including later conditions.
        program = [(_translate(condition), literal) for condition, literal in branches]
        allowed = {item.strip().lstrip("$") for item in parameters[name][1:-1].split(",")}
        if set(environment) != allowed:
            raise SourceContractError("predicate arguments outside exact signature")
        results = {"Test-ClockValue": {"ALLOW", "LOCAL_CLOCK_ERROR", "LOCAL_TARGET_REACHED"},
                   "Test-ScalarAdmission": {"ALLOW", "LOCAL_WRITER_ERROR"},
                   "Test-ReadAdmission": {"ALLOW", "LOCAL_STATE_ERROR", "LOCAL_DENIED"}}
        if any(type(literal) is not str or literal not in results[name] for _, literal in program) or type(final) is not str or final not in results[name]:
            raise SourceContractError("unsupported predicate decision literal")
        for expression, _ in program:
            names = {node.id for node in ast.walk(expression) if isinstance(node, ast.Name)}
            if names - allowed - {"kind", "units", "match"}:
                raise SourceContractError("unsupported predicate variable")
        if name == "Test-ReadAdmission":
            if any(type(environment[key]) is not str for key in ("step", "next", "identity")) or type(environment["count"]) is not int or any(type(environment[key]) is not bool for key in ("stop", "writerOk", "priorOk")):
                raise SourceContractError("unsupported PS implicit read-state coercion")
        for expression, literal in program:
            if _evaluate(expression, environment):
                return literal
        return final


class ScriptedClock:
    """Deterministic ticks; exhaustion holds last value, never reads a clock."""
    def __init__(self, samples):
        self.samples = iter(samples)
        self.last = None
        self.calls = 0

    def __call__(self):
        self.calls += 1
        self.last = next(self.samples, self.last)
        if isinstance(self.last, Exception):
            raise self.last
        return self.last


class MutableClock:
    def __init__(self, now):
        self.now = now
        self.samples = []

    def __call__(self):
        self.samples.append(self.now)
        if isinstance(self.now, Exception):
            raise self.now
        return self.now


class CapturingWriter:
    def __init__(self):
        self.rows = []
        self.fail = False
        self.on_write = None

    def __call__(self, label, value):
        if self.fail:
            raise RuntimeError("injected serializer/normalizer/output failure")
        self.rows.append((label, value))
        if self.on_write:
            self.on_write(label, value)


# These complete bodies are accepted, not searched as anchors. Changes to any
# serializer/clock/error statement require a deliberate adapter revision.
_SUPPORT_BODIES = {
    "Set-FirstError": ("($errorId, $category, $code)", """
        if ($null -eq $script:primaryError) {
            $script:primaryError = $errorId
            $script:primaryCategory = $category
            $script:primaryCode = $code
        } else {
            $script:secondaryError = $errorId
        }
        $script:overall = 'ERROR'
        $script:stop = $true
    """),
    "Check-LocalClock": ("", """
        try { $now = [DateTime]::UtcNow.Ticks }
        catch {
            Set-FirstError ([string]$_.FullyQualifiedErrorId) 'LocalClock' ([string]$_.Exception.HResult)
            $script:stopReason = 'LOCAL_CLOCK_ERROR'
            return $false
        }
        $decision = Test-ClockValue $now $script:p0 $script:previous $script:deadline
        if ($decision -cne 'ALLOW') {
            $script:stop = $true
            $script:stopReason = $decision
            if ($decision -ceq 'LOCAL_CLOCK_ERROR') { Set-FirstError $decision 'LocalClock' $null }
            return $false
        }
        $script:previous = $now
        return $true
    """),
    "Write-ScalarRow": ("($label, $value)", """
        if (-not $script:writerOk) { return }
        try {
            if ((Test-ScalarAdmission $label $value $script:rows) -cne 'ALLOW') { throw 'LOCAL_WRITER_ERROR' }
            $encoded = ConvertTo-Json -InputObject $value -Compress -ErrorAction Stop
            if ($encoded -isnot [string]) { throw 'LOCAL_WRITER_ERROR' }
            $ascii = ''
            for ($i = 0; $i -lt $encoded.Length; $i++) {
                $unit = [int][char]$encoded[$i]
                if ($unit -gt 127) { $ascii += '\\u' + $unit.ToString('x4') }
                else { $ascii += [string][char]$encoded[$i] }
            }
            $script:rows++
            Write-Output -InputObject ($label + '=' + $ascii) -ErrorAction Stop
        } catch {
            Set-FirstError 'LOCAL_WRITER_ERROR' 'Writer' ([string]$_.FullyQualifiedErrorId)
            $script:writerOk = $false
            $script:stopReason = 'LOCAL_WRITER_ERROR'
        }
    """),
}

_ENTER_TEMPLATE = """
    $decision = Test-ReadAdmission $step $script:next $script:counts[$index] $script:identity $script:stop $script:writerOk $script:priorOk
    if ($decision -cne 'ALLOW') {
        $script:stop = $true
        if ($null -eq $script:stopReason) { $script:stopReason = $decision }
        if ($decision -ceq 'LOCAL_STATE_ERROR') { Set-FirstError $decision 'LocalState' $null }
        return
    }
    if (@PRE@) { return }
    Write-ScalarRow ($step + '_admission') 'INTENT_ONLY'
    if (@WRITER@) { return }
    if (@POST@) { return }
    $script:readAdmitted = $true
"""

_DENIAL_BLOCK = """
    for ($remaining = $index; $remaining -lt 3; $remaining++) {
        Write-NoStart $steps[$remaining] ([string]$script:stopReason)
    }
    break
"""

# Complete reviewed loop suffix. Validated as opaque source, never interpreted
# as actual selected-result/native/provider behavior by SavedAdmission.
_DISPATCH_TAIL = """
    try {
        if ($step -ceq 'R1') {
            $script:counts[0]++
            $selected = @(Get-Service -Name vmms -ErrorAction Stop)
            Write-ReturnedEntry 'R1' $script:counts[0]
            if ($selected.Count -ne 1 -or $selected[0].Name -isnot [string] -or $selected[0].Name -cne 'vmms' -or $null -eq $selected[0].Status) {
                Set-InvalidResult 'R1' 'R1_INVALID_RESULT'
            } else {
                Write-ScalarRow 'R1_Name' $selected[0].Name
                Write-ScalarRow 'R1_Status' ([string]$selected[0].Status)
                Write-ScalarRow 'R1_outcome' 'OBSERVED'
                if ([string]$selected[0].Status -cne 'Running') {
                    $script:stop = $true
                    $script:stopReason = 'R1_NOT_RUNNING'
                    $script:priorOk = $false
                }
            }
        } elseif ($step -ceq 'R2') {
            $script:counts[1]++
            $selected = @(Get-CimClass -Namespace root/virtualization/v2 -ClassName Msvm_VirtualSystemManagementService -ErrorAction Stop)
            Write-ReturnedEntry 'R2' $script:counts[1]
            if ($selected.Count -ne 1 -or $selected[0].CimClassName -cne 'Msvm_VirtualSystemManagementService' -or $selected[0].CimSystemProperties.Namespace -cne 'root/virtualization/v2') {
                Set-InvalidResult 'R2' 'R2_INVALID_SCHEMA'
            } else {
                Write-ScalarRow 'R2_class_name' $selected[0].CimClassName
                Write-ScalarRow 'R2_namespace' $selected[0].CimSystemProperties.Namespace
                Write-ScalarRow 'R2_outcome' 'OBSERVED'
            }
        } else {
            $script:counts[2]++
            $selected = @(Get-CimInstance -Namespace root/virtualization/v2 -ClassName Msvm_VirtualSystemManagementService -Filter "Name = 'vmms'" -Shallow -Property Name -ErrorAction Stop)
            Write-ReturnedEntry 'R3' $script:counts[2]
            Write-ScalarRow 'R3_cardinality' ([string]$selected.Count)
            if ($selected.Count -ne 1 -or $selected[0].Name -isnot [string] -or $selected[0].Name -cne 'vmms') {
                Set-InvalidResult 'R3' 'R3_INVALID_RESULT'
            } else {
                Write-ScalarRow 'R3_Name' $selected[0].Name
                Write-ScalarRow 'R3_outcome' 'OBSERVED'
            }
        }
    } catch {
        Write-InvocationError $step $index ([string]$_.FullyQualifiedErrorId) ([string]$_.CategoryInfo.Category) ([string]$_.Exception.HResult)
    }
    if (-not $script:writerOk -or $script:stop -or -not $script:priorOk) {
        for ($remaining = $index + 1; $remaining -lt 3; $remaining++) {
            Write-NoStart $steps[$remaining] ([string]$script:stopReason)
        }
        break
    }
    if ($index -lt 2) { $script:next = $steps[$index + 1] }
    else { $script:overall = 'OBSERVED' }
"""


def _loop_body(source):
    marker = "for ($index = 0; $index -lt 3; $index++) {"
    # First occurrence belongs to the operative caller; the later occurrence
    # belongs to initialization-error reporting. Do not scan comment anchors.
    clean = _clean(source)
    setup = "$steps = @('R1', 'R2', 'R3')"
    if clean.count(setup) != 1:
        raise SourceContractError("unsupported fixed caller setup")
    start = clean.index(setup) + len(setup)
    tail = clean[start:].lstrip()
    if not tail.startswith(marker):
        raise SourceContractError("unsupported statement before fixed read loop")
    opening = clean.index("{", start)
    closing = _balanced(clean, opening, "{", "}")
    return clean[opening+1:closing]


def powershell_success_truth(objects):
    """Only the supported string/boolean success-stream subset, not bool(list)."""
    if type(objects) not in {list, tuple} or any(type(item) not in {str, bool} for item in objects):
        raise SourceContractError("unsupported success-stream objects")
    if len(objects) == 0:
        return False
    if len(objects) > 1:
        return True
    return bool(objects[0])


class SavedAdmission:
    """Exact bounded admission + caller program, with independent output.

    attempt is one caller iteration through the dispatch boundary, not a whole
    payload run. Reuse state across attempts; caller resets readAdmitted before
    every call. A denied iteration marks successor caller iterations unreachable.
    historical=True accepts only the reviewed r3 stream-control shape to expose
    its static counterexample; default requires the corrected scalar shape.
    """
    def __init__(self, source, *, historical=False):
        self.predicates = SavedPredicates(source)
        self.historical = historical
        self._active = False
        for name, (parameters, expected) in _SUPPORT_BODIES.items():
            _signature(source, name, parameters)
            if _compact(function_body(source, name)) != _compact(expected):
                raise SourceContractError("unsupported full support body: " + name)
        _signature(source, "Enter-Read", "($step, $index)")
        template = _ENTER_TEMPLATE
        if historical:
            template = template.replace("return", "return $false").replace("$script:readAdmitted = $true", "return $true")
        pattern = re.escape(_compact(template))
        clock = r"(?P<%s>-not \(Check\-LocalClock\)|\(Check\-LocalClock\))"
        pattern = pattern.replace(re.escape("@PRE@"), clock % "pre")
        pattern = pattern.replace(re.escape("@POST@"), clock % "post")
        pattern = pattern.replace(re.escape("@WRITER@"), r"(?P<writer>[^{};]+?)")
        match = re.fullmatch(pattern, _compact(function_body(source, "Enter-Read")))
        if match is None:
            raise SourceContractError("unsupported complete admission program")
        self.pre = match["pre"]
        self.post = match["post"]
        self.writer_condition = _translate(match["writer"])
        if any(isinstance(node, ast.Name) and node.id not in {"script_writerOk", "script_stop"} for node in ast.walk(self.writer_condition)):
            raise SourceContractError("writer condition outside bounded variables")
        caller = "$step = $steps[$index]\n"
        if historical:
            caller += "if (-not (Enter-Read $step $index)) {\n"
        else:
            caller += "$script:readAdmitted = $false\nEnter-Read $step $index\nif (@CONTROL@) {\n"
        caller += _DENIAL_BLOCK + "}\n" + _DISPATCH_TAIL
        pattern = re.escape(_compact(caller)).replace(re.escape("@CONTROL@"), r"(?P<control>-not \$script:readAdmitted|\$script:readAdmitted)")
        match = re.fullmatch(pattern, _compact(_loop_body(source)))
        if match is None:
            raise SourceContractError("unsupported complete caller/reset/dispatch program")
        self.control = None if historical else _translate(match["control"])
        # Validate all predicates before an attempted path (not lazy branch anchors).
        for name in ("Test-ClockValue", "Test-ScalarAdmission", "Test-ReadAdmission"):
            parameters = {"Test-ClockValue": "($now, $p0, $previous, $deadline)",
                          "Test-ScalarAdmission": "($label, $value, $rowCount)",
                          "Test-ReadAdmission": "($step, $next, $count, $identity, $stop, $writerOk, $priorOk)"}
            _signature(source, name, parameters[name])
            branches, final = _condition_branches(function_body(source, name))
            results = {"Test-ClockValue": {"ALLOW", "LOCAL_CLOCK_ERROR", "LOCAL_TARGET_REACHED"},
                       "Test-ScalarAdmission": {"ALLOW", "LOCAL_WRITER_ERROR"},
                       "Test-ReadAdmission": {"ALLOW", "LOCAL_STATE_ERROR", "LOCAL_DENIED"}}
            if type(final) is not str or final not in results[name] or any(type(literal) is not str or literal not in results[name] for _, literal in branches):
                raise SourceContractError("unsupported predicate decision literal")
            allowed = {item.strip().lstrip("$") for item in parameters[name][1:-1].split(",")}
            for expression, _ in branches:
                tree = _translate(expression)
                names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
                if names - allowed - {"kind", "units", "match"}:
                    raise SourceContractError("predicate variable outside exact signature")

    @staticmethod
    def state(*, p0=10, previous=None, deadline=None, rows=0, identity="HYPERV-READINESS-001/r3/one"):
        """Established initialization supplied as data; no origin/clock probe."""
        previous = p0 if previous is None else previous
        deadline = p0 + 300_000_000 if deadline is None else deadline
        if type(p0) is not int or not 0 < p0 <= 2**63-1-300_000_000 or type(previous) is not int or not p0 <= previous < deadline or deadline != p0 + 300_000_000:
            raise SourceContractError("invalid established initialization")
        if type(rows) is not int or not 0 <= rows <= 64 or type(identity) is not str:
            raise SourceContractError("invalid initial local state")
        return dict(p0=p0, previous=previous, deadline=deadline, rows=rows,
                    identity=identity, next="R1", counts=[0, 0, 0], stop=False,
                    writerOk=True, priorOk=True, readAdmitted=False, primaryError=None,
                    primaryCategory=None, primaryCode=None, secondaryError=None,
                    overall="NOT_ESTABLISHED", stopReason=None, callerStopped=False)

    @staticmethod
    def _first_error(state, error_id, category, code):
        if state["primaryError"] is None:
            state.update(primaryError=error_id, primaryCategory=category, primaryCode=code)
        else:
            state["secondaryError"] = error_id
        state.update(overall="ERROR", stop=True)

    def _clock(self, state, clock):
        before = dict(state, counts=list(state["counts"]))
        try:
            now = clock()
        except SourceContractError:
            raise
        except Exception as exc:
            if state != before:
                raise SourceContractError("clock callback mutated adapter state") from exc
            self._first_error(state, type(exc).__name__, "LocalClock", None)
            state["stopReason"] = "LOCAL_CLOCK_ERROR"
            return False
        if state != before:
            raise SourceContractError("clock callback mutated adapter state")
        decision = self.predicates.decision("Test-ClockValue", now=now, p0=state["p0"], previous=state["previous"], deadline=state["deadline"])
        if decision != "ALLOW":
            state.update(stop=True, stopReason=decision)
            if decision == "LOCAL_CLOCK_ERROR":
                self._first_error(state, decision, "LocalClock", None)
            return False
        state["previous"] = now
        return True

    def _write(self, state, writer, step, stream):
        if not state["writerOk"]:
            return
        label, value = step + "_admission", "INTENT_ONLY"
        decision = self.predicates.decision("Test-ScalarAdmission", label=label, value=value, rowCount=state["rows"])
        try:
            if decision != "ALLOW":
                raise ValueError("LOCAL_WRITER_ERROR")
            # Exactly the admission string subset; arbitrary selected/error JSON
            # is outside this model. No claim about a live serializer primitive.
            row = label + "=" + json.dumps(value, ensure_ascii=True)
            state["rows"] += 1
            before = dict(state, counts=list(state["counts"]))
            try:
                writer(label, value)
            finally:
                if state != before:
                    raise SourceContractError("writer callback mutated adapter state")
            stream.append(row)
        except SourceContractError:
            raise  # adapter/callback contract failure is not a local writer fault
        except Exception as exc:
            self._first_error(state, "LOCAL_WRITER_ERROR", "Writer", type(exc).__name__)
            state.update(writerOk=False, stopReason="LOCAL_WRITER_ERROR")

    def attempt(self, *, step="R1", index=0, state=None, clock, writer):
        """Return state, admitted, dispatch_allowed, emitted and success_stream.

        clock() supplies ticks or raises. writer(label, value) succeeds or raises
        before emission (partial output faults are outside this bounded adapter);
        it may advance a MutableClock but cannot mutate adapter state or reenter.
        No selected callback is called. Denial's subsequent reporting is outside
        this output snapshot; absence of dispatch/successors is caller control.
        """
        if self._active:
            raise SourceContractError("reentrant callback outside bounded adapter")
        self._active = True
        try:
            return self._attempt(step=step, index=index, state=state, clock=clock, writer=writer)
        finally:
            self._active = False

    def _attempt(self, *, step, index, state, clock, writer):
        state = self.state() if state is None else state
        if type(state) is not dict or type(state.get("counts")) is not list or len(state["counts"]) != 3 or any(type(item) is not int or not 0 <= item < 2**31 for item in state["counts"]):
            raise SourceContractError("unsupported supplied count state")
        if any(type(state.get(key)) is not bool for key in ("stop", "writerOk", "priorOk", "readAdmitted", "callerStopped")):
            raise SourceContractError("unsupported supplied boolean state")
        if type(state.get("next")) is not str or type(state.get("identity")) is not str or type(state.get("rows")) is not int or not 0 <= state["rows"] <= 64:
            raise SourceContractError("unsupported supplied local state")
        if any(type(state.get(key)) is not int for key in ("p0", "previous", "deadline")) or not 0 < state["p0"] <= state["previous"] < state["deadline"] <= 2**63-1 or state["deadline"] != state["p0"] + 300_000_000:
            raise SourceContractError("unsupported supplied established clock state")
        if type(index) is not int or not 0 <= index < 3 or step != ("R1", "R2", "R3")[index]:
            raise SourceContractError("step/index outside bounded caller")
        if state["callerStopped"]:
            raise SourceContractError("denial break makes successor unreachable")
        stream = []
        if not self.historical:
            state["readAdmitted"] = False
        decision = self.predicates.decision("Test-ReadAdmission", step=step, next=state["next"], count=state["counts"][index], identity=state["identity"], stop=state["stop"], writerOk=state["writerOk"], priorOk=state["priorOk"])
        allowed = False
        if decision != "ALLOW":
            state["stop"] = True
            if state["stopReason"] is None:
                state["stopReason"] = decision
            if decision == "LOCAL_STATE_ERROR":
                self._first_error(state, decision, "LocalState", None)
        else:
            before = self._clock(state, clock)
            pre_denied = not before if self.pre.startswith("-not") else before
            if not pre_denied:
                self._write(state, writer, step, stream)
                writer_denied = _evaluate(self.writer_condition, {"script_writerOk": state["writerOk"], "script_stop": state["stop"]})
                if not writer_denied:
                    after = self._clock(state, clock)
                    post_denied = not after if self.post.startswith("-not") else after
                    allowed = not post_denied
        if self.historical:
            stream.append(allowed)
            dispatch = powershell_success_truth(stream)
            emitted = ()  # caller condition consumes the historical stream
        else:
            if allowed:
                state["readAdmitted"] = True
            dispatch = not _evaluate(self.control, {"script_readAdmitted": state["readAdmitted"]})
            emitted = tuple(stream)
        if dispatch:
            state["counts"][index] += 1  # dispatch intent only, not native proof
        else:
            state["callerStopped"] = True
        return dict(state=state, admitted=allowed, dispatch_allowed=dispatch,
                    emitted=emitted, success_stream=tuple(stream))


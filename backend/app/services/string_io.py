"""M4-3a / UI-UX-07: Strings CSV / XLSX / JSON Export & dry-run Diff Import.

Design invariants:
* Spreadsheet formula-injection escaping (prefixing ``'`` on cells starting with ``= + - @ \\t \\r``)
  is applied **only on CSV/XLSX Export**. Imported values (e.g. ``+10% 공격력``, ``-50 HP``)
  are stored verbatim in PostgreSQL without mutation unless the caller explicitly enables
  ``strip_formula_escape=True`` for round-tripping an exported spreadsheet.
* XLSX read/write uses a single bounded stdlib OOXML (``zipfile`` + ``xml.etree.ElementTree``)
  implementation so production and tests execute the exact same audited code path without
  extra runtime dependencies.
* Zip-bomb, column-width amplification, phonetic run (``<rPh>``), and Unicode guards are
  enforced unconditionally.
"""
from __future__ import annotations

import csv
import io
import json
import re
import xml.etree.ElementTree as ET
import zipfile
import zlib
from typing import Any
from uuid import UUID
from xml.sax.saxutils import escape as xml_escape

from pydantic import BaseModel, ValidationError
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from backend.app.errors import DomainError, database_error
from backend.app.models import Build, Locale, Project, StringEntry, StringKey
from backend.app.repositories import catalog as repo
from backend.app.schemas.common import Description, StringId, Text
from backend.app.services.catalog import validate_references
from backend.app.validation.unicode import validate_unicode

SUPPORTED_FORMATS = ("csv", "xlsx", "json")
FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")
EXPORT_COLUMNS = ("string_id", "description", "build_label", "locale_code", "text")
REQUIRED_TABULAR_HEADERS = frozenset({"string_id", "text"})

MAX_IMPORT_ROWS = 20_000
MAX_XLSX_ENTRIES = 200
MAX_XLSX_UNCOMPRESSED_BYTES = 32 * 1024 * 1024
MAX_XLSX_COLUMNS = 64
MAX_EXCEL_COL_INDEX = 16_384  # Excel XFD limit
MAX_DIFF_PREVIEW = 500
_SAFE_FILENAME_RE = re.compile(r"[^A-Za-z0-9._-]+")
_CELL_COL_RE = re.compile(r"^([A-Za-z]{1,4})([0-9]*)$")

_XLSX_NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
_XLSX_MIME = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"

_DIFF_PRIORITY = {
    "error": 0,
    "update": 1,
    "create_key_and_entry": 2,
    "create": 3,
    "unchanged": 4,
}


class _ValidatedRow(BaseModel):
    string_id: StringId
    text: Text
    description: Description = None


# ---------------------------------------------------------------------------
# Formula escaping (Export-only) + opt-in roundtrip unescape
# ---------------------------------------------------------------------------

def escape_spreadsheet_formula(value: str | None) -> str:
    """Neutralize spreadsheet formula triggers on export without ever mutating DB values."""
    if value is None:
        return ""
    if value and value[0] in FORMULA_PREFIXES:
        return "'" + value
    return value


def unescape_spreadsheet_formula(value: str) -> str:
    """Opt-in helper for re-importing an exported sheet: strips leading ``'`` only before a formula trigger."""
    if len(value) >= 2 and value[0] == "'" and value[1] in FORMULA_PREFIXES:
        return value[1:]
    return value


def _safe_filename_slug(slug: str) -> str:
    cleaned = _SAFE_FILENAME_RE.sub("-", slug or "project").strip(".-")
    return cleaned[:48] or "project"


# ---------------------------------------------------------------------------
# Stdlib OOXML (XLSX) writer & bounded reader
# ---------------------------------------------------------------------------

def _col_letter(idx: int) -> str:
    """1-based column index -> Excel column letters (1 -> A, 27 -> AA)."""
    out: list[str] = []
    while idx > 0:
        idx, rem = divmod(idx - 1, 26)
        out.append(chr(65 + rem))
    return "".join(reversed(out))


def _col_index(cell_ref: str) -> int:
    """Excel cell reference ('C4') -> 0-based column index (2). Rejects huge refs (amplification)."""
    match = _CELL_COL_RE.match((cell_ref or "").strip())
    if not match:
        raise DomainError(422, "INVALID_IMPORT_FILE", "Invalid XLSX cell reference", field="file", reason="invalid_cell_ref")
    total = 0
    for ch in match.group(1).upper():
        total = total * 26 + (ord(ch) - 64)
    idx = total - 1
    if idx < 0 or idx >= MAX_EXCEL_COL_INDEX:
        raise DomainError(422, "INVALID_IMPORT_FILE", "XLSX column reference exceeds Excel limit", field="file", reason="column_out_of_range")
    return idx


def _xml_safe_text(text: str) -> str:
    # XML 1.0 forbids control characters below 0x20 except tab, LF, CR.
    cleaned = "".join(ch for ch in text if ord(ch) >= 0x20 or ch in ("\t", "\n", "\r"))
    return xml_escape(cleaned)


def _extract_xlsx_text(element: ET.Element) -> str:
    """Read direct ``<t>`` and rich-text ``<r>/<t>`` while ignoring phonetic runs (``<rPh>``)."""
    t_tag = f"{{{_XLSX_NS}}}t"
    r_tag = f"{{{_XLSX_NS}}}r"
    parts: list[str] = []
    for child in element:
        if child.tag == t_tag:
            parts.append(child.text or "")
        elif child.tag == r_tag:
            for sub in child:
                if sub.tag == t_tag:
                    parts.append(sub.text or "")
    return "".join(parts)


def _write_xlsx_stdlib(headers: tuple[str, ...], rows: list[list[str]]) -> bytes:
    sheet_rows: list[str] = []
    all_rows = [list(headers), *rows]
    for r_idx, row in enumerate(all_rows, start=1):
        cells: list[str] = []
        for c_idx, val in enumerate(row, start=1):
            ref = f"{_col_letter(c_idx)}{r_idx}"
            cells.append(
                f'<c r="{ref}" t="inlineStr"><is><t xml:space="preserve">{_xml_safe_text(val)}</t></is></c>'
            )
        sheet_rows.append(f'<row r="{r_idx}">{"".join(cells)}</row>')

    sheet_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<worksheet xmlns="{_XLSX_NS}"><sheetData>{"".join(sheet_rows)}</sheetData></worksheet>'
    )
    workbook_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<workbook xmlns="{_XLSX_NS}" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        '<sheets><sheet name="Strings" sheetId="1" r:id="rId1"/></sheets></workbook>'
    )
    wb_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>'
        "</Relationships>"
    )
    root_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
        "</Relationships>"
    )
    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
        '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        "</Types>"
    )
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types.encode("utf-8"))
        zf.writestr("_rels/.rels", root_rels.encode("utf-8"))
        zf.writestr("xl/workbook.xml", workbook_xml.encode("utf-8"))
        zf.writestr("xl/_rels/workbook.xml.rels", wb_rels.encode("utf-8"))
        zf.writestr("xl/worksheets/sheet1.xml", sheet_xml.encode("utf-8"))
    return buf.getvalue()


def _validate_zip_bounds(zf: zipfile.ZipFile) -> None:
    infos = zf.infolist()
    if len(infos) > MAX_XLSX_ENTRIES:
        raise DomainError(422, "INVALID_IMPORT_FILE", "XLSX archive contains too many entries", field="file", reason="too_many_entries")
    total_size = sum(max(0, info.file_size) for info in infos)
    if total_size > MAX_XLSX_UNCOMPRESSED_BYTES:
        raise DomainError(422, "INVALID_IMPORT_FILE", "XLSX uncompressed content exceeds 32 MiB limit", field="file", reason="archive_too_large")


def _read_zip_member_bounded(zf: zipfile.ZipFile, name: str, remaining: list[int]) -> bytes:
    out = bytearray()
    try:
        with zf.open(name, "r") as fh:
            while True:
                chunk = fh.read(65536)
                if not chunk:
                    break
                remaining[0] -= len(chunk)
                if remaining[0] < 0:
                    raise DomainError(422, "INVALID_IMPORT_FILE", "XLSX uncompressed content exceeds 32 MiB limit", field="file", reason="archive_too_large")
                out.extend(chunk)
    except (zipfile.BadZipFile, zlib.error, EOFError, RuntimeError, NotImplementedError):
        raise DomainError(422, "INVALID_IMPORT_FILE", "Corrupted or unsupported XLSX archive stream", field="file", reason="corrupt_zip") from None
    return bytes(out)


def _read_xlsx_stdlib(raw_bytes: bytes) -> list[list[str]]:
    try:
        zf = zipfile.ZipFile(io.BytesIO(raw_bytes), "r")
    except (zipfile.BadZipFile, zlib.error):
        raise DomainError(422, "INVALID_IMPORT_FILE", "Invalid XLSX archive", field="file", reason="bad_zip") from None
    with zf:
        _validate_zip_bounds(zf)
        remaining = [MAX_XLSX_UNCOMPRESSED_BYTES]
        names = set(zf.namelist())
        shared_strings: list[str] = []
        if "xl/sharedStrings.xml" in names:
            try:
                ss_root = ET.fromstring(_read_zip_member_bounded(zf, "xl/sharedStrings.xml", remaining))
            except ET.ParseError:
                raise DomainError(422, "INVALID_IMPORT_FILE", "Malformed XLSX sharedStrings.xml", field="file", reason="malformed_xml") from None
            for si in ss_root.findall(f"{{{_XLSX_NS}}}si"):
                shared_strings.append(_extract_xlsx_text(si))

        sheet_candidates = [n for n in sorted(names) if n.startswith("xl/worksheets/sheet") and n.endswith(".xml")]
        if not sheet_candidates:
            raise DomainError(422, "INVALID_IMPORT_FILE", "XLSX workbook contains no worksheet", field="file", reason="no_worksheet")
        try:
            ws_root = ET.fromstring(_read_zip_member_bounded(zf, sheet_candidates[0], remaining))
        except ET.ParseError:
            raise DomainError(422, "INVALID_IMPORT_FILE", "Malformed XLSX worksheet XML", field="file", reason="malformed_xml") from None

        table: list[list[str]] = []
        header_width: int | None = None
        for row_el in ws_root.findall(f".//{{{_XLSX_NS}}}sheetData/{{{_XLSX_NS}}}row"):
            row_vals: dict[int, str] = {}
            next_col = 0
            for cell in row_el.findall(f"{{{_XLSX_NS}}}c"):
                ref = cell.attrib.get("r")
                col_idx = _col_index(ref) if ref else next_col
                next_col = col_idx + 1
                # Bound width against header width / MAX_XLSX_COLUMNS to prevent memory amplification.
                width_limit = header_width if header_width is not None else MAX_XLSX_COLUMNS
                if col_idx >= width_limit:
                    continue
                ctype = cell.attrib.get("t")
                val = ""
                if ctype == "inlineStr":
                    is_el = cell.find(f"{{{_XLSX_NS}}}is")
                    val = _extract_xlsx_text(is_el) if is_el is not None else ""
                elif ctype == "s":
                    v_el = cell.find(f"{{{_XLSX_NS}}}v")
                    if v_el is not None and (v_el.text or "").isdigit():
                        s_idx = int(v_el.text or "0")
                        if 0 <= s_idx < len(shared_strings):
                            val = shared_strings[s_idx]
                else:
                    v_el = cell.find(f"{{{_XLSX_NS}}}v")
                    if v_el is not None and v_el.text is not None:
                        val = v_el.text
                row_vals[col_idx] = val
            if row_vals:
                max_col = max(row_vals)
                row_list = [row_vals.get(i, "") for i in range(max_col + 1)]
                if header_width is None:
                    header_width = min(MAX_XLSX_COLUMNS, max_col + 1)
                table.append(row_list)
            if len(table) > MAX_IMPORT_ROWS + 1:
                raise DomainError(422, "INVALID_IMPORT_FILE", f"Import exceeds maximum {MAX_IMPORT_ROWS} rows", field="file", reason="too_many_rows")
        return table


def _validate_required_headers(headers: list[str]) -> None:
    header_set = {h for h in headers if h}
    missing = sorted(REQUIRED_TABULAR_HEADERS - header_set)
    if missing:
        raise DomainError(
            422,
            "INVALID_IMPORT_FILE",
            f"Missing required column(s): {', '.join(missing)}",
            field="file",
            reason=f"missing_columns:{','.join(missing)}",
        )


def _read_xlsx_rows(raw_bytes: bytes) -> list[dict[str, str]]:
    table = _read_xlsx_stdlib(raw_bytes)
    if not table:
        return []
    headers = [h.strip().lower() for h in table[0]]
    _validate_required_headers(headers)
    rows: list[dict[str, str]] = []
    for raw_row in table[1:]:
        if not any(cell.strip() for cell in raw_row):
            continue
        item = {headers[i]: (raw_row[i] if i < len(raw_row) else "") for i in range(len(headers)) if headers[i]}
        rows.append(item)
    return rows


# ---------------------------------------------------------------------------
# Generic parsing for CSV / JSON / XLSX
# ---------------------------------------------------------------------------

def detect_import_format(fmt: str | None, filename: str | None) -> str:
    if fmt:
        lowered = fmt.strip().lower()
        if lowered not in SUPPORTED_FORMATS:
            raise DomainError(422, "INVALID_FORMAT", f"Unsupported format: {fmt}", field="format", reason="must be csv, xlsx, or json")
        return lowered
    if filename:
        lower = filename.strip().lower()
        for ext in SUPPORTED_FORMATS:
            if lower.endswith(f".{ext}"):
                return ext
    raise DomainError(422, "INVALID_FORMAT", "Could not detect file format; specify csv, xlsx, or json", field="format", reason="unknown_format")


def parse_import_rows(raw_bytes: bytes, fmt: str) -> list[dict[str, Any]]:
    if fmt == "xlsx":
        return _read_xlsx_rows(raw_bytes)
    if fmt == "csv":
        try:
            text = raw_bytes.decode("utf-8-sig")
        except UnicodeDecodeError:
            raise DomainError(422, "INVALID_IMPORT_FILE", "CSV must be UTF-8 encoded", field="file", reason="invalid_utf8") from None
        if "\x00" in text:
            raise DomainError(422, "INVALID_IMPORT_FILE", "CSV contains forbidden NUL byte", field="file", reason="invalid_nul")
        try:
            reader = csv.DictReader(io.StringIO(text))
            if not reader.fieldnames:
                return []
            headers = [(k or "").strip().lower() for k in reader.fieldnames]
            _validate_required_headers(headers)
            rows: list[dict[str, Any]] = []
            for raw in reader:
                cleaned: dict[str, Any] = {}
                for k, v in raw.items():
                    if k is None:
                        continue
                    norm_k = k.strip().lower()
                    if norm_k:
                        cleaned[norm_k] = v
                if not any(str(v or "").strip() for v in cleaned.values()):
                    continue
                rows.append(cleaned)
                if len(rows) > MAX_IMPORT_ROWS:
                    raise DomainError(422, "INVALID_IMPORT_FILE", f"Import exceeds maximum {MAX_IMPORT_ROWS} rows", field="file", reason="too_many_rows")
            return rows
        except csv.Error:
            raise DomainError(422, "INVALID_IMPORT_FILE", "Malformed CSV content", field="file", reason="malformed_csv") from None
    if fmt == "json":
        try:
            parsed = json.loads(raw_bytes.decode("utf-8-sig"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise DomainError(422, "INVALID_IMPORT_FILE", "Invalid UTF-8 JSON file", field="file", reason="invalid_json") from None
        if isinstance(parsed, dict) and isinstance(parsed.get("items"), list):
            items = parsed["items"]
        elif isinstance(parsed, list):
            items = parsed
        else:
            raise DomainError(422, "INVALID_IMPORT_FILE", "JSON import must be an array or an object with 'items'", field="file", reason="invalid_json_shape")
        if len(items) > MAX_IMPORT_ROWS:
            raise DomainError(422, "INVALID_IMPORT_FILE", f"Import exceeds maximum {MAX_IMPORT_ROWS} rows", field="file", reason="too_many_rows")
        normalized: list[dict[str, Any]] = []
        for obj in items:
            if not isinstance(obj, dict):
                normalized.append({"__invalid_row__": True})
            else:
                normalized.append({str(k).strip().lower(): v for k, v in obj.items()})
        return normalized
    raise DomainError(422, "INVALID_FORMAT", f"Unsupported format: {fmt}", field="format", reason="unsupported_format")


# ---------------------------------------------------------------------------
# Export service
# ---------------------------------------------------------------------------

def export_strings(
    session,
    project_id: UUID,
    fmt: str = "csv",
    *,
    build_id: UUID | None = None,
    locale_id: UUID | None = None,
) -> tuple[bytes, str, str]:
    """Return ``(payload_bytes, media_type, filename)`` for the project's string entries."""
    resolved_fmt = detect_import_format(fmt, None)
    refs: dict[str, Any] = {}
    if build_id is not None:
        refs["build_id"] = build_id
    if locale_id is not None:
        refs["locale_id"] = locale_id
    validate_references(session, project_id, refs, field_prefix="query")
    proj = repo.get(session, Project, project_id)

    stmt = (
        select(
            StringKey.string_id,
            StringKey.description,
            Build.label,
            Locale.code,
            StringEntry.text,
        )
        .join(StringKey, (StringKey.id == StringEntry.string_key_id) & (StringKey.project_id == StringEntry.project_id))
        .join(Build, (Build.id == StringEntry.build_id) & (Build.project_id == StringEntry.project_id))
        .join(Locale, (Locale.id == StringEntry.locale_id) & (Locale.project_id == StringEntry.project_id))
        .where(StringEntry.project_id == project_id)
        .order_by(StringKey.string_id.asc(), Build.label.asc(), Locale.code.asc())
    )
    if build_id is not None:
        stmt = stmt.where(StringEntry.build_id == build_id)
    if locale_id is not None:
        stmt = stmt.where(StringEntry.locale_id == locale_id)

    records = list(session.execute(stmt).all())
    slug_part = _safe_filename_slug(getattr(proj, "slug", "project"))
    filename = f"strings-{slug_part}.{resolved_fmt}"

    if resolved_fmt == "json":
        payload = {
            "format": "json",
            "project_id": str(project_id),
            "build_id": str(build_id) if build_id else None,
            "locale_id": str(locale_id) if locale_id else None,
            "total": len(records),
            "items": [
                {
                    "string_id": r[0],
                    "description": r[1],
                    "build_label": r[2],
                    "locale_code": r[3],
                    "text": r[4],
                }
                for r in records
            ],
        }
        return json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8"), "application/json; charset=utf-8", filename

    escaped_rows = [
        [
            escape_spreadsheet_formula(r[0]),
            escape_spreadsheet_formula(r[1]),
            escape_spreadsheet_formula(r[2]),
            escape_spreadsheet_formula(r[3]),
            escape_spreadsheet_formula(r[4]),
        ]
        for r in records
    ]
    if resolved_fmt == "csv":
        sio = io.StringIO()
        writer = csv.writer(sio, lineterminator="\r\n")
        writer.writerow(EXPORT_COLUMNS)
        writer.writerows(escaped_rows)
        # UTF-8 BOM prevents mojibake when opened directly in Microsoft Excel on Windows.
        return ("\ufeff" + sio.getvalue()).encode("utf-8"), "text/csv; charset=utf-8", filename

    return _write_xlsx_stdlib(EXPORT_COLUMNS, escaped_rows), _XLSX_MIME, filename


# ---------------------------------------------------------------------------
# Import service (dry-run preview + verbatim DB upsert)
# ---------------------------------------------------------------------------

def import_strings(
    session,
    project_id: UUID,
    *,
    build_id: UUID,
    locale_id: UUID | None = None,
    raw_bytes: bytes,
    filename: str | None = None,
    fmt: str | None = None,
    auto_create_keys: bool = True,
    strip_formula_escape: bool = False,
    dry_run: bool = True,
) -> dict[str, Any]:
    """Preview (``dry_run=True``) or apply CSV/XLSX/JSON string translations verbatim."""
    resolved_fmt = detect_import_format(fmt, filename)
    parsed_rows = parse_import_rows(raw_bytes, resolved_fmt)

    # Set READ COMMITTED before the first query opens the transaction so SQLAlchemy honours it.
    if not dry_run:
        session.connection(execution_options={"isolation_level": "READ COMMITTED"})

    refs: dict[str, Any] = {"build_id": build_id}
    if locale_id is not None:
        refs["locale_id"] = locale_id
    validate_references(session, project_id, refs)
    target_build = repo.get(session, Build, build_id, project_id)
    target_build_label = getattr(target_build, "label", None)

    locales = list(session.scalars(select(Locale).where(Locale.project_id == project_id)).all())
    locale_by_id = {loc.id: loc for loc in locales}
    locale_by_code = {loc.code.lower(): loc for loc in locales}
    default_locale = locale_by_id.get(locale_id) if locale_id is not None else None

    existing_keys = {
        k.string_id: k
        for k in session.scalars(select(StringKey).where(StringKey.project_id == project_id)).all()
    }
    existing_entries = {
        (e.string_key_id, e.locale_id): e
        for e in session.scalars(
            select(StringEntry).where(StringEntry.project_id == project_id, StringEntry.build_id == build_id)
        ).all()
    }

    diffs: list[dict[str, Any]] = []
    seen_targets: set[tuple[str, UUID]] = set()
    planned_new_keys: dict[str, str | None] = {}
    planned_creates: list[tuple[str, UUID, str]] = []
    planned_updates: list[tuple[StringEntry, str]] = []

    created_entries_count = 0
    updated_entries_count = 0
    unchanged_count = 0
    error_count = 0

    for idx, raw in enumerate(parsed_rows, start=1):
        if raw.get("__invalid_row__"):
            error_count += 1
            diffs.append({"row": idx, "string_id": "", "locale_code": None, "action": "error", "before_text": None, "after_text": None, "error": "Row must be a JSON object"})
            continue

        raw_sid = raw.get("string_id")
        raw_desc = raw.get("description")
        raw_loc = raw.get("locale_code") or raw.get("locale")
        raw_build_label = raw.get("build_label")

        sid_str = raw_sid.strip() if isinstance(raw_sid, str) else ("" if raw_sid is None else str(raw_sid).strip())
        if strip_formula_escape and sid_str:
            sid_str = unescape_spreadsheet_formula(sid_str)

        # Require an explicit text value (never turn a missing text column/key into an empty string).
        if "text" not in raw or raw["text"] is None:
            error_count += 1
            diffs.append({"row": idx, "string_id": sid_str, "locale_code": str(raw_loc).strip() if raw_loc else None, "action": "error", "before_text": None, "after_text": None, "error": "TEXT_REQUIRED: row is missing text field"})
            continue

        raw_text = raw["text"]
        text_str = raw_text if isinstance(raw_text, str) else str(raw_text)
        if strip_formula_escape:
            text_str = unescape_spreadsheet_formula(text_str)

        desc_val = raw_desc if isinstance(raw_desc, str) and raw_desc != "" else None
        if desc_val is not None and strip_formula_escape:
            desc_val = unescape_spreadsheet_formula(desc_val)

        # Reject rows explicitly tagged for a different build_label so multi-build exports cannot cross-contaminate.
        if isinstance(raw_build_label, str) and raw_build_label.strip():
            row_build = unescape_spreadsheet_formula(raw_build_label.strip()) if strip_formula_escape else raw_build_label.strip()
            if target_build_label and row_build != target_build_label:
                error_count += 1
                diffs.append({"row": idx, "string_id": sid_str, "locale_code": str(raw_loc).strip() if raw_loc else None, "action": "error", "before_text": None, "after_text": text_str, "error": f"BUILD_MISMATCH: row build_label '{row_build}' != target build '{target_build_label}'"})
                continue

        target_locale = None
        if isinstance(raw_loc, str) and raw_loc.strip():
            loc_str = unescape_spreadsheet_formula(raw_loc.strip()) if strip_formula_escape else raw_loc.strip()
            target_locale = locale_by_code.get(loc_str.lower())
            if target_locale is None:
                error_count += 1
                diffs.append({"row": idx, "string_id": sid_str, "locale_code": loc_str, "action": "error", "before_text": None, "after_text": text_str, "error": f"LOCALE_NOT_FOUND: {loc_str}"})
                continue
        elif default_locale is not None:
            target_locale = default_locale
        else:
            error_count += 1
            diffs.append({"row": idx, "string_id": sid_str, "locale_code": None, "action": "error", "before_text": None, "after_text": text_str, "error": "LOCALE_REQUIRED: specify locale_id or locale_code column"})
            continue

        try:
            validate_unicode({"string_id": sid_str, "text": text_str, "description": desc_val}, f"row[{idx}]")
            validated = _ValidatedRow.model_validate({"string_id": sid_str, "text": text_str, "description": desc_val})
        except DomainError as exc:
            error_count += 1
            diffs.append({"row": idx, "string_id": sid_str, "locale_code": target_locale.code, "action": "error", "before_text": None, "after_text": text_str, "error": f"UNICODE_ERROR: {exc.message}"})
            continue
        except ValidationError as exc:
            error_count += 1
            reason = "; ".join(f"{'.'.join(map(str, e['loc']))}={e['type']}" for e in exc.errors())
            diffs.append({"row": idx, "string_id": sid_str, "locale_code": target_locale.code, "action": "error", "before_text": None, "after_text": text_str, "error": f"VALIDATION_ERROR: {reason}"})
            continue

        pair = (validated.string_id, target_locale.id)
        if pair in seen_targets:
            error_count += 1
            diffs.append({"row": idx, "string_id": validated.string_id, "locale_code": target_locale.code, "action": "error", "before_text": None, "after_text": validated.text, "error": "DUPLICATE_ROW: same (string_id, locale) appears multiple times in file"})
            continue
        seen_targets.add(pair)

        key_row = existing_keys.get(validated.string_id)
        if key_row is None:
            if not auto_create_keys:
                error_count += 1
                diffs.append({"row": idx, "string_id": validated.string_id, "locale_code": target_locale.code, "action": "error", "before_text": None, "after_text": validated.text, "error": "KEY_NOT_FOUND: string_id does not exist and auto_create_keys is false"})
                continue
            planned_new_keys.setdefault(validated.string_id, validated.description)
            planned_creates.append((validated.string_id, target_locale.id, validated.text))
            created_entries_count += 1
            diffs.append({"row": idx, "string_id": validated.string_id, "locale_code": target_locale.code, "action": "create_key_and_entry", "before_text": None, "after_text": validated.text, "error": None})
            continue

        existing_entry = existing_entries.get((key_row.id, target_locale.id))
        if existing_entry is None:
            planned_creates.append((validated.string_id, target_locale.id, validated.text))
            created_entries_count += 1
            diffs.append({"row": idx, "string_id": validated.string_id, "locale_code": target_locale.code, "action": "create", "before_text": None, "after_text": validated.text, "error": None})
        elif existing_entry.text == validated.text:
            unchanged_count += 1
            diffs.append({"row": idx, "string_id": validated.string_id, "locale_code": target_locale.code, "action": "unchanged", "before_text": existing_entry.text, "after_text": validated.text, "error": None})
        else:
            planned_updates.append((existing_entry, validated.text))
            updated_entries_count += 1
            diffs.append({"row": idx, "string_id": validated.string_id, "locale_code": target_locale.code, "action": "update", "before_text": existing_entry.text, "after_text": validated.text, "error": None})

    created_keys_count = len(planned_new_keys)
    applied = False

    if dry_run:
        session.rollback()
    else:
        try:
            key_id_map: dict[str, UUID] = {sid: k.id for sid, k in existing_keys.items()}
            for sid, desc in planned_new_keys.items():
                new_key = repo.insert(session, StringKey, {"project_id": project_id, "string_id": sid, "description": desc})
                key_id_map[sid] = new_key.id
            for sid, loc_id, text_val in planned_creates:
                repo.insert(
                    session,
                    StringEntry,
                    {
                        "project_id": project_id,
                        "build_id": build_id,
                        "locale_id": loc_id,
                        "string_key_id": key_id_map[sid],
                        "text": text_val,
                    },
                )
            for entry_row, new_text in planned_updates:
                entry_row.text = new_text
            session.flush()
            session.commit()
            applied = True
        except SQLAlchemyError as exc:
            session.rollback()
            raise database_error(exc) from None

    truncated = len(diffs) > MAX_DIFF_PREVIEW
    preview_diffs = (
        sorted(diffs, key=lambda d: (_DIFF_PRIORITY.get(d["action"], 9), d["row"]))[:MAX_DIFF_PREVIEW]
        if truncated
        else diffs
    )
    return {
        "project_id": project_id,
        "build_id": build_id,
        "locale_id": locale_id,
        "format": resolved_fmt,
        "dry_run": bool(dry_run),
        "applied": applied,
        "auto_create_keys": bool(auto_create_keys),
        "strip_formula_escape": bool(strip_formula_escape),
        "total_rows": len(parsed_rows),
        "created_keys_count": created_keys_count,
        "created_entries_count": created_entries_count,
        "updated_entries_count": updated_entries_count,
        "unchanged_count": unchanged_count,
        "error_count": error_count,
        "truncated": truncated,
        "diffs": preview_diffs,
    }

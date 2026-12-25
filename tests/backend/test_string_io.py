"""No-DB tests for M4-3a Strings CSV/XLSX/JSON Export & dry-run Diff Import + HTTP routes."""
from __future__ import annotations

import io
import json
import zipfile
from types import SimpleNamespace
from typing import Any
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient

from backend.app.api.dependencies import get_session
from backend.app.errors import DomainError
from backend.app.main import app
from backend.app.models import Build, Locale, Project, StringEntry, StringKey
from backend.app.services import string_io

api = TestClient(app)

PROJECT_ID = UUID("11111111-1111-4111-8111-111111111111")
BUILD_ID = UUID("22222222-2222-4222-8222-222222222222")
LOCALE_KO = UUID("33333333-3333-4333-8333-333333333333")
LOCALE_EN = UUID("44444444-4444-4444-8444-444444444444")
KEY_EXISTING = UUID("55555555-5555-4555-8555-555555555555")
KEY_UNCHANGED = UUID("66666666-6666-4666-8666-666666666666")


class _FakeScalars:
    def __init__(self, items: list[Any]) -> None:
        self._items = items

    def all(self) -> list[Any]:
        return list(self._items)


class _FakeExecuteResult:
    def __init__(self, rows: list[tuple[Any, ...]]) -> None:
        self._rows = rows

    def all(self) -> list[tuple[Any, ...]]:
        return list(self._rows)


class FakeStringSession:
    """In-memory SQLAlchemy-like session for string_io unit and route tests."""

    def __init__(self) -> None:
        self.project = SimpleNamespace(id=PROJECT_ID, slug="star-tap")
        self.locales = [
            SimpleNamespace(id=LOCALE_KO, project_id=PROJECT_ID, code="ko-KR", name="Korean"),
            SimpleNamespace(id=LOCALE_EN, project_id=PROJECT_ID, code="en-US", name="English"),
        ]
        self.keys: dict[str, Any] = {
            "ATK_BUFF": SimpleNamespace(id=KEY_EXISTING, project_id=PROJECT_ID, string_id="ATK_BUFF", description="Attack buff"),
            "SHOP_TITLE": SimpleNamespace(id=KEY_UNCHANGED, project_id=PROJECT_ID, string_id="SHOP_TITLE", description="Shop title"),
        }
        self.entries: dict[tuple[UUID, UUID], Any] = {
            (KEY_EXISTING, LOCALE_KO): SimpleNamespace(
                id=uuid4(), project_id=PROJECT_ID, build_id=BUILD_ID, locale_id=LOCALE_KO,
                string_key_id=KEY_EXISTING, text="+5% 공격력",
            ),
            (KEY_UNCHANGED, LOCALE_KO): SimpleNamespace(
                id=uuid4(), project_id=PROJECT_ID, build_id=BUILD_ID, locale_id=LOCALE_KO,
                string_key_id=KEY_UNCHANGED, text="상점",
            ),
        }
        self.committed = 0
        self.rolled_back = 0
        self.flushed = 0

    def connection(self, **_kwargs: Any) -> None:
        return None

    def scalars(self, stmt: Any) -> _FakeScalars:
        text_sql = str(stmt)
        if "FROM locales" in text_sql:
            return _FakeScalars(self.locales)
        if "FROM string_keys" in text_sql:
            return _FakeScalars(list(self.keys.values()))
        if "FROM string_entries" in text_sql:
            return _FakeScalars(list(self.entries.values()))
        return _FakeScalars([])

    def execute(self, _stmt: Any) -> _FakeExecuteResult:
        by_key_id = {k.id: k for k in self.keys.values()}
        by_loc_id = {loc.id: loc for loc in self.locales}
        rows = []
        for entry in self.entries.values():
            key = by_key_id[entry.string_key_id]
            loc = by_loc_id[entry.locale_id]
            rows.append((key.string_id, key.description, "1.0.0", loc.code, entry.text))
        rows.sort(key=lambda r: (r[0], r[2], r[3]))
        return _FakeExecuteResult(rows)

    def flush(self) -> None:
        self.flushed += 1

    def commit(self) -> None:
        self.committed += 1

    def rollback(self) -> None:
        self.rolled_back += 1


@pytest.fixture
def fake_env(monkeypatch) -> FakeStringSession:
    sess = FakeStringSession()

    def fake_validate(session, project_id, values, field_prefix="body", lock=False):
        assert project_id == PROJECT_ID

    def fake_get(session, model, identity, project_id=None):
        if model is Project:
            assert identity == PROJECT_ID
            return sess.project
        if model is Build:
            assert identity == BUILD_ID and project_id == PROJECT_ID
            return SimpleNamespace(id=BUILD_ID, project_id=PROJECT_ID, label="1.0.0")
        raise AssertionError(f"unexpected repo.get({model})")

    def fake_insert(session, model, values):
        if model is StringKey:
            row = SimpleNamespace(id=uuid4(), **values)
            sess.keys[row.string_id] = row
            return row
        if model is StringEntry:
            row = SimpleNamespace(id=uuid4(), **values)
            sess.entries[(row.string_key_id, row.locale_id)] = row
            return row
        raise AssertionError(f"unexpected repo.insert({model})")

    monkeypatch.setattr(string_io, "validate_references", fake_validate)
    monkeypatch.setattr(string_io, "repo", SimpleNamespace(get=fake_get, insert=fake_insert))
    return sess


# ---------------------------------------------------------------------------
# Formula escaping (Export-only) & stdlib OOXML roundtrip / zip-bomb defense
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "raw,expected",
    [
        ("=SUM(A1:A2)", "'=SUM(A1:A2)"),
        ("+10% 공격력", "'+10% 공격력"),
        ("-50 HP", "'-50 HP"),
        ("@hero", "'@hero"),
        ("\ttab", "'\ttab"),
        ("\rcr", "'\rcr"),
        ("일반 한글 100%", "일반 한글 100%"),
        ("", ""),
        (None, ""),
    ],
)
def test_escape_spreadsheet_formula_on_export_only(raw, expected):
    assert string_io.escape_spreadsheet_formula(raw) == expected


def test_stdlib_ooxml_roundtrip_preserves_unicode_and_formula_chars():
    rows = [
        ["ATK_BUFF", "공격력 증가", "1.0.0", "ko-KR", "+10% 공격력"],
        ["HP_COST", "", "1.0.0", "en-US", "-50 HP & =VIP="],
    ]
    blob = string_io._write_xlsx_stdlib(string_io.EXPORT_COLUMNS, rows)
    parsed = string_io._read_xlsx_stdlib(blob)
    assert parsed[0] == list(string_io.EXPORT_COLUMNS)
    assert parsed[1] == rows[0]
    assert parsed[2] == rows[1]


def test_xlsx_zip_bomb_entry_count_and_size_rejected():
    # Too many entries
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        for i in range(string_io.MAX_XLSX_ENTRIES + 1):
            zf.writestr(f"e{i}.txt", b"x")
    with pytest.raises(DomainError) as exc:
        string_io.parse_import_rows(buf.getvalue(), "xlsx")
    assert exc.value.status == 422 and exc.value.code == "INVALID_IMPORT_FILE"

    # Bad zip
    with pytest.raises(DomainError) as bad:
        string_io.parse_import_rows(b"not-a-zip", "xlsx")
    assert bad.value.status == 422


def test_xlsx_column_amplification_rejected_and_phonetic_rph_ignored():
    # Medium 1: crafted huge column ref r="ZZZZ2" (>16384 Excel limit) must fail with 422
    sheet_evil = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>'
        '<row r="1"><c r="A1" t="inlineStr"><is><t>string_id</t></is></c>'
        '<c r="B1" t="inlineStr"><is><t>text</t></is></c></row>'
        '<row r="2"><c r="ZZZZ2" t="inlineStr"><is><t>boom</t></is></c></row>'
        "</sheetData></worksheet>"
    )
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("xl/worksheets/sheet1.xml", sheet_evil.encode("utf-8"))
    with pytest.raises(DomainError) as exc:
        string_io.parse_import_rows(buf.getvalue(), "xlsx")
    assert exc.value.status == 422 and exc.value.code == "INVALID_IMPORT_FILE"

    # Medium 6: phonetic run <rPh> inside sharedStrings.xml and inlineStr must be ignored
    ss_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        "<si><t>漢字</t><rPh sb=\"0\" eb=\"2\"><t>カンジ</t></rPh></si>"
        "<si><r><t>冒険</t></r><r><t>者</t></r><rPh sb=\"0\" eb=\"3\"><t>ボウケンシャ</t></rPh></si>"
        "</sst>"
    )
    sheet_jp = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>'
        '<row r="1"><c r="A1" t="inlineStr"><is><t>string_id</t></is></c>'
        '<c r="B1" t="inlineStr"><is><t>text</t></is></c></row>'
        '<row r="2"><c r="A2" t="inlineStr"><is><t>JP_1</t></is></c><c r="B2" t="s"><v>0</v></c></row>'
        '<row r="3"><c r="A3" t="inlineStr"><is><t>JP_2</t></is></c><c r="B3" t="s"><v>1</v></c></row>'
        '<row r="4"><c r="A4" t="inlineStr"><is><t>JP_3</t></is></c>'
        '<c r="B4" t="inlineStr"><is><t>魔法</t><rPh sb="0" eb="2"><t>マホウ</t></rPh></is></c></row>'
        "</sheetData></worksheet>"
    )
    buf2 = io.BytesIO()
    with zipfile.ZipFile(buf2, "w") as zf:
        zf.writestr("xl/sharedStrings.xml", ss_xml.encode("utf-8"))
        zf.writestr("xl/worksheets/sheet1.xml", sheet_jp.encode("utf-8"))
    rows = string_io.parse_import_rows(buf2.getvalue(), "xlsx")
    assert [(r["string_id"], r["text"]) for r in rows] == [("JP_1", "漢字"), ("JP_2", "冒険者"), ("JP_3", "魔法")]


def test_encrypted_or_unsupported_xlsx_member_rejected_422(monkeypatch):
    raw = string_io._write_xlsx_stdlib(("string_id", "text"), [["A", "B"]])
    for err in (RuntimeError("File is encrypted, password required"), NotImplementedError("compression type 99")):
        monkeypatch.setattr(zipfile.ZipFile, "open", lambda self, *a, _err=err, **kw: (_ for _ in ()).throw(_err))
        with pytest.raises(DomainError) as exc:
            string_io.parse_import_rows(raw, "xlsx")
        assert exc.value.status == 422 and exc.value.code == "INVALID_IMPORT_FILE"


def test_missing_text_column_and_build_mismatch_and_roundtrip_unescape(fake_env):
    # Medium 2: missing 'text' header in CSV rejected as 422 (never wipes translations to "")
    with pytest.raises(DomainError) as exc:
        string_io.import_strings(
            fake_env, PROJECT_ID, build_id=BUILD_ID, locale_id=LOCALE_KO,
            raw_bytes=b"string_id,translation\nATK_BUFF,hello\n", fmt="csv", dry_run=True,
        )
    assert exc.value.status == 422 and exc.value.code == "INVALID_IMPORT_FILE"

    # Medium 2 (JSON): row missing 'text' key is a row error, not ""
    missing_text = string_io.import_strings(
        fake_env, PROJECT_ID, build_id=BUILD_ID, locale_id=LOCALE_KO,
        raw_bytes=json.dumps([{"string_id": "ATK_BUFF"}]).encode("utf-8"), fmt="json", dry_run=True,
    )
    assert missing_text["error_count"] == 1 and "TEXT_REQUIRED" in missing_text["diffs"][0]["error"]

    # Medium 5: build_label mismatch rejected per row
    mismatch = string_io.import_strings(
        fake_env, PROJECT_ID, build_id=BUILD_ID, locale_id=LOCALE_KO,
        raw_bytes=b"string_id,build_label,locale_code,text\nATK_BUFF,2.0.0,ko-KR,+99%\n", fmt="csv", dry_run=True,
    )
    assert mismatch["error_count"] == 1 and "BUILD_MISMATCH" in mismatch["diffs"][0]["error"]

    # Medium 4: exported CSV round-tripped with strip_formula_escape=True restores '+5% 공격력 -> +5% 공격력 (unchanged)
    csv_bytes, _, _ = string_io.export_strings(fake_env, PROJECT_ID, "csv")
    roundtrip = string_io.import_strings(
        fake_env, PROJECT_ID, build_id=BUILD_ID, raw_bytes=csv_bytes, fmt="csv",
        strip_formula_escape=True, dry_run=True,
    )
    assert roundtrip["error_count"] == 0
    assert roundtrip["updated_entries_count"] == 0
    assert roundtrip["unchanged_count"] == 2

    # Low 2: NUL byte in CSV fails 422; NUL byte in JSON row is caught as UNICODE_ERROR
    with pytest.raises(DomainError) as nul_csv:
        string_io.import_strings(
            fake_env, PROJECT_ID, build_id=BUILD_ID, locale_id=LOCALE_KO,
            raw_bytes=b"string_id,text\nATK_BUFF,bad\x00text\n", fmt="csv", dry_run=True,
        )
    assert nul_csv.value.status == 422
    nul_json = string_io.import_strings(
        fake_env, PROJECT_ID, build_id=BUILD_ID, locale_id=LOCALE_KO,
        raw_bytes=json.dumps([{"string_id": "ATK_BUFF", "text": "bad\x00text"}]).encode("utf-8"), fmt="json", dry_run=True,
    )
    assert nul_json["error_count"] == 1 and "UNICODE_ERROR" in nul_json["diffs"][0]["error"]


# ---------------------------------------------------------------------------
# Export service
# ---------------------------------------------------------------------------

def test_export_csv_has_utf8_bom_and_formula_escape(fake_env):
    data, media, filename = string_io.export_strings(fake_env, PROJECT_ID, "csv")
    assert media == "text/csv; charset=utf-8"
    assert filename == "strings-star-tap.csv"
    assert data.startswith(b"\xef\xbb\xbf")
    text = data.decode("utf-8-sig")
    assert "'+5% 공격력" in text
    assert "상점" in text


def test_export_xlsx_and_json_formats(fake_env):
    xlsx_data, xlsx_media, xlsx_name = string_io.export_strings(fake_env, PROJECT_ID, "xlsx")
    assert xlsx_name == "strings-star-tap.xlsx"
    assert "spreadsheetml" in xlsx_media
    parsed_xlsx = string_io.parse_import_rows(xlsx_data, "xlsx")
    by_id = {r["string_id"]: r for r in parsed_xlsx}
    assert by_id["ATK_BUFF"]["text"] == "'+5% 공격력"

    json_data, json_media, json_name = string_io.export_strings(fake_env, PROJECT_ID, "json")
    assert json_name == "strings-star-tap.json"
    assert json_media == "application/json; charset=utf-8"
    doc = json.loads(json_data.decode("utf-8"))
    # JSON export preserves verbatim text (no spreadsheet formula prefix)
    assert next(i for i in doc["items"] if i["string_id"] == "ATK_BUFF")["text"] == "+5% 공격력"


# ---------------------------------------------------------------------------
# Import service: verbatim preservation, dry_run diff, auto_create_keys
# ---------------------------------------------------------------------------

def test_import_dry_run_and_apply_preserves_formula_text_verbatim(fake_env):
    csv_payload = (
        "string_id,locale_code,text,description\n"
        "ATK_BUFF,ko-KR,+10% 공격력,\n"
        "SHOP_TITLE,ko-KR,상점,\n"
        "NEW_SKILL,ko-KR,-50 HP & =VIP=,신규 스킬\n"
        "NEW_SKILL,ko-KR,중복 행,\n"
    ).encode("utf-8")

    preview = string_io.import_strings(
        fake_env,
        PROJECT_ID,
        build_id=BUILD_ID,
        raw_bytes=csv_payload,
        filename="strings.csv",
        auto_create_keys=True,
        dry_run=True,
    )
    assert preview["dry_run"] is True and preview["applied"] is False
    assert (preview["created_keys_count"], preview["created_entries_count"], preview["updated_entries_count"], preview["unchanged_count"], preview["error_count"]) == (1, 1, 1, 1, 1)
    assert fake_env.committed == 0 and fake_env.rolled_back == 1
    assert "NEW_SKILL" not in fake_env.keys
    assert fake_env.entries[(KEY_EXISTING, LOCALE_KO)].text == "+5% 공격력"

    applied = string_io.import_strings(
        fake_env,
        PROJECT_ID,
        build_id=BUILD_ID,
        raw_bytes=csv_payload,
        filename="strings.csv",
        auto_create_keys=True,
        dry_run=False,
    )
    assert applied["dry_run"] is False and applied["applied"] is True
    assert fake_env.committed == 1
    # Verbatim DB values — no leading single quote!
    assert fake_env.entries[(KEY_EXISTING, LOCALE_KO)].text == "+10% 공격력"
    new_key = fake_env.keys["NEW_SKILL"]
    assert fake_env.entries[(new_key.id, LOCALE_KO)].text == "-50 HP & =VIP="


def test_import_with_auto_create_keys_false_reports_key_not_found(fake_env):
    payload = json.dumps([{"string_id": "UNKNOWN_KEY", "text": "+10%"}]).encode("utf-8")
    res = string_io.import_strings(
        fake_env,
        PROJECT_ID,
        build_id=BUILD_ID,
        locale_id=LOCALE_KO,
        raw_bytes=payload,
        fmt="json",
        auto_create_keys=False,
        dry_run=True,
    )
    assert res["error_count"] == 1
    assert res["diffs"][0]["action"] == "error"
    assert "KEY_NOT_FOUND" in res["diffs"][0]["error"]


# ---------------------------------------------------------------------------
# HTTP routes & BoundaryMiddleware (M4-GAP-01 / M4-GAP-02)
# ---------------------------------------------------------------------------

def test_http_export_and_import_multipart_and_json(fake_env):
    app.dependency_overrides[get_session] = lambda: fake_env
    try:
        exp = api.get(f"/api/v1/projects/{PROJECT_ID}/strings/export", params={"format": "csv"})
        assert exp.status_code == 200
        assert 'filename="strings-star-tap.csv"' in exp.headers.get("content-disposition", "")
        assert "'+5% 공격력" in exp.content.decode("utf-8-sig")

        # Multipart upload (allowed by BoundaryMiddleware for /strings/import)
        xlsx_bytes = string_io._write_xlsx_stdlib(
            ("string_id", "locale_code", "text"),
            [["ATK_BUFF", "ko-KR", "+20% 공격력"]],
        )
        mp = api.post(
            f"/api/v1/projects/{PROJECT_ID}/strings/import",
            files={"file": ("upload.xlsx", xlsx_bytes, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")},
            data={"build_id": str(BUILD_ID), "auto_create_keys": "true", "dry_run": "true"},
        )
        assert mp.status_code == 200, mp.text
        assert mp.json()["updated_entries_count"] == 1
        assert mp.json()["diffs"][0]["after_text"] == "+20% 공격력"

        # JSON body import also accepted
        js = api.post(
            f"/api/v1/projects/{PROJECT_ID}/strings/import",
            json={
                "build_id": str(BUILD_ID),
                "locale_id": str(LOCALE_KO),
                "format": "csv",
                "content": "string_id,text\nATK_BUFF,+30% 공격력\n",
                "auto_create_keys": True,
                "dry_run": True,
            },
        )
        assert js.status_code == 200, js.text
        assert js.json()["diffs"][0]["after_text"] == "+30% 공격력"

        # Invalid JSON schema returns 422 VALIDATION_ERROR (never 500)
        bad_json = api.post(
            f"/api/v1/projects/{PROJECT_ID}/strings/import",
            json={"build_id": "not-a-uuid", "content": ""},
        )
        assert bad_json.status_code == 422
        assert bad_json.json()["error"]["code"] == "VALIDATION_ERROR"

        # Unsupported content type rejected with 415
        bad_ct = api.post(
            f"/api/v1/projects/{PROJECT_ID}/strings/import",
            content=b"plain",
            headers={"Content-Type": "text/plain"},
        )
        assert bad_ct.status_code == 415
    finally:
        app.dependency_overrides.clear()

"""PostgreSQL 17 integration tests for M4-3a Strings Export/Import API.

Exercises real SQLAlchemy transactions (including ``READ COMMITTED`` isolation,
``string_keys`` auto-creation, upsert, and CSV/XLSX/JSON round-trip with
``strip_formula_escape``) against an isolated PostgreSQL 17 database.
Run with: ``python backend/tools/run_postgres_tests.py tests/backend/test_string_io_pg.py``
"""
from __future__ import annotations

from conftest import created


def test_strings_export_import_real_pg_roundtrip(client, catalog):
    p = catalog["p"]
    build_id = catalog["build"]["id"]
    locale_id = catalog["locale"]["id"]
    locale_code = catalog["locale"]["code"]

    # Seed one formula-prefixed game string verbatim in DB.
    key = created(client, p + "/string-keys", {"string_id": "ATK_BUFF"})
    created(
        client,
        p + "/strings",
        {"build_id": build_id, "locale_id": locale_id, "string_id": "ATK_BUFF", "text": "+10% 공격력"},
    )
    assert key["string_id"] == "ATK_BUFF"

    # 1. Export CSV / XLSX / JSON from real PostgreSQL 17.
    csv_res = client.get(f"{p}/strings/export", params={"format": "csv", "build_id": build_id})
    assert csv_res.status_code == 200, csv_res.text
    assert csv_res.content.startswith(b"\xef\xbb\xbf")
    assert "'+10% 공격력" in csv_res.content.decode("utf-8-sig")

    xlsx_res = client.get(f"{p}/strings/export", params={"format": "xlsx", "build_id": build_id})
    assert xlsx_res.status_code == 200, xlsx_res.text
    assert xlsx_res.content[:2] == b"PK"

    json_res = client.get(f"{p}/strings/export", params={"format": "json", "build_id": build_id})
    assert json_res.status_code == 200, json_res.text
    assert json_res.json()["items"][0]["text"] == "+10% 공격력"

    # 2. Exported XLSX round-trip with strip_formula_escape=true -> unchanged, no DB write in dry_run.
    dry_xlsx = client.post(
        f"{p}/strings/import",
        data={
            "build_id": build_id,
            "locale_id": locale_id,
            "dry_run": "true",
            "strip_formula_escape": "true",
        },
        files={
            "file": (
                "exported.xlsx",
                xlsx_res.content,
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
        },
    )
    assert dry_xlsx.status_code == 200, dry_xlsx.text
    dry_body = dry_xlsx.json()
    assert dry_body["applied"] is False
    assert dry_body["error_count"] == 0
    assert dry_body["unchanged_count"] == 1

    # 3. Multipart CSV import (dry_run=false): creates new key+entry and updates existing entry in real PG17.
    csv_upload = (
        "string_id,locale_code,text\n"
        f"ATK_BUFF,{locale_code},+25% 공격력\n"
        f"NEW_HUD,{locale_code},-50 HP\n"
    ).encode("utf-8")
    apply_res = client.post(
        f"{p}/strings/import",
        data={
            "build_id": build_id,
            "locale_id": locale_id,
            "auto_create_keys": "true",
            "dry_run": "false",
        },
        files={"file": ("update.csv", csv_upload, "text/csv")},
    )
    assert apply_res.status_code == 200, apply_res.text
    applied = apply_res.json()
    assert applied["applied"] is True
    assert applied["created_keys_count"] == 1
    assert applied["created_entries_count"] == 1
    assert applied["updated_entries_count"] == 1
    assert applied["error_count"] == 0

    # Verify verbatim DB persistence (no leading single-quote added on import).
    listed = client.get(f"{p}/strings", params={"build_id": build_id, "locale_id": locale_id})
    assert listed.status_code == 200
    by_id = {row["string_id"]: row["text"] for row in listed.json()["items"]}
    assert by_id == {"ATK_BUFF": "+25% 공격력", "NEW_HUD": "-50 HP"}

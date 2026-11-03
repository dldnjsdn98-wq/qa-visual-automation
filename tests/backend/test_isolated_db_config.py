"""Pure adapter regressions; collect ONLY with --noconftest and plugins disabled.

No backend.app/Settings/driver imports, database, sockets, subprocess or data writes.
Compose assertions concern saved source only, not interpolation/engine validation.
"""
from contextlib import redirect_stderr, redirect_stdout
import importlib.util
import io
import json
import os
from pathlib import Path
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "backend" / "dev" / "isolated-db"
EXAMPLE = CONFIG / "connection-settings.example.json"
SPEC = importlib.util.spec_from_file_location(
    "isolated_connection_settings", CONFIG / "connection_settings.py"
)
ADAPTER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ADAPTER)


class IsolatedDbConfigTests(unittest.TestCase):
    def test_complete_host_and_container_settings(self):
        common = {
            "POSTGRES_DB": "qa_visual_proto_isolated",
            "POSTGRES_USER": "qa_visual",
            "POSTGRES_PASSWORD": "synthetic-only",
        }
        self.assertEqual(ADAPTER.settings_for("host", "synthetic-only"), {
            **common,
            "DATABASE_HOST": "127.0.0.1",
            "DATABASE_PORT": "5434",
            "STORAGE_ROOT": str(ROOT / "storage" / "prototype-isolated-20261014").replace("\\", "/"),
        })
        self.assertEqual(ADAPTER.settings_for("container", "synthetic-only"), {
            **common,
            "DATABASE_HOST": "isolated-postgres",
            "DATABASE_PORT": "5432",
            "STORAGE_ROOT": "/app/storage/prototype-isolated-20261014",
        })

    def test_missing_secret_has_no_default(self):
        with self.assertRaises(TypeError):
            ADAPTER.settings_for("host")

    def test_blank_and_nonstring_secrets_fail_closed(self):
        for target in ("host", "container"):
            for secret in (None, "", " ", "\t\r\n", "\u3000", 0, False, b"synthetic", [], {}):
                with self.subTest(target=target, secret_type=type(secret).__name__):
                    with self.assertRaisesRegex(ValueError, "^ISOLATED_PASSWORD_REQUIRED$"):
                        ADAPTER.settings_for(target, secret)

    def test_invalid_targets_are_rejected(self):
        for target in (None, "", "HOST", "default", "postgres", "127.0.0.1", 0, [], {}):
            with self.subTest(target_type=type(target).__name__):
                with self.assertRaisesRegex(ValueError, "^ISOLATED_TARGET_REQUIRED$"):
                    ADAPTER.settings_for(target, "synthetic-only")

    def test_unicode_reserved_secret_preserved_without_output_or_file_write(self):
        secret = "  \ud55c\uae00\U0001f511 :/@?#$%\\\"' \u00e9  "
        stdout, stderr = io.StringIO(), io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr), \
                mock.patch.object(Path, "write_text", side_effect=AssertionError("NO_WRITES")), \
                mock.patch.object(Path, "write_bytes", side_effect=AssertionError("NO_WRITES")):
            for target in ("host", "container"):
                self.assertEqual(ADAPTER.settings_for(target, secret)["POSTGRES_PASSWORD"], secret)
        self.assertEqual(stdout.getvalue(), "")
        self.assertEqual(stderr.getvalue(), "")

    def test_independent_calls_do_not_share_mutable_settings(self):
        first = ADAPTER.settings_for("host", "synthetic-first")
        first["DATABASE_HOST"] = "mutated"
        first["STORAGE_ROOT"] = "mutated"
        first["extra"] = "mutated"
        second = ADAPTER.settings_for("host", "synthetic-second")
        container = ADAPTER.settings_for("container", "synthetic-third")
        self.assertIsNot(first, second)
        self.assertEqual(second["DATABASE_HOST"], "127.0.0.1")
        self.assertTrue(second["STORAGE_ROOT"].endswith("/storage/prototype-isolated-20261014"))
        self.assertNotIn("extra", second)
        self.assertEqual(second["POSTGRES_PASSWORD"], "synthetic-second")
        self.assertEqual(container["DATABASE_HOST"], "isolated-postgres")
        self.assertEqual(container["POSTGRES_PASSWORD"], "synthetic-third")

    def test_no_ambient_env_or_root_dotenv_fallback(self):
        poison = {key: "SYNTHETIC_AMBIENT" for key in (
            "POSTGRES_DB", "POSTGRES_USER", "POSTGRES_PASSWORD", "DATABASE_HOST",
            "DATABASE_PORT", "STORAGE_ROOT", "QA_ISOLATED_DB_PASSWORD",
        )}
        real_read_text = Path.read_text
        reads = []

        def only_example(path, *args, **kwargs):
            if path != EXAMPLE:
                raise AssertionError("UNAPPROVED_CONFIG_READ")
            reads.append(path)
            return real_read_text(path, *args, **kwargs)

        with mock.patch.dict(os.environ, poison, clear=True), \
                mock.patch.object(Path, "read_text", only_example):
            for target in ("host", "container"):
                settings = ADAPTER.settings_for(target, "synthetic-explicit")
                self.assertNotIn("SYNTHETIC_AMBIENT", settings.values())
                self.assertEqual(settings["POSTGRES_PASSWORD"], "synthetic-explicit")
            with self.assertRaisesRegex(ValueError, "^ISOLATED_PASSWORD_REQUIRED$"):
                ADAPTER.settings_for("host", None)
        self.assertEqual(reads, [EXAMPLE, EXAMPLE])

    def test_saved_compose_contract_has_required_secret_and_separate_data(self):
        compose = json.loads((CONFIG / "compose.json").read_text(encoding="utf-8"))
        service = compose["services"]["isolated-postgres"]
        self.assertEqual(set(compose["services"]), {"isolated-postgres"})
        self.assertEqual(compose["name"], "qa-visual-proto-isolated-20261014")
        self.assertEqual(service["ports"], ["127.0.0.1:5434:5432"])
        self.assertRegex(service["environment"]["POSTGRES_PASSWORD"],
                         r"^\$\{QA_ISOLATED_DB_PASSWORD:\?[^}]+\}$")
        self.assertEqual(service["volumes"], ["isolated_pgdata:/var/lib/postgresql/data"])
        self.assertEqual(compose["volumes"], {"isolated_pgdata": {"external": False}})
        self.assertEqual(compose["networks"], {
            "isolated_db": {"driver": "bridge", "external": False},
        })
        example = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        for settings in example["targets"].values():
            self.assertNotIn("POSTGRES_PASSWORD", settings)
        assignments = [line for line in
                       (CONFIG / "compose-inputs.env.example").read_text(encoding="utf-8").splitlines()
                       if line.strip() and not line.lstrip().startswith("#")]
        self.assertEqual(assignments, [])

# Collection observer12 independent static prereview

Disposition: PASS_STATIC_COLLECTION_PLUGIN for the exact collection-only invocation described below. No collection or runtime check was executed by reviewer. Requested reused Mill Sol/high; actual model unverified. Authority: PHASE-3-observer-focused-validation-01.md.

Reviewed .orchestration/reports/BACKEND-OCR-001-collection-observer-12/observer_inventory12.py as text and independently hashed SHA2563a2745f747f6bfdd42b8cb5ba465357a96931a3bf1b66d7fc42e1dd1b859dabe.

## Side effects and selection

Top-level imports are json, pathlib.Path and sys only. No application/native/process/network imports or operations are introduced. pytest_configure rejects anything except collectonly=true and the one exact positional node tests/backend/test_ocr_containment.py::test_native_pressure_and_owned_tree_cleanup[shortpeak]. The collection_finish hook observes modules and selected item identities; it never requests fixture setup or invokes tests. It requires exactly one matching item after recording its evidence. Any mismatch or forbidden module raises and must be treated as collection failure, regardless of an existing modules.json.

Approved proposed command shape uses the existing interpreter -B -m pytest --noconftest -p no:cacheprovider -o addopts= -p observer_inventory12 --collect-only followed by that exact node, cwd C:/Dev/qa-visual-automation. Parent supplies PYTEST_DISABLE_PLUGIN_AUTOLOAD=1, bytecode suppression, removes native activation flags, and replaces process PYTHONPATH with only the plugin directory; -m from project cwd preserves ordinary project import resolution. Do not use -I here to silently remove the explicitly required plugin/project discovery. Environment values are not dumped by this plugin. Parent owns exact command/source preflight and fresh output preparation.

## Inventory and exclusions

Inventory consists of sys.modules keys, nodeids, item count, collect-only marker and forbidden names; no module values, settings, environment, credentials or file contents are serialized. Module count4096, per-name512characters and encoded output262144bytes are checked. These bound accepted inventory/output; serialization/sorting are not claimed to provide strict allocation or latency limits under adversarial module mutation.

Forbidden names are conftest or any .conftest suffix, and exact/prefix children of backend.app.db, backend.app.config, backend.app.workers.ocr, sqlalchemy, psycopg, fastapi, paddle, paddleocr, torch, onnxruntime and transformers. Boundary matching correctly allows backend.app.workers.ocr_containment and ocr_child_environment. Parent must inspect the full inventory as well: this is a finite denylist, not proof that every possible application/provider module is excluded (for example paddlex is not explicitly listed). The known applied selected-test import graph uses pytest, stdlib, ordinary production containment and the shared stdlib-only environment helper; --noconftest and disabled plugin autoload remove the previously identified heavy edges.

This is an observation/validation hook after collection, not a sandbox that prevents an unexpected import from occurring. Its inventory is a point-in-time sys.modules snapshot, not a trace of modules imported and then removed. Unexpected application/provider names require parent review/HOLD, not a broad provider-absence claim based solely on forbidden_module_names=[]. No such unexpected modules are alleged from static source review.

## Output and result gate

The sole write resolves to .orchestration/reports/BACKEND-OCR-001-observer-validation-evidence-12/collection/modules.json via the plugin's fixed location. Exclusive xb creation refuses overwrite; no arbitrary output argument, directory creation, deletion or mutation of product files exists. Parent must supply the fresh evidence directory; existing/missing/unwritable output fails without retry. Write closure flushes through normal file close; no fsync/atomic publication guarantee is claimed. On interrupted/failed output, missing/partial JSON cannot constitute PASS.

For actual acceptance inspect outer exit/logs and complete bounded JSON, exact one node and collect_only, no forbidden/unexpected heavy imports, plugin/hash identity and applied source stability. A written inventory alone is insufficient because mismatch detection deliberately occurs after evidence writing. Collection result is distinct from all test execution and native qualification.

Only this new prereview file was written. No plugin/product imports, pytest/collection, native/Docker/DB/model calls, source writes or ACL operations by reviewer. Parent is the sole collection executor; this prereview permits no duplicate execution. Later independent result review12 remains pending all four authorized saved outcomes. Windows3/historicalcleanup2 and04/08/AC/admission gates remain unchanged.

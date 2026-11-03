"""Independent finite OCR31210 contract oracle; all facts are synthetic.

TESTS ONLY claim: this file and preparation_guard_fixtures.py.
Requested gpt-6.1-sol/high; actual unverified. Author execution: NOT_RUN.
Parent owns the integrated necessary-one/maximum-two invocation cycle.
Expected values come from the accepted 30357-byte contract, never guard constants.
"""

import ast
import builtins
from copy import deepcopy
import importlib.util
import io
from pathlib import Path
import sys

import pytest


TEST_DIRECTORY = Path(__file__).parent
GUARD_SOURCE = Path(__file__).parents[2] / "worker" / "ocr" / "preparation_guard.py"


def _load_file(name, path):
    # Bypass worker.__init__/worker.ocr.__init__ and their native import chain.
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


fx = _load_file("synthetic_ocr31210_test_fixtures", TEST_DIRECTORY / "preparation_guard_fixtures.py")


@pytest.fixture(scope="module")
def guard():
    before = {name: module for name, module in sys.modules.items()
              if name == "worker" or name.startswith("worker.")}
    module = _load_file("standalone_ocr31210_test_guard", GUARD_SOURCE)
    after = {name: module for name, module in sys.modules.items()
             if name == "worker" or name.startswith("worker.")}
    assert after == before, "Direct loading must not import the worker/native package chain"
    return module


def expected(stage, verdict="BLOCKED", reasons=(), next_step="NONE"):
    """Literal contract output shell; callers provide literal oracle decisions."""
    return {
        "contract_id": "ocr31210-preparation-guard-v1-20261009-01",
        "candidate_id": "paddleocr-unified-medium-windows-amd64-cpython31210-candidate-v1",
        "stage": stage,
        "verdict": verdict,
        "reasons": [{"code": code, "subject": subject} for code, subject in reasons],
        "next_step": next_step,
        "evidence_scope": "CALLER_SUPPLIED_CONSISTENCY_ONLY",
        "execute": False,
        "cleanup": "NONE",
        "partial_candidate": "KEEP_IF_PRESENT",
        "registered": False,
        "qualified": False,
        "available": False,
        "admission": False,
    }


def assert_plan(guard, stage, data, want):
    before = deepcopy(data)
    first = guard.evaluate_preparation(stage, data)
    assert first == want
    # Dict equality alone considers 0 == False; enforce actual boolean flags.
    for key in ("execute", "registered", "qualified", "available", "admission"):
        assert first[key] is False
    assert data == before, "Evaluation must not mutate caller facts or their order"
    assert guard.evaluate_preparation(stage, data) == want
    assert data == before
    reordered = deepcopy(data)
    if type(reordered) is dict:
        for phase in ("pre", "created", "installed"):
            snapshot = reordered.get(phase)
            if type(snapshot) is dict and type(snapshot.get("nodes")) is list:
                snapshot["nodes"].reverse()
    reordered_before = deepcopy(reordered)
    assert guard.evaluate_preparation(stage, reordered) == want
    assert reordered == reordered_before


# All 39 rows have independent, explicit stage/verdict/next-step/reason values.
# Subjects are contract paths/labels, never a guard-produced list or constant.
ORACLE = (
    (1, "PRE_CREATE", "PLAN_CREATE", "CREATE_REQUIRES_SEPARATE_PACKET", ()),
    (2, "POST_CREATE", "PLAN_INSTALL", "INSTALL_REQUIRES_SEPARATE_PACKET", ()),
    (3, "POST_INSTALL", "PLAN_REVIEW_PREPARATION", "SUBMIT_PREPARATION_FOR_REVIEW", ()),
    (4, "PRE_CREATE", "BLOCKED", "NONE", (("IDENTITY_MISMATCH", "identity"),)),
    (5, "PRE_CREATE", "BLOCKED", "NONE", (("TARGET_COLLISION", "pre.target"),)),
    (6, "PRE_CREATE", "BLOCKED", "NONE", (("EVIDENCE_DENIED", "pre.target"),)),
    (7, "PRE_CREATE", "BLOCKED", "NONE", (("EVIDENCE_UNKNOWN", "pre.target"),)),
    (8, "PRE_CREATE", "BLOCKED", "NONE", (("INPUT_INVALID", "input"),)),
    (9, "PRE_CREATE", "BLOCKED", "NONE", (("NODE_SET_MISMATCH", "pre.nodes"),)),
    (10, "PRE_CREATE", "BLOCKED", "NONE", (("LINK_OR_ALIAS", "C:/Dev"),)),
    (11, "PRE_CREATE", "BLOCKED", "NONE", (("EVIDENCE_MISSING", "C:/Dev"),)),
    (12, "PRE_CREATE", "BLOCKED", "NONE", (("PATH_MISMATCH", "paths.candidate"),)),
    (13, "PRE_CREATE", "BLOCKED", "NONE", (("PATH_INVALID", "paths.candidate"),)),
    (14, "PRE_CREATE", "BLOCKED", "NONE", (("PATH_MISMATCH", "paths.scratch"),)),
    (15, "PRE_CREATE", "BLOCKED", "NONE", (("RUNTIME_MISMATCH", "pre.launcher_runtime"),)),
    (16, "PRE_CREATE", "BLOCKED", "NONE", (("LOCK_PIN_MISMATCH", "pre.lock_pin"),)),
    (17, "PRE_CREATE", "BLOCKED", "NONE", (("EVIDENCE_UNKNOWN", "pre.wheel_pin"),)),
    (18, "PRE_CREATE", "BLOCKED", "NONE", (("OVERLAP_UNRESOLVED", "pre.quiescence"),)),
    (19, "POST_CREATE", "BLOCKED", "NONE", (("CREATE_FAILED", "created.result"),)),
    (20, "POST_CREATE", "BLOCKED", "NONE", (("RESULT_UNCONFIRMED", "created.result"),)),
    (21, "POST_CREATE", "BLOCKED", "NONE", (("RUNTIME_MISMATCH", "created.runtime"),)),
    (22, "POST_CREATE", "BLOCKED", "NONE", (("CHAIN_MISMATCH", "created.binding"),)),
    (23, "POST_CREATE", "BLOCKED", "NONE", (("LINK_OR_ALIAS", fx.ROOT),)),
    (24, "POST_CREATE", "BLOCKED", "NONE", (("LAYOUT_MISMATCH", "created.layout.scratch"),)),
    (25, "POST_CREATE", "BLOCKED", "NONE", (("LINK_OR_ALIAS", fx.LOCK),)),
    (26, "POST_INSTALL", "BLOCKED", "NONE", (("INSTALL_FAILED", "installed.result"),)),
    (27, "POST_INSTALL", "BLOCKED", "NONE", (("RESULT_UNCONFIRMED", "installed.result"),)),
    (28, "POST_INSTALL", "BLOCKED", "NONE", (("IDENTITY_CHANGED", fx.ROOT),)),
    (29, "POST_INSTALL", "BLOCKED", "NONE", (("INSTALLED_SET_MISMATCH", "installed.installed_set"),)),
    (30, "PRE_CREATE", "BLOCKED", "NONE", (("INPUT_INVALID", "input"),)),
    (31, "PRE_CREATE", "PLAN_CREATE", "CREATE_REQUIRES_SEPARATE_PACKET", ()),
    (32, "PRE_CREATE", "BLOCKED", "NONE", (("EVIDENCE_DENIED", "pre.target"),
                                           ("LOCK_PIN_MISMATCH", "pre.lock_pin"))),
    (33, "POST_CREATE", "BLOCKED", "NONE", (("LINK_OR_ALIAS", "created.layout"),)),
    (34, "POST_CREATE", "BLOCKED", "NONE", (("IDENTITY_CHANGED", fx.LAUNCHER),)),
    (35, "POST_CREATE", "PLAN_INSTALL", "INSTALL_REQUIRES_SEPARATE_PACKET", ()),
    (36, "POST_CREATE", "BLOCKED", "NONE", (("LAYOUT_MISMATCH", "created.layout.paddlex_cache"),)),
    (37, "POST_CREATE", "BLOCKED", "NONE", (("EVIDENCE_DENIED", "pre.target"),)),
    (38, "POST_CREATE", "BLOCKED", "NONE", (("INPUT_INVALID", "input"),)),
    (39, "POST_CREATE", "BLOCKED", "NONE", (("CREATE_FAILED", "created.result"),)),
)


@pytest.mark.parametrize("case,stage,verdict,next_step,reasons", ORACLE,
                         ids=["contract-%02d" % row[0] for row in ORACLE])
def test_complete_39_row_oracle(guard, case, stage, verdict, next_step, reasons):
    assert_plan(guard, stage, fx.oracle_input(case), expected(stage, verdict, reasons, next_step))


@pytest.mark.parametrize("key,value", (("machine", "ARM64"), ("pointer_bits", 32)))
def test_row15_specified_arch_variants(guard, key, value):
    data = fx.f0()
    data["pre"]["launcher_runtime"]["value"][key] = value
    assert_plan(guard, "PRE_CREATE", data, expected("PRE_CREATE", reasons=(
        ("RUNTIME_MISMATCH", "pre.launcher_runtime"),)))


def test_row17_specified_wheel_count_variant(guard):
    data = fx.f0()
    data["pre"]["wheel_pin"]["value"]["artifact_count"] = 73
    assert_plan(guard, "PRE_CREATE", data, expected("PRE_CREATE", reasons=(
        ("WHEEL_PIN_MISMATCH", "pre.wheel_pin"),)))


def put(data, path, value):
    owner = data
    for key in path[:-1]:
        owner = owner[key]
    owner[path[-1]] = value


# Bounded global-schema cases: no observations or metadata from this host.
BAD_FIELDS = (
    (("candidate_id",), None),
    (("contract_id",), ""),
    (("cycle_id",), "BAD-CYCLE"),
    (("cycle_id",), "a" * 65),
    (("paths", "project"), "C:/" + "x" * 510),
    (("baseline", "profile_id"), "x" * 161),
    (("baseline", "canonical_digest"), "A" * 64),
    (("pre", "target"), None),
    (("pre", "target", "state"), "ABSENT"),
    (("pre", "target", "state"), ["MISSING"]),
    (("pre", "target", "source_ref"), None),
    (("pre", "target", "value"), {}),
    (("pre", "quiescence", "value"), 1),
    (("pre", "quiescence", "source_ref"), ""),
    (("pre", "nodes"), ()),
    (("pre", "nodes", 0, "fact", "value", "kind"), "SYMLINK"),
    (("pre", "nodes", 0, "fact", "value", "reparse"), 0),
    (("pre", "nodes", 0, "fact", "value", "hardlink_count"), True),
    (("pre", "nodes", 0, "fact", "value", "object_id"), "fake-\u2603"),
    (("pre", "nodes", 0, "fact", "value", "object_id"), "fake-\n"),
    (("pre", "launcher_runtime", "value", "pointer_bits"), True),
    (("pre", "launcher_runtime", "value", "system_site_packages"), 0),
    (("pre", "lock_pin", "value", "byte_size"), True),
    (("pre", "lock_pin", "value", "sha256"), "0" * 63),
    (("pre", "wheel_pin", "value", "comparison_mismatches"), "none"),
    (("pre", "wheel_pin", "value", "comparison_mismatches"), [None]),
)


@pytest.mark.parametrize("path,value", BAD_FIELDS,
                         ids=["schema-%02d" % i for i in range(len(BAD_FIELDS))])
def test_hostile_basic_types_and_fact_shapes(guard, path, value):
    data = fx.f0()
    put(data, path, value)
    assert_plan(guard, "PRE_CREATE", data, expected("PRE_CREATE", reasons=(("INPUT_INVALID", "input"),)))


@pytest.mark.parametrize("value", (None, False, 1, "input", [], ()))
def test_hostile_top_level_types(guard, value):
    assert_plan(guard, "PRE_CREATE", value, expected("PRE_CREATE", reasons=(("INPUT_INVALID", "input"),)))


@pytest.mark.parametrize("stage", (None, False, 1, "", "POST_NATIVE", ["PRE_CREATE"], {"stage": "PRE_CREATE"}))
def test_hostile_stage_is_not_echoed(guard, stage):
    assert_plan(guard, stage, fx.f0(), expected(None, reasons=(("INPUT_INVALID", "input"),)))


@pytest.mark.parametrize("owner_path,extra", (
    ((), "trusted"), (("baseline",), "qualified"), (("paths",), "other"),
    (("pre",), "approved"), (("pre", "target"), "verified"),
    (("pre", "nodes", 0), "receipt"), (("pre", "nodes", 0, "fact", "value"), "available"),
))
def test_extra_claims_rejected_globally(guard, owner_path, extra):
    data = fx.f0()
    owner = data
    for key in owner_path:
        owner = owner[key]
    owner[extra] = True
    assert_plan(guard, "PRE_CREATE", data, expected("PRE_CREATE", reasons=(("INPUT_INVALID", "input"),)))


@pytest.mark.parametrize("state", ("OBSERVED", "MISSING", "UNKNOWN", "DENIED"))
def test_invalid_fact_value_source_combinations(guard, state):
    data = fx.f0()
    data["pre"]["target"] = {"state": state, "value": None, "source_ref": None}
    if state in ("UNKNOWN", "DENIED"):
        data["pre"]["target"]["value"] = fx.node(fx.ROOT, "DIRECTORY", "fake-unusable")
    assert_plan(guard, "PRE_CREATE", data, expected("PRE_CREATE", reasons=(("INPUT_INVALID", "input"),)))


@pytest.mark.parametrize("state,code", (("MISSING", "EVIDENCE_MISSING"),
                                        ("UNKNOWN", "EVIDENCE_UNKNOWN"),
                                        ("DENIED", "EVIDENCE_DENIED")))
def test_required_node_fact_states_not_absence(guard, state, code):
    data = fx.f0()
    fx.node_fact(data, "pre", "C:/Dev").update(fx.absent(state))
    assert_plan(guard, "PRE_CREATE", data, expected("PRE_CREATE", reasons=((code, "C:/Dev"),)))


@pytest.mark.parametrize("case_variant,conflict", ((False, False), (True, False), (False, True)))
def test_duplicate_subjects_are_global_shape_errors(guard, case_variant, conflict):
    data = fx.f1()
    data["pre"]["target"] = fx.absent("DENIED")
    duplicate = deepcopy(data["created"]["nodes"][1])
    if case_variant:
        duplicate["subject"] = duplicate["subject"].upper()
        for key in ("path", "resolved_path"):
            duplicate["fact"]["value"][key] = duplicate["fact"]["value"][key].upper()
    if conflict:
        duplicate["fact"]["value"]["object_id"] = "fake-conflicting-object"
    data["created"]["nodes"].append(duplicate)
    assert_plan(guard, "POST_CREATE", data, expected("POST_CREATE", reasons=(("INPUT_INVALID", "input"),)))


@pytest.mark.parametrize("stage,builder,edit", (
    ("PRE_CREATE", fx.f1, "none"),
    ("POST_CREATE", fx.f0, "none"),
    ("POST_CREATE", fx.f2, "none"),
    ("POST_INSTALL", fx.f1, "none"),
    ("POST_INSTALL", fx.f2, "remove-created"),
))
def test_requested_stage_container_shape(guard, stage, builder, edit):
    data = builder()
    if edit == "remove-created":
        data["created"] = None
    assert_plan(guard, stage, data, expected(stage, reasons=(("INPUT_INVALID", "input"),)))


HOSTILE_PATHS = (
    "C:\\Dev\\qa-visual-automation",
    "C:/Dev/../candidate",
    "C:/Dev/./candidate",
    "C:/Dev//candidate",
    "C:/Dev/candidate/",
    "C:/Dev/candidate.",
    "C:/Dev/candidate ",
    "C:/Dev/candidate:stream",
    "//server/share/candidate",
    "\\\\?\\C:\\Dev\\candidate",
    "C:/Dev/CON.txt",
    "C:/Dev/prn",
    "C:/Dev/AuX.bin",
    "C:/Dev/NUL",
    "C:/Dev/com1.dll",
    "C:/Dev/LpT9.log",
    "C:/Dev/a<b",
    "C:/Dev/a>b",
    'C:/Dev/a"b',
    "C:/Dev/a|b",
    "C:/Dev/a?b",
    "C:/Dev/a*b",
    "D:/Dev/candidate",
)


@pytest.mark.parametrize("path", HOSTILE_PATHS)
def test_hostile_windows_paths_not_repaired(guard, path):
    data = fx.f0()
    data["paths"]["candidate"] = path
    assert_plan(guard, "PRE_CREATE", data, expected("PRE_CREATE", reasons=(("PATH_INVALID", "paths.candidate"),)))


@pytest.mark.parametrize("role,path", (
    ("candidate", fx.ROOT + "-sibling"),
    ("scratch", fx.ROOT + "/scratch-sibling"),
    ("paddle_cache", fx.PATHS["paddlex_cache"]),
    ("paddlex_cache", fx.ROOT + "-lookalike/cache/paddlex"),
    ("scratch", fx.PROJECT + "/.venv/scratch"),
))
def test_contained_siblings_and_protected_layout_paths_mismatch(guard, role, path):
    data = fx.f0()
    data["paths"][role] = path
    assert_plan(guard, "PRE_CREATE", data, expected("PRE_CREATE", reasons=(("PATH_MISMATCH", "paths." + role),)))


@pytest.mark.parametrize("stage,builder,verdict,next_step", (
    ("POST_CREATE", fx.f1, "PLAN_INSTALL", "INSTALL_REQUIRES_SEPARATE_PACKET"),
    ("POST_INSTALL", fx.f2, "PLAN_REVIEW_PREPARATION", "SUBMIT_PREPARATION_FOR_REVIEW"),
))
def test_ascii_case_paths_across_bound_phases(guard, stage, builder, verdict, next_step):
    assert_plan(guard, stage, fx.ascii_case_variant(builder()), expected(stage, verdict, (), next_step))


@pytest.mark.parametrize("phase,path", (("pre", "C:/Dev"), ("created", fx.ROOT)))
def test_node_resolved_path_syntax_precedes_alias(guard, phase, path):
    data = fx.f0() if phase == "pre" else fx.f1()
    fx.node_fact(data, phase, path)["value"]["resolved_path"] = "C:/Dev/NUL.txt"
    stage = "PRE_CREATE" if phase == "pre" else "POST_CREATE"
    assert_plan(guard, stage, data, expected(stage, reasons=(("PATH_INVALID", path),)))


def test_layout_invalid_path_uses_fixed_role_subject(guard):
    data = fx.f1()
    leaf = fx.node(fx.PATHS["scratch"], "DIRECTORY", "fake-invalid-scratch")
    leaf["resolved_path"] = "C:/Synthetic/AUX.txt"
    data["created"]["layout"]["scratch"] = fx.observed(leaf)
    assert_plan(guard, "POST_CREATE", data, expected("POST_CREATE", reasons=(
        ("PATH_INVALID", "created.layout.scratch"),)))


@pytest.mark.parametrize("phase,path", (("pre", "C:/"), ("pre", fx.PROJECT + "/worker"),
                                       ("created", fx.ROOT + "/cache")))
def test_missing_required_ancestry_subjects(guard, phase, path):
    data = fx.f0() if phase == "pre" else fx.f1()
    data[phase]["nodes"] = [entry for entry in data[phase]["nodes"] if entry["subject"] != path]
    stage = "PRE_CREATE" if phase == "pre" else "POST_CREATE"
    assert_plan(guard, stage, data, expected(stage, reasons=(("NODE_SET_MISMATCH", phase + ".nodes"),)))


def test_unexpected_node_not_observed_or_promoted(guard):
    data = fx.f0()
    data["pre"]["nodes"].append(fx.entry("C:/Synthetic/Unrequested", "DIRECTORY", "fake-extra"))
    assert_plan(guard, "PRE_CREATE", data, expected("PRE_CREATE", reasons=(("NODE_SET_MISMATCH", "pre.nodes"),)))


def test_identity_and_path_gate_precedes_pre_evidence(guard):
    data = fx.f0()
    data["candidate_id"] = "synthetic-wrong-candidate"
    data["paths"]["candidate"] = "C:/Synthetic/../candidate"
    data["paths"]["scratch"] = fx.PATHS["model_root"]
    data["pre"]["target"] = fx.absent("DENIED")
    assert_plan(guard, "PRE_CREATE", data, expected("PRE_CREATE", reasons=(
        ("IDENTITY_MISMATCH", "identity"),
        ("PATH_INVALID", "paths.candidate"),
        ("PATH_MISMATCH", "paths.scratch"),
    )))


def test_reason_order_and_ascii_subject_ties(guard):
    data = fx.f0()
    data["pre"]["target"] = fx.absent("DENIED")
    data["pre"]["wheel_pin"] = fx.absent("DENIED")
    fx.node_fact(data, "pre", "C:/Dev").update(fx.absent("UNKNOWN"))
    data["pre"]["lock_pin"] = fx.absent()
    data["pre"]["quiescence"]["value"] = False
    data["pre"]["launcher_runtime"]["value"]["version"] = "3.12.14"
    assert_plan(guard, "PRE_CREATE", data, expected("PRE_CREATE", reasons=(
        ("EVIDENCE_DENIED", "pre.target"), ("EVIDENCE_DENIED", "pre.wheel_pin"),
        ("EVIDENCE_UNKNOWN", "C:/Dev"), ("EVIDENCE_MISSING", "pre.lock_pin"),
        ("OVERLAP_UNRESOLVED", "pre.quiescence"),
        ("RUNTIME_MISMATCH", "pre.launcher_runtime"),
    )))


@pytest.mark.parametrize("phase,field", (
    ("created", "nodes"), ("created", "runtime"), ("created", "layout"),
    ("installed", "nodes"), ("installed", "runtime"), ("installed", "layout"),
    ("installed", "lock_pin"), ("installed", "wheel_pin"), ("installed", "installed_set"),
))
def test_clean_reached_phase_requires_each_nullable_field(guard, phase, field):
    data = fx.f1() if phase == "created" else fx.f2()
    data[phase][field] = None
    stage = "POST_CREATE" if phase == "created" else "POST_INSTALL"
    assert_plan(guard, stage, data, expected(stage, reasons=(("INPUT_INVALID", "input"),)))


def test_structurally_invalid_later_fact_precedes_earlier_blocker(guard):
    data = fx.f2()
    data["pre"]["target"] = fx.absent("DENIED")
    data["created"]["result"]["value"]["exit_code"] = 1
    data["installed"]["runtime"]["value"] = None
    assert_plan(guard, "POST_INSTALL", data, expected("POST_INSTALL", reasons=(("INPUT_INVALID", "input"),)))


def test_failed_create_stops_before_installed_clean_nulls(guard):
    data = fx.f2()
    data["created"]["result"]["value"]["exit_code"] = 1
    fx.null_postdata(data, "created")
    fx.null_postdata(data, "installed")
    data["installed"]["parent_ref"] = "synthetic:wrong-parent"
    assert_plan(guard, "POST_INSTALL", data, expected("POST_INSTALL", reasons=(("CREATE_FAILED", "created.result"),)))


@pytest.mark.parametrize("phase,edit,subject", (
    ("pre", "cycle", "pre.binding"),
    ("created", "cycle", "created.binding"),
    ("created", "ref", "created.binding"),
    ("created", "parent", "created.binding"),
    ("installed", "ref", "installed.binding"),
    ("installed", "parent", "installed.binding"),
    ("created", "operation", "created.result"),
    ("installed", "operation", "installed.result"),
    ("created", "executable", "created.result"),
    ("installed", "target", "installed.result"),
))
def test_bindings_precede_result_and_conditional_nulls(guard, phase, edit, subject):
    data = fx.f2() if phase == "installed" else fx.f1()
    if edit == "cycle":
        data[phase]["cycle_id"] = "synthetic-other-cycle"
    elif edit == "ref":
        data[phase]["snapshot_ref"] = "synthetic:pre"
    elif edit == "parent":
        data[phase]["parent_ref"] = "synthetic:unrelated"
    elif edit == "operation":
        data[phase]["result"]["value"]["operation"] = (
            "INSTALL_LOCKED_WHEELS" if phase == "created" else "CREATE_CANDIDATE"
        )
    elif edit == "executable":
        data[phase]["result"]["value"]["executable"] = fx.CANDIDATE_PYTHON
    else:
        data[phase]["result"]["value"]["target"] = fx.ROOT + "-sibling"
    if phase != "pre":
        fx.null_postdata(data, phase)
        data[phase]["result"]["value"]["exit_code"] = 1
    stage = "POST_INSTALL" if phase == "installed" else "POST_CREATE"
    assert_plan(guard, stage, data, expected(stage, reasons=(("CHAIN_MISMATCH", subject),)))


@pytest.mark.parametrize("phase,state,code", (
    ("created", "DENIED", "EVIDENCE_DENIED"),
    ("created", "UNKNOWN", "EVIDENCE_UNKNOWN"),
    ("created", "MISSING", "EVIDENCE_MISSING"),
    ("installed", "UNKNOWN", "EVIDENCE_UNKNOWN"),
))
def test_nonobserved_result_skips_postdata_requirements(guard, phase, state, code):
    data = fx.f1() if phase == "created" else fx.f2()
    data[phase]["result"] = fx.absent(state)
    fx.null_postdata(data, phase)
    stage = "POST_CREATE" if phase == "created" else "POST_INSTALL"
    assert_plan(guard, stage, data, expected(stage, reasons=((code, phase + ".result"),)))


@pytest.mark.parametrize("field,value", (("exit_code", True), ("ownership", "DENIED"),
                                        ("operation", "CREATE"), ("termination", False)))
def test_malformed_result_remains_global_even_with_pre_denied(guard, field, value):
    data = fx.f1()
    data["pre"]["target"] = fx.absent("DENIED")
    data["created"]["result"]["value"][field] = value
    assert_plan(guard, "POST_CREATE", data, expected("POST_CREATE", reasons=(("INPUT_INVALID", "input"),)))


def test_observed_target_is_collision_only_for_that_subject(guard):
    data = fx.f0()
    value = fx.node("C:/Synthetic/Alias", "FILE", "fake-collision")
    value["reparse"] = True
    value["hardlink_count"] = 2
    data["pre"]["target"] = fx.observed(value)
    assert_plan(guard, "PRE_CREATE", data, expected("PRE_CREATE", reasons=(("TARGET_COLLISION", "pre.target"),)))


@pytest.mark.parametrize("with_layout", (False, True))
def test_multiple_alias_groups_deduplicate_and_preserve_input(guard, with_layout):
    if with_layout:
        # Use new candidate nodes, leaving the required earlier phase valid.
        data = fx.f1()
        first = fx.node_fact(data, "created", fx.ROOT)["value"]["object_id"]
        fx.node_fact(data, "created", fx.ROOT + "/Scripts")["value"]["object_id"] = first
        for role in ("paddlex_cache", "paddle_cache"):
            data["created"]["layout"][role] = fx.observed(
                fx.node(fx.PATHS[role], "DIRECTORY", "fake-duplicate-layout")
            )
        want = (("LINK_OR_ALIAS", "created.layout"), ("LINK_OR_ALIAS", "created.nodes"))
    else:
        data = fx.f0()
        first = fx.node_fact(data, "pre", "C:/")["value"]["object_id"]
        fx.node_fact(data, "pre", "C:/Dev")["value"]["object_id"] = first
        second = fx.node_fact(data, "pre", fx.PROJECT)["value"]["object_id"]
        fx.node_fact(data, "pre", fx.BASE)["value"]["object_id"] = second
        want = (("LINK_OR_ALIAS", "pre.nodes"),)
    stage = "POST_CREATE" if with_layout else "PRE_CREATE"
    assert_plan(guard, stage, data, expected(stage, reasons=want))


def test_cross_node_leaf_alias_uses_layout_group_subject(guard):
    data = fx.f1()
    shared_id = fx.node_fact(data, "created", fx.ROOT)["value"]["object_id"]
    data["created"]["layout"]["scratch"] = fx.observed(
        fx.node(fx.PATHS["scratch"], "DIRECTORY", shared_id)
    )
    assert_plan(guard, "POST_CREATE", data, expected("POST_CREATE", reasons=(("LINK_OR_ALIAS", "created.layout"),)))


def test_opaque_object_ids_are_case_sensitive(guard):
    data = fx.f1()
    data["created"]["layout"]["paddlex_cache"] = fx.observed(
        fx.node(fx.PATHS["paddlex_cache"], "DIRECTORY", "Fake-Leaf-A")
    )
    data["created"]["layout"]["paddle_cache"] = fx.observed(
        fx.node(fx.PATHS["paddle_cache"], "DIRECTORY", "fake-leaf-a")
    )
    assert_plan(guard, "POST_CREATE", data, expected(
        "POST_CREATE", "PLAN_INSTALL", (), "INSTALL_REQUIRES_SEPARATE_PACKET"))


@pytest.mark.parametrize("path", (fx.LOCK, fx.MANIFEST, fx.ROOT + "/cache"))
def test_protected_and_cache_parent_identity_continuity(guard, path):
    data = fx.f2()
    old_id = fx.node_fact(data, "installed", path)["value"]["object_id"]
    fx.node_fact(data, "installed", path)["value"]["object_id"] = old_id.upper()
    assert_plan(guard, "POST_INSTALL", data, expected("POST_INSTALL", reasons=(("IDENTITY_CHANGED", path),)))


@pytest.mark.parametrize("role", ("paddlex_cache", "paddle_cache", "scratch"))
@pytest.mark.parametrize("transition", ("unchanged", "changed", "missing", "new"))
def test_previously_observed_leaf_identity_and_new_leaf(guard, role, transition):
    data = fx.f2()
    path = fx.PATHS[role]
    old_fact = fx.observed(fx.node(path, "DIRECTORY", "fake-existing-" + role))
    if transition != "new":
        data["created"]["layout"][role] = deepcopy(old_fact)
    if transition == "missing":
        data["installed"]["layout"][role] = fx.absent()
        want = expected("POST_INSTALL", reasons=(("EVIDENCE_MISSING", "installed.layout." + role),))
    else:
        data["installed"]["layout"][role] = deepcopy(old_fact)
        if transition == "changed":
            data["installed"]["layout"][role]["value"]["object_id"] += "-changed"
            want = expected("POST_INSTALL", reasons=(("IDENTITY_CHANGED", path),))
        else:
            want = expected("POST_INSTALL", "PLAN_REVIEW_PREPARATION", (), "SUBMIT_PREPARATION_FOR_REVIEW")
    assert_plan(guard, "POST_INSTALL", data, want)


@pytest.mark.parametrize("transition", ("still-missing", "becomes-observed", "disappears"))
def test_cache_parent_identity_presence_continuity(guard, transition):
    data = fx.f2()
    path = fx.ROOT + "/cache"
    if transition != "disappears":
        fx.node_fact(data, "created", path).update(fx.absent())
        if transition == "still-missing":
            fx.node_fact(data, "installed", path).update(fx.absent())
        else:
            data["installed"]["layout"]["paddlex_cache"] = fx.observed(
                fx.node(fx.PATHS["paddlex_cache"], "DIRECTORY", "fake-new-leaf")
            )
        want = expected("POST_INSTALL", "PLAN_REVIEW_PREPARATION", (), "SUBMIT_PREPARATION_FOR_REVIEW")
    else:
        fx.node_fact(data, "installed", path).update(fx.absent())
        want = expected("POST_INSTALL", reasons=(("EVIDENCE_MISSING", path),))
    assert_plan(guard, "POST_INSTALL", data, want)


@pytest.mark.parametrize("phase,field,value,code,subject", (
    ("pre", "lock_pin", ("requirement_count", 73), "LOCK_PIN_MISMATCH", "pre.lock_pin"),
    ("installed", "lock_pin", ("byte_size", 7298), "LOCK_PIN_MISMATCH", "installed.lock_pin"),
    ("installed", "wheel_pin", ("aggregate_bytes", 220256231), "WHEEL_PIN_MISMATCH", "installed.wheel_pin"),
    ("installed", "wheel_pin", ("comparison_mismatches", ["synthetic:wheel-mismatch"]), "WHEEL_PIN_MISMATCH", "installed.wheel_pin"),
    ("installed", "installed_set", ("comparison_mismatches", ["synthetic:package-mismatch"]), "INSTALLED_SET_MISMATCH", "installed.installed_set"),
))
def test_pin_and_installed_summary_values(guard, phase, field, value, code, subject):
    data = fx.f0() if phase == "pre" else fx.f2()
    data[phase][field]["value"][value[0]] = value[1]
    stage = "PRE_CREATE" if phase == "pre" else "POST_INSTALL"
    assert_plan(guard, stage, data, expected(stage, reasons=((code, subject),)))


def test_returned_plan_mutation_cannot_contaminate_repeat(guard):
    data = fx.oracle_input(32)
    before = deepcopy(data)
    plan = guard.evaluate_preparation("PRE_CREATE", data)
    plan["reasons"][0]["subject"] = "synthetic:tampered-output"
    plan["reasons"].append({"code": "FAKE", "subject": "fake"})
    plan["execute"] = True
    assert data == before
    assert_plan(guard, "PRE_CREATE", data, expected("PRE_CREATE", reasons=(
        ("EVIDENCE_DENIED", "pre.target"), ("LOCK_PIN_MISMATCH", "pre.lock_pin"))))


def test_guard_ast_excludes_native_host_and_dynamic_actions():
    # Read only the exact project source under test, never supplied fact paths.
    tree = ast.parse(GUARD_SOURCE.read_text(encoding="utf-8"))
    pure_imports = {"__future__", "collections", "copy", "dataclasses", "enum",
                    "functools", "itertools", "json", "math", "re", "typing", "types"}
    forbidden_calls = {"open", "eval", "exec", "compile", "__import__", "input", "breakpoint"}
    forbidden_attributes = {
        "resolve", "realpath", "abspath", "absolute", "exists", "is_file", "is_dir", "stat", "lstat",
        "read_text", "read_bytes", "write_text", "write_bytes", "mkdir", "unlink", "rmdir",
        "glob", "rglob", "walk", "listdir", "scandir", "getenv", "environ", "system", "popen",
        "spawn", "Popen", "run", "check_call", "check_output", "sleep", "time", "now", "utcnow",
        "urlopen", "connect", "load_library", "CDLL", "WinDLL", "import_module", "exec_module",
    }
    for item in ast.walk(tree):
        if isinstance(item, ast.Import):
            assert all(alias.name.split(".")[0] in pure_imports for alias in item.names)
        elif isinstance(item, ast.ImportFrom):
            assert item.level == 0 and item.module and item.module.split(".")[0] in pure_imports
        elif isinstance(item, ast.Name):
            assert item.id not in {"__builtins__", "__loader__"}, "No dynamic authority escape"
        elif isinstance(item, ast.Call) and isinstance(item.func, ast.Name):
            assert item.func.id not in forbidden_calls
        elif isinstance(item, ast.Attribute):
            assert item.attr not in forbidden_attributes


def test_evaluation_never_reads_or_writes_files(guard, monkeypatch):
    data = fx.f2()
    want = expected("POST_INSTALL", "PLAN_REVIEW_PREPARATION", (), "SUBMIT_PREPARATION_FOR_REVIEW")

    def forbidden(*args, **kwargs):
        raise AssertionError("Pure guard attempted file access or dynamic import")

    # Guard is already loaded; traps surround only evaluation, not pytest's own
    # source loading. The synthetic runtime/manifest/model labels are not read.
    before = deepcopy(data)
    with monkeypatch.context() as context:
        context.setattr(builtins, "open", forbidden)
        context.setattr(io, "open", forbidden)
        # Pytest's setattr imports inspect; install the import trap last.
        context.setattr(builtins, "__import__", forbidden)
        plan = guard.evaluate_preparation("POST_INSTALL", data)
    assert plan == want
    assert data == before
    for key in ("execute", "registered", "qualified", "available", "admission"):
        assert plan[key] is False

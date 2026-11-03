# PM r5 JUnit map correspondence — 2026-10-05 KST

Support classification: CURRENT_NAMES_ONLY / DATA_ONLY. Assignment difficulty medium; requested gpt-6.1-sol/medium; actual unverified; resume interface has no model override.

Agent test execution: **NOT_RUN_BY_AGENT**. Saved-human result correspondence only. No owner imports, evaluation, collection, tests, PS/JS execution, wrapper invocation, native calls, shared-state edits, reviewer activation or permission changes were performed.

## Result and boundaries

All 142 declared root aliases resolve to distinct saved testcase names, including exact parameter brackets; all 18 authored requirement maps resolve their refs.

```json
{
  "result": "CURRENT_NAMES_CORRESPONDENCE_COMPLETE",
  "literal_aliases": 142,
  "requirements": 18,
  "actual_saved_xml_outcomes": {
    "testcase_records": 492,
    "PASS": 492,
    "FAILURE": 0,
    "ERROR": 0,
    "SKIPPED": 0
  },
  "inventory_union": {
    "testcase_records": 492,
    "PASS": 492,
    "FAILURE": 0,
    "ERROR": 0,
    "SKIPPED": 0
  },
  "requirement_union": {
    "testcase_records": 417,
    "PASS": 417,
    "FAILURE": 0,
    "ERROR": 0,
    "SKIPPED": 0
  },
  "unmapped_inventory_actual_names": 0,
  "requirement_unlabelled_actual_names": 75,
  "duplicate_actual_names": [],
  "duplicate_actual_classname_name_identities": [],
  "collected": null,
  "source_main_64_literal_names_match": true,
  "literal_root_loader_assignment_seen": true,
  "literal_plugin_module_names_seen": true,
  "agent_test_execution": "NOT_RUN_BY_AGENT",
  "assertion_adequacy": "NOT_ASSESSED",
  "independent_final_review": "NOT_PERFORMED_BY_SUPPORT",
  "native_authority": "NOT_GRANTED"
}
```

The saved XML records testcase outcomes; 492 is not inferred to be a collection count. PASS here means absence of failure/error/skipped children on a saved testcase, not behavioral adequacy or independent finding closure. Full receipt integrity, argv, environment, executed-source/candidate binding, status and admission are parent-owned. Existing role08 owns independent final review.

## DATA receipts and parsing controls

Exactly six named files were read once by this analysis process, each bounded to 2 MiB, with no-link/reparse rejection and before/open/after/current file identity checks. Hashes below identify this support's observed data bytes; the full candidate input graph was not read or revalidated. Earlier source-only inspection commands read only the same named source/metadata/receipt paths. Sequential observations are not an atomic snapshot.

| Named input | Bytes | SHA256 | DATA reads in correspondence process |
| --- | ---: | --- | ---: |

| .orchestration/reports/PREP-HYPERV-READINESS-001-03-r5-01/candidate.json | 19345 | 4ceba39e880fd8b6ed0f82af1f91788ad4b35c16110fd0a20c9723e82c82930f | 1 |

| .orchestration/reports/PREP-HYPERV-READINESS-001-03-r5-01/test-case-map-r5.json | 56495 | c0a7d5e6ca53bc5130bf0fef6eaed628bdad7ab7df867e7f974fc6407717030e | 1 |

| .orchestration/reports/PREP-HYPERV-READINESS-001-03-r5-01/invocation-r5.json | 15166 | d8777d49ac381a6e29057df316faf4d9062a47682b7248231623feb8fa7096d6 | 1 |

| .orchestration/reports/PREP-HYPERV-READINESS-001-03/test_readiness_policy.py | 44824 | dcfc59ed2360a37509bad4acc6cb510d67ce48fb9149d5dc956efd7e9fb9f91c | 1 |

| .orchestration/reports/PM-hyperv-r5-pure-verification-20261005-01/run-20261005T083921787Z-19fdd579510146cfa10ec073d6bbf93c/pytest.xml | 114017 | b5778c5ee18077672671e309b2c3810f51820f37dba89f796e23abca26460cf1 | 1 |

| .orchestration/reports/PM-hyperv-r5-pure-verification-20261005-01/run-20261005T083921787Z-19fdd579510146cfa10ec073d6bbf93c/receipt.json | 42399 | f1251da01dc39221e8777784fb7fc790af922b4a1126ef185d2e7e4d101af0be | 1 |


Runtime: established bundled Python executable C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe with -I -S -B, standard-library DATA processing only; no project runtime or owner module imported. JSON duplicate keys rejected. XML was parsed with Expat parameter entities disabled, DOCTYPE/entity declarations and external-resolution callbacks rejected; UTF-8 declaration preflight also rejects DTD/entity markers. No network resolution occurs.

## Saved receipt declarations (not full parent validation)

```json
{
  "candidate_id": "PREP-HYPERV-READINESS-001/03/r5-01",
  "candidate_sha256": "4ceba39e880fd8b6ed0f82af1f91788ad4b35c16110fd0a20c9723e82c82930f",
  "candidate_bytes": 19345,
  "status": "EXECUTED_RESULT_PENDING_PM_INTAKE_AND_INDEPENDENT_REVIEW",
  "channel": "HUMAN_EXTERNAL_POWERSHELL",
  "process_started": true,
  "exit_code": 0,
  "start_utc": "2026-10-05T08:39:22.1717736Z",
  "end_utc": "2026-10-05T08:39:25.1211325Z",
  "suite_counts": [
    {
      "name": "pytest",
      "tests": "492",
      "failures": "0",
      "errors": "0",
      "skipped": "0",
      "time": "2.286"
    }
  ],
  "management_reads": 0,
  "grant": "UNCONSUMED",
  "finding_closure": "NOT_GRANTED",
  "error": null,
  "evidence_pins": [
    {
      "name": "stdout.txt",
      "sha256": "4c5fa8430b51f833660cf0b54bd4ad0f9258c3dab378b700c8d4954a8a4db362",
      "bytes": 588
    },
    {
      "name": "stderr.txt",
      "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
      "bytes": 0
    },
    {
      "name": "pytest.xml",
      "sha256": "b5778c5ee18077672671e309b2c3810f51820f37dba89f796e23abca26460cf1",
      "bytes": 114017
    }
  ]
}
```

Saved XML suite attributes:

```json
[
  {
    "name": "pytest",
    "errors": "0",
    "failures": "0",
    "skipped": "0",
    "tests": "492",
    "time": "2.286",
    "timestamp": "2026-10-05T17:39:22.754886+09:00",
    "hostname": "wonwoo"
  }
]
```

The receipt names stdout/stderr and their hashes, but this support did not read those streams. Parent verifies their saved bytes and all other execution pins. Source candidate, map and invocation NOT_RUN statuses remain authored pre-execution snapshots; they were not edited or promoted by this support.

## All 18 authored maps resolved to saved names

Counts are distinct (classname, full testcase name) unions within each map. Maps overlap; row counts must not be summed as a suite total. These are authored references, not an assertion coverage judgment.

| Map | Authored refs | Distinct actual names | PASS | Failure | Error | Skipped | Resolution |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |

| F01 | M022, M024, M027, M028, P015, A001, A002, A003, A004, A005 | 34 | 34 | 0 | 0 | 0 | RESOLVED |

| F02 | M011, M029, M054, A011 | 10 | 10 | 0 | 0 | 0 | RESOLVED |

| F03 | M030, M054, A007, A021 | 7 | 7 | 0 | 0 | 0 | RESOLVED |

| F04 | M015, M016, M031, M056 | 4 | 4 | 0 | 0 | 0 | RESOLVED |

| F05 | M032, E001, A013 | 30 | 30 | 0 | 0 | 0 | RESOLVED |

| F06 | M033, A018, A020 | 14 | 14 | 0 | 0 | 0 | RESOLVED |

| F07 | M034, M054, M061, M064, E002, E003, E004, A012, A015, A016, A017, A018, A020 | 71 | 71 | 0 | 0 | 0 | RESOLVED |

| F08 | M012, M013, M022, M026, P015 | 25 | 25 | 0 | 0 | 0 | RESOLVED |

| F09 | M014, M026, E005, E006, E007, A023, A024, A025, A026, A031 | 62 | 62 | 0 | 0 | 0 | RESOLVED |

| F10 | M005, M006, M007, M008, M009, M020, M023, M026, M040, M041, M042, M043, M044, M045, M047, M049, M058, M062, M064, P012, P013, E008, E009, E010, E011, E012, E013, E014, E015, E016, E017, E018, E019, A031, A032 | 108 | 108 | 0 | 0 | 0 | RESOLVED |

| F11 | M019, M020, M036, M046, M048, M057, M059, P012, P014, A021, A022, A028, A030 | 19 | 19 | 0 | 0 | 0 | RESOLVED |

| F12 | M001, M002, M003, M004, M017, M018, M025, M050, M051, M055, P001, P002, P003 | 49 | 49 | 0 | 0 | 0 | RESOLVED |

| F13 | M021, M022, M026, M035, M037, M038, M039, M052, M053, M054, M057, M060, M063, P002, P010, P015, E001, E007, E009, E010, A008, A014, A019, A027 | 58 | 58 | 0 | 0 | 0 | RESOLVED |

| T1 | M024, M027, A006 | 8 | 8 | 0 | 0 | 0 | RESOLVED |

| T2 | M015, M031, M056 | 3 | 3 | 0 | 0 | 0 | RESOLVED |

| T3 | M036 | 1 | 1 | 0 | 0 | 0 | RESOLVED |

| T4 | M016, M037, P001, A029 | 13 | 13 | 0 | 0 | 0 | RESOLVED |

| T5 | M019, M029, M038, P012, A011, A028 | 13 | 13 | 0 | 0 | 0 | RESOLVED |


## Five added r5 refs: exact actual outcomes

Bracket text is retained exactly as decoded from saved XML. test_r4_ is the unchanged loader alias prefix, not an r4 execution attribution.

```json
[
  {
    "ref": "P024",
    "module": "test_payload_stream_regression",
    "source_name": "test_HYI08_002_exact_mixed_writer_clause_fails_closed_before_lowering",
    "root_alias": "test_r4_payload_stream_regression_HYI08_002_exact_mixed_writer_clause_fails_closed_before_lowering",
    "revision_scope": "ADDED_R5",
    "actual_cases": [
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_exact_mixed_writer_clause_fails_closed_before_lowering",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.002",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "P025",
    "module": "test_payload_stream_regression",
    "source_name": "test_HYI08_002_mixed_logical_family_is_rejected_in_every_group",
    "root_alias": "test_r4_payload_stream_regression_HYI08_002_mixed_logical_family_is_rejected_in_every_group",
    "revision_scope": "ADDED_R5",
    "actual_cases": [
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_mixed_logical_family_is_rejected_in_every_group[case]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.002",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_mixed_logical_family_is_rejected_in_every_group[leftgroup]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.002",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_mixed_logical_family_is_rejected_in_every_group[nestednot]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.003",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_mixed_logical_family_is_rejected_in_every_group[reverse]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.002",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_mixed_logical_family_is_rejected_in_every_group[rightgroup]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.002",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "P026",
    "module": "test_payload_stream_regression",
    "source_name": "test_HYI08_002_single_logical_family_nested_writer_conditions_preserved",
    "root_alias": "test_r4_payload_stream_regression_HYI08_002_single_logical_family_nested_writer_conditions_preserved",
    "revision_scope": "ADDED_R5",
    "actual_cases": [
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_single_logical_family_nested_writer_conditions_preserved[andallow]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.009",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_single_logical_family_nested_writer_conditions_preserved[anddeny]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.007",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_single_logical_family_nested_writer_conditions_preserved[orallow]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.008",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_single_logical_family_nested_writer_conditions_preserved[ordeny]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.007",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "E018",
    "module": "test_evidence_regression",
    "source_name": "test_F10_r5_isolated_prior_event_loss_cannot_become_complete_without_new_loss",
    "root_alias": "test_r4_evidence_regression_F10_r5_isolated_prior_event_loss_cannot_become_complete_without_new_loss",
    "revision_scope": "ADDED_R5",
    "actual_cases": [
      {
        "name": "test_r4_evidence_regression_F10_r5_isolated_prior_event_loss_cannot_become_complete_without_new_loss",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "E019",
    "module": "test_evidence_regression",
    "source_name": "test_F10_r5_isolated_raw_prefix_with_zero_source_loss_fails_closed",
    "root_alias": "test_r4_evidence_regression_F10_r5_isolated_raw_prefix_with_zero_source_loss_fails_closed",
    "revision_scope": "ADDED_R5",
    "actual_cases": [
      {
        "name": "test_r4_evidence_regression_F10_r5_isolated_raw_prefix_with_zero_source_loss_fails_closed",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  }
]
```

## Complete 142-alias correspondence

Inventory source names come from the r5 saved map. Only the main module's 64 literal top-level names and literal registration formula were cross-read as SOURCE; regression modules were not imported or read. Each actual case belongs to exactly one declared base alias; matching requires equality to the alias or that exact alias followed by a final [parameter] suffix.

```json
[
  {
    "ref": "M001",
    "module": "test_readiness_policy",
    "source_name": "test_F12_saved_clock_conditions_independently_match_model",
    "root_alias": "test_F12_saved_clock_conditions_independently_match_model",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F12_saved_clock_conditions_independently_match_model[-1-100-100-LOCAL_CLOCK_ERROR]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F12_saved_clock_conditions_independently_match_model[0-100-100-LOCAL_CLOCK_ERROR]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F12_saved_clock_conditions_independently_match_model[100-100-100-ALLOW]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F12_saved_clock_conditions_independently_match_model[100-100-100-LOCAL_CLOCK_ERROR]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F12_saved_clock_conditions_independently_match_model[100.0-100-100-LOCAL_CLOCK_ERROR]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F12_saved_clock_conditions_independently_match_model[101-100-102-LOCAL_CLOCK_ERROR]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F12_saved_clock_conditions_independently_match_model[300000099-100-101-ALLOW]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F12_saved_clock_conditions_independently_match_model[300000100-100-101-LOCAL_TARGET_REACHED]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F12_saved_clock_conditions_independently_match_model[300000101-100-101-LOCAL_TARGET_REACHED]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F12_saved_clock_conditions_independently_match_model[9223372036854775808-100-100-LOCAL_CLOCK_ERROR]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F12_saved_clock_conditions_independently_match_model[99-100-100-LOCAL_CLOCK_ERROR]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F12_saved_clock_conditions_independently_match_model[None-100-100-LOCAL_CLOCK_ERROR]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F12_saved_clock_conditions_independently_match_model[True-100-100-LOCAL_CLOCK_ERROR]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M002",
    "module": "test_readiness_policy",
    "source_name": "test_F12_source_boundary_mutation_is_detected",
    "root_alias": "test_F12_source_boundary_mutation_is_detected",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F12_source_boundary_mutation_is_detected",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M003",
    "module": "test_readiness_policy",
    "source_name": "test_F12_invalid_initial_clock_never_substitutes",
    "root_alias": "test_F12_invalid_initial_clock_never_substitutes",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F12_invalid_initial_clock_never_substitutes[-1]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F12_invalid_initial_clock_never_substitutes[0]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F12_invalid_initial_clock_never_substitutes[1.5]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F12_invalid_initial_clock_never_substitutes[1]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F12_invalid_initial_clock_never_substitutes[9223372036554775808]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F12_invalid_initial_clock_never_substitutes[9223372036854775808]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F12_invalid_initial_clock_never_substitutes[False]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F12_invalid_initial_clock_never_substitutes[None]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M004",
    "module": "test_readiness_policy",
    "source_name": "test_F12_deadline_last_safe_long_boundary",
    "root_alias": "test_F12_deadline_last_safe_long_boundary",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F12_deadline_last_safe_long_boundary",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M005",
    "module": "test_readiness_policy",
    "source_name": "test_F10_scalar_utf16_json_semantics_and_ASCII_normalization",
    "root_alias": "test_F10_scalar_utf16_json_semantics_and_ASCII_normalization",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F10_scalar_utf16_json_semantics_and_ASCII_normalization[\"\\\\\\x08\\x0c\\n\\r\\t\\x00\\ud55c\\U0001f600\\ud800-12]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_scalar_utf16_json_semantics_and_ASCII_normalization[-0]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_scalar_utf16_json_semantics_and_ASCII_normalization[\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600-256]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_scalar_utf16_json_semantics_and_ASCII_normalization[\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c-256]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_scalar_utf16_json_semantics_and_ASCII_normalization[\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800-256]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_scalar_utf16_json_semantics_and_ASCII_normalization[\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00-256]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_scalar_utf16_json_semantics_and_ASCII_normalization[xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx-256]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M006",
    "module": "test_readiness_policy",
    "source_name": "test_F10_required_scalar_257_or_nonstring_is_rejected_never_clipped",
    "root_alias": "test_F10_required_scalar_257_or_nonstring_is_rejected_never_clipped",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F10_required_scalar_257_or_nonstring_is_rejected_never_clipped[17]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_required_scalar_257_or_nonstring_is_rejected_never_clipped[None]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_required_scalar_257_or_nonstring_is_rejected_never_clipped[True]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_required_scalar_257_or_nonstring_is_rejected_never_clipped[\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600x]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_required_scalar_257_or_nonstring_is_rejected_never_clipped[\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_required_scalar_257_or_nonstring_is_rejected_never_clipped[\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_required_scalar_257_or_nonstring_is_rejected_never_clipped[xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M007",
    "module": "test_readiness_policy",
    "source_name": "test_F10_label_64_65_ASCII_boundaries",
    "root_alias": "test_F10_label_64_65_ASCII_boundaries",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F10_label_64_65_ASCII_boundaries[-False]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_label_64_65_ASCII_boundaries[123-False]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_label_64_65_ASCII_boundaries[A B-False]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_label_64_65_ASCII_boundaries[A-B-False]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_label_64_65_ASCII_boundaries[AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA-True]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_label_64_65_ASCII_boundaries[AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA-False]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_label_64_65_ASCII_boundaries[A\\n-False]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_label_64_65_ASCII_boundaries[None-False]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_label_64_65_ASCII_boundaries[\\ud55c-False]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_label_64_65_ASCII_boundaries[_09azAZ-True]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M008",
    "module": "test_readiness_policy",
    "source_name": "test_F10_all_application_row_classes_share_64_cap",
    "root_alias": "test_F10_all_application_row_classes_share_64_cap",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F10_all_application_row_classes_share_64_cap[ATTEMPT]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_all_application_row_classes_share_64_cap[ERROR_ID]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_all_application_row_classes_share_64_cap[OMITTED]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_all_application_row_classes_share_64_cap[P0]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_all_application_row_classes_share_64_cap[R1_ADMISSION]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.002",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_all_application_row_classes_share_64_cap[SCHEMA_VERSION]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.002",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_all_application_row_classes_share_64_cap[TERMINAL]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M009",
    "module": "test_readiness_policy",
    "source_name": "test_F10_64_rows_size_includes_JSON_escapes_and_line_endings",
    "root_alias": "test_F10_64_rows_size_includes_JSON_escapes_and_line_endings",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F10_64_rows_size_includes_JSON_escapes_and_line_endings",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.002",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M010",
    "module": "test_readiness_policy",
    "source_name": "test_source_adapter_rejects_code_outside_narrow_predicate_language",
    "root_alias": "test_source_adapter_rejects_code_outside_narrow_predicate_language",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_source_adapter_rejects_code_outside_narrow_predicate_language",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M011",
    "module": "test_readiness_policy",
    "source_name": "test_F02_three_actual_modeled_callbacks_once_in_order",
    "root_alias": "test_F02_three_actual_modeled_callbacks_once_in_order",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F02_three_actual_modeled_callbacks_once_in_order",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M012",
    "module": "test_readiness_policy",
    "source_name": "test_F08_R1_nonrunning_stops_before_R2_without_reread",
    "root_alias": "test_F08_R1_nonrunning_stops_before_R2_without_reread",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F08_R1_nonrunning_stops_before_R2_without_reread[Paused]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F08_R1_nonrunning_stops_before_R2_without_reread[StartPending]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F08_R1_nonrunning_stops_before_R2_without_reread[StopPending]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F08_R1_nonrunning_stops_before_R2_without_reread[Stopped]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F08_R1_nonrunning_stops_before_R2_without_reread[Unknown]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M013",
    "module": "test_readiness_policy",
    "source_name": "test_F08_exact_error_identity_retained_no_fallback",
    "root_alias": "test_F08_exact_error_identity_retained_no_fallback",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F08_exact_error_identity_retained_no_fallback[R1-NoServiceFoundForGivenName,Microsoft.PowerShell.Commands.GetServiceCommand-ObjectNotFound-404]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F08_exact_error_identity_retained_no_fallback[R1-PermissionDenied,Get-Service-PermissionDenied-5]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F08_exact_error_identity_retained_no_fallback[R2-CommandNotFoundException,Get-CimClass-ObjectNotFound-UNSUPPORTED]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F08_exact_error_identity_retained_no_fallback[R2-InvalidNamespace,Get-CimClass-MetadataError-0x8004100e]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F08_exact_error_identity_retained_no_fallback[R2-PermissionDenied,Get-CimClass-PermissionDenied-5]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M014",
    "module": "test_readiness_policy",
    "source_name": "test_F09_cardinality_schema_selected_fields_no_followup",
    "root_alias": "test_F09_cardinality_schema_selected_fields_no_followup",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F09_cardinality_schema_selected_fields_no_followup[R1-value0]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F09_cardinality_schema_selected_fields_no_followup[R1-value1]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F09_cardinality_schema_selected_fields_no_followup[R1-value2]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F09_cardinality_schema_selected_fields_no_followup[R2-value3]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F09_cardinality_schema_selected_fields_no_followup[R2-value4]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F09_cardinality_schema_selected_fields_no_followup[R2-value5]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F09_cardinality_schema_selected_fields_no_followup[R3-None]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F09_cardinality_schema_selected_fields_no_followup[R3-value10]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F09_cardinality_schema_selected_fields_no_followup[R3-value6]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F09_cardinality_schema_selected_fields_no_followup[R3-value7]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F09_cardinality_schema_selected_fields_no_followup[R3-value8]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F09_cardinality_schema_selected_fields_no_followup[R3-value9]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M015",
    "module": "test_readiness_policy",
    "source_name": "test_F04_T2_delayed_payload_origin_continues_after_external_target",
    "root_alias": "test_F04_T2_delayed_payload_origin_continues_after_external_target",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F04_T2_delayed_payload_origin_continues_after_external_target",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M016",
    "module": "test_readiness_policy",
    "source_name": "test_F04_T4_ordinary_origin_late_R1_denies_R2_at_local_clock_gate",
    "root_alias": "test_F04_T4_ordinary_origin_late_R1_denies_R2_at_local_clock_gate",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F04_T4_ordinary_origin_late_R1_denies_R2_at_local_clock_gate",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M017",
    "module": "test_readiness_policy",
    "source_name": "test_F12_clock_failure_before_first_query_no_probe",
    "root_alias": "test_F12_clock_failure_before_first_query_no_probe",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F12_clock_failure_before_first_query_no_probe[-1]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F12_clock_failure_before_first_query_no_probe[0]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F12_clock_failure_before_first_query_no_probe[9223372036854775808]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F12_clock_failure_before_first_query_no_probe[None]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F12_clock_failure_before_first_query_no_probe[bad_clock4]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M018",
    "module": "test_readiness_policy",
    "source_name": "test_F12_post_admission_writer_clock_recheck_denies_dispatch",
    "root_alias": "test_F12_post_admission_writer_clock_recheck_denies_dispatch",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F12_post_admission_writer_clock_recheck_denies_dispatch[300000010]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F12_post_admission_writer_clock_recheck_denies_dispatch[5]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F12_post_admission_writer_clock_recheck_denies_dispatch[None]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F12_post_admission_writer_clock_recheck_denies_dispatch[sample2]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M019",
    "module": "test_readiness_policy",
    "source_name": "test_F11_T5_local_writer_failure_with_time_remaining_denies_next_read",
    "root_alias": "test_F11_T5_local_writer_failure_with_time_remaining_denies_next_read",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F11_T5_local_writer_failure_with_time_remaining_denies_next_read",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M020",
    "module": "test_readiness_policy",
    "source_name": "test_F10_F11_primary_read_error_survives_secondary_writer_fault",
    "root_alias": "test_F10_F11_primary_read_error_survives_secondary_writer_fault",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F10_F11_primary_read_error_survives_secondary_writer_fault",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M021",
    "module": "test_readiness_policy",
    "source_name": "test_F13_intent_increment_before_dispatch_failure_is_not_native_entry",
    "root_alias": "test_F13_intent_increment_before_dispatch_failure_is_not_native_entry",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F13_intent_increment_before_dispatch_failure_is_not_native_entry",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M022",
    "module": "test_readiness_policy",
    "source_name": "test_F01_F08_F13_saved_read_admission_state_predicates",
    "root_alias": "test_F01_F08_F13_saved_read_admission_state_predicates",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F01_F08_F13_saved_read_admission_state_predicates[patch0-ALLOW]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F01_F08_F13_saved_read_admission_state_predicates[patch1-LOCAL_STATE_ERROR]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F01_F08_F13_saved_read_admission_state_predicates[patch2-LOCAL_STATE_ERROR]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F01_F08_F13_saved_read_admission_state_predicates[patch3-LOCAL_STATE_ERROR]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F01_F08_F13_saved_read_admission_state_predicates[patch4-LOCAL_STATE_ERROR]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F01_F08_F13_saved_read_admission_state_predicates[patch5-LOCAL_DENIED]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F01_F08_F13_saved_read_admission_state_predicates[patch6-LOCAL_DENIED]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F01_F08_F13_saved_read_admission_state_predicates[patch7-LOCAL_DENIED]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M023",
    "module": "test_readiness_policy",
    "source_name": "test_F10_row_count_type_and_range_match_saved_source",
    "root_alias": "test_F10_row_count_type_and_range_match_saved_source",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F10_row_count_type_and_range_match_saved_source[-1]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_row_count_type_and_range_match_saved_source[0.0]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_row_count_type_and_range_match_saved_source[2147483648]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_row_count_type_and_range_match_saved_source[64]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_row_count_type_and_range_match_saved_source[65]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_row_count_type_and_range_match_saved_source[None]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_row_count_type_and_range_match_saved_source[True]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M024",
    "module": "test_readiness_policy",
    "source_name": "test_F01_T1_wrong_payload_identity_never_dispatches",
    "root_alias": "test_F01_T1_wrong_payload_identity_never_dispatches",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F01_T1_wrong_payload_identity_never_dispatches",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M025",
    "module": "test_readiness_policy",
    "source_name": "test_F12_source_admission_callbacks_compare_model_gate",
    "root_alias": "test_F12_source_admission_callbacks_compare_model_gate",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F12_source_admission_callbacks_compare_model_gate[20-ALLOW]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.008",
        "outcome": "PASS"
      },
      {
        "name": "test_F12_source_admission_callbacks_compare_model_gate[300000010-LOCAL_TARGET_REACHED]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.008",
        "outcome": "PASS"
      },
      {
        "name": "test_F12_source_admission_callbacks_compare_model_gate[9-LOCAL_CLOCK_ERROR]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.007",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M026",
    "module": "test_readiness_policy",
    "source_name": "test_F08_F09_F10_F13_saved_payload_order_writer_and_error_branch_anchors",
    "root_alias": "test_F08_F09_F10_F13_saved_payload_order_writer_and_error_branch_anchors",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F08_F09_F10_F13_saved_payload_order_writer_and_error_branch_anchors",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M027",
    "module": "test_readiness_policy",
    "source_name": "test_F01_T1_missing_actual_requirement_rejects_before_controller_launch",
    "root_alias": "test_F01_T1_missing_actual_requirement_rejects_before_controller_launch",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F01_T1_missing_actual_requirement_rejects_before_controller_launch[bad0]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F01_T1_missing_actual_requirement_rejects_before_controller_launch[bad1]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F01_T1_missing_actual_requirement_rejects_before_controller_launch[bad2]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F01_T1_missing_actual_requirement_rejects_before_controller_launch[bad3]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M028",
    "module": "test_readiness_policy",
    "source_name": "test_F01_cross_boundary_latch_absence_is_not_rejection",
    "root_alias": "test_F01_cross_boundary_latch_absence_is_not_rejection",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F01_cross_boundary_latch_absence_is_not_rejection",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M029",
    "module": "test_readiness_policy",
    "source_name": "test_F02_T5_explicit_exit_zero_disarms_settles_no_input_even_late",
    "root_alias": "test_F02_T5_explicit_exit_zero_disarms_settles_no_input_even_late",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F02_T5_explicit_exit_zero_disarms_settles_no_input_even_late[1]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F02_T5_explicit_exit_zero_disarms_settles_no_input_even_late[29999]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F02_T5_explicit_exit_zero_disarms_settles_no_input_even_late[32000]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M030",
    "module": "test_readiness_policy",
    "source_name": "test_F03_timer_29999_then_30000_single_owned_input_exit_observed_separately",
    "root_alias": "test_F03_timer_29999_then_30000_single_owned_input_exit_observed_separately",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F03_timer_29999_then_30000_single_owned_input_exit_observed_separately",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M031",
    "module": "test_readiness_policy",
    "source_name": "test_F04_T2_timer_latches_before_delayed_owned_response_no_guessed_session",
    "root_alias": "test_F04_T2_timer_latches_before_delayed_owned_response_no_guessed_session",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F04_T2_timer_latches_before_delayed_owned_response_no_guessed_session",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M032",
    "module": "test_readiness_policy",
    "source_name": "test_F05_no_session_missing_exit_terminal_text_never_stops_provider",
    "root_alias": "test_F05_no_session_missing_exit_terminal_text_never_stops_provider",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F05_no_session_missing_exit_terminal_text_never_stops_provider[response0]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F05_no_session_missing_exit_terminal_text_never_stops_provider[response1]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F05_no_session_missing_exit_terminal_text_never_stops_provider[response2]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F05_no_session_missing_exit_terminal_text_never_stops_provider[response3]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F05_no_session_missing_exit_terminal_text_never_stops_provider[response4]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M033",
    "module": "test_readiness_policy",
    "source_name": "test_F06_input_failure_or_missing_exit_consumes_attempt_no_later_calls",
    "root_alias": "test_F06_input_failure_or_missing_exit_consumes_attempt_no_later_calls",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F06_input_failure_or_missing_exit_consumes_attempt_no_later_calls[None-error3-CANCEL_INPUT_FAILED]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F06_input_failure_or_missing_exit_consumes_attempt_no_later_calls[response0-None-CANCEL_INPUT_SENT]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F06_input_failure_or_missing_exit_consumes_attempt_no_later_calls[response1-None-CANCEL_INPUT_SENT]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F06_input_failure_or_missing_exit_consumes_attempt_no_later_calls[response2-None-CANCEL_INPUT_FAILED]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F06_input_failure_or_missing_exit_consumes_attempt_no_later_calls[response4-None-CANCEL_INPUT_FAILED]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M034",
    "module": "test_readiness_policy",
    "source_name": "test_F07_tool_error_disarms_no_input_no_absence_inference",
    "root_alias": "test_F07_tool_error_disarms_no_input_no_absence_inference",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F07_tool_error_disarms_no_input_no_absence_inference[None]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F07_tool_error_disarms_no_input_no_absence_inference[reply0]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F07_tool_error_disarms_no_input_no_absence_inference[reply1]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M035",
    "module": "test_readiness_policy",
    "source_name": "test_F13_early_overflow_timer_share_reservation_before_reentrant_dispatch",
    "root_alias": "test_F13_early_overflow_timer_share_reservation_before_reentrant_dispatch",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F13_early_overflow_timer_share_reservation_before_reentrant_dispatch[overflow]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F13_early_overflow_timer_share_reservation_before_reentrant_dispatch[timer]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M036",
    "module": "test_readiness_policy",
    "source_name": "test_F11_T3_receiver_loss_is_not_local_writer_failure_and_hidden_events_stay_unknown",
    "root_alias": "test_F11_T3_receiver_loss_is_not_local_writer_failure_and_hidden_events_stay_unknown",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F11_T3_receiver_loss_is_not_local_writer_failure_and_hidden_events_stay_unknown",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M037",
    "module": "test_readiness_policy",
    "source_name": "test_F13_T4_complete_local_denial_proves_model_no_start_dropping_evidence_does_not",
    "root_alias": "test_F13_T4_complete_local_denial_proves_model_no_start_dropping_evidence_does_not",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F13_T4_complete_local_denial_proves_model_no_start_dropping_evidence_does_not",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M038",
    "module": "test_readiness_policy",
    "source_name": "test_F13_T5_lost_writer_fault_terminal_does_not_fill_receiver_error_or_no_start",
    "root_alias": "test_F13_T5_lost_writer_fault_terminal_does_not_fill_receiver_error_or_no_start",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F13_T5_lost_writer_fault_terminal_does_not_fill_receiver_error_or_no_start",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M039",
    "module": "test_readiness_policy",
    "source_name": "test_F13_dispatch_error_completion_intent_alone_retains_error_but_entry_unknown",
    "root_alias": "test_F13_dispatch_error_completion_intent_alone_retains_error_but_entry_unknown",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F13_dispatch_error_completion_intent_alone_retains_error_but_entry_unknown",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M040",
    "module": "test_readiness_policy",
    "source_name": "test_F10_exact_1MiB_final_valid_JSON_plus_summary_and_each_plus_one_boundary",
    "root_alias": "test_F10_exact_1MiB_final_valid_JSON_plus_summary_and_each_plus_one_boundary",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F10_exact_1MiB_final_valid_JSON_plus_summary_and_each_plus_one_boundary",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.002",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M041",
    "module": "test_readiness_policy",
    "source_name": "test_F10_serialized_JSON_escape_UTF8_overflow_marked_not_complete",
    "root_alias": "test_F10_serialized_JSON_escape_UTF8_overflow_marked_not_complete",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F10_serialized_JSON_escape_UTF8_overflow_marked_not_complete[ascii-envelope-plus-one]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.029",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_serialized_JSON_escape_UTF8_overflow_marked_not_complete[backslash-500k]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.036",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_serialized_JSON_escape_UTF8_overflow_marked_not_complete[emoji-80k]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.019",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_serialized_JSON_escape_UTF8_overflow_marked_not_complete[korean-160k]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.023",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_serialized_JSON_escape_UTF8_overflow_marked_not_complete[nul-160k]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.018",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_serialized_JSON_escape_UTF8_overflow_marked_not_complete[quotes-500k]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.033",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_serialized_JSON_escape_UTF8_overflow_marked_not_complete[surrogate-160k]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.023",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M042",
    "module": "test_readiness_policy",
    "source_name": "test_F10_evidence_raw_envelope_exact_and_one_more_includes_JSON_not_char_count",
    "root_alias": "test_F10_evidence_raw_envelope_exact_and_one_more_includes_JSON_not_char_count",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F10_evidence_raw_envelope_exact_and_one_more_includes_JSON_not_char_count",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.055",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M043",
    "module": "test_readiness_policy",
    "source_name": "test_F10_primary_error_survives_large_raw_omission_and_terminal_success",
    "root_alias": "test_F10_primary_error_survives_large_raw_omission_and_terminal_success",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F10_primary_error_survives_large_raw_omission_and_terminal_success",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.030",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M044",
    "module": "test_readiness_policy",
    "source_name": "test_F10_selected_error_prefix_marker_fits_UTF16_even_split_surrogate",
    "root_alias": "test_F10_selected_error_prefix_marker_fits_UTF16_even_split_surrogate",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F10_selected_error_prefix_marker_fits_UTF16_even_split_surrogate",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M045",
    "module": "test_readiness_policy",
    "source_name": "test_F10_serializer_metadata_normalizer_and_provenance_faults_fail_closed",
    "root_alias": "test_F10_serializer_metadata_normalizer_and_provenance_faults_fail_closed",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F10_serializer_metadata_normalizer_and_provenance_faults_fail_closed[record0-x]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_serializer_metadata_normalizer_and_provenance_faults_fail_closed[record1-x]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_serializer_metadata_normalizer_and_provenance_faults_fail_closed[record2-x]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_serializer_metadata_normalizer_and_provenance_faults_fail_closed[record3-x]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_serializer_metadata_normalizer_and_provenance_faults_fail_closed[record4-x]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_serializer_metadata_normalizer_and_provenance_faults_fail_closed[record5-x]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F10_serializer_metadata_normalizer_and_provenance_faults_fail_closed[record6-raw6]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M046",
    "module": "test_readiness_policy",
    "source_name": "test_F11_receiver_incomplete_prefix_cannot_restore_complete_or_hidden_history",
    "root_alias": "test_F11_receiver_incomplete_prefix_cannot_restore_complete_or_hidden_history",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F11_receiver_incomplete_prefix_cannot_restore_complete_or_hidden_history",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M047",
    "module": "test_readiness_policy",
    "source_name": "test_F10_invalid_UTF8_raw_bytes_preserve_reversible_byte_map",
    "root_alias": "test_F10_invalid_UTF8_raw_bytes_preserve_reversible_byte_map",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F10_invalid_UTF8_raw_bytes_preserve_reversible_byte_map",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M048",
    "module": "test_readiness_policy",
    "source_name": "test_F11_writer_callback_fault_phase_has_no_successors",
    "root_alias": "test_F11_writer_callback_fault_phase_has_no_successors",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F11_writer_callback_fault_phase_has_no_successors[admission]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F11_writer_callback_fault_phase_has_no_successors[header]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F11_writer_callback_fault_phase_has_no_successors[selected]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F11_writer_callback_fault_phase_has_no_successors[terminal]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M049",
    "module": "test_readiness_policy",
    "source_name": "test_F10_65th_total_model_row_fails_before_first_query",
    "root_alias": "test_F10_65th_total_model_row_fails_before_first_query",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F10_65th_total_model_row_fails_before_first_query",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M050",
    "module": "test_readiness_policy",
    "source_name": "test_F12_clock_check_dispatch_gap_is_unmeasured_no_retroactive_denial",
    "root_alias": "test_F12_clock_check_dispatch_gap_is_unmeasured_no_retroactive_denial",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F12_clock_check_dispatch_gap_is_unmeasured_no_retroactive_denial",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M051",
    "module": "test_readiness_policy",
    "source_name": "test_F12_forward_jump_denies_next_read_despite_short_controller_elapsed",
    "root_alias": "test_F12_forward_jump_denies_next_read_despite_short_controller_elapsed",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F12_forward_jump_denies_next_read_despite_short_controller_elapsed",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M052",
    "module": "test_readiness_policy",
    "source_name": "test_F13_actor_spoof_and_hidden_entry_are_not_projected",
    "root_alias": "test_F13_actor_spoof_and_hidden_entry_are_not_projected",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F13_actor_spoof_and_hidden_entry_are_not_projected",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M053",
    "module": "test_readiness_policy",
    "source_name": "test_F13_conflicting_entry_and_no_start_fail_closed",
    "root_alias": "test_F13_conflicting_entry_and_no_start_fail_closed",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F13_conflicting_entry_and_no_start_fail_closed",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M054",
    "module": "test_readiness_policy",
    "source_name": "test_F02_F03_F07_F13_JS_timer_lifetime_and_input_reservation_static_anchors",
    "root_alias": "test_F02_F03_F07_F13_JS_timer_lifetime_and_input_reservation_static_anchors",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F02_F03_F07_F13_JS_timer_lifetime_and_input_reservation_static_anchors",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M055",
    "module": "test_readiness_policy",
    "source_name": "test_F12_source_initial_deadline_range_uses_signed_Int64_not_new_clock_domain",
    "root_alias": "test_F12_source_initial_deadline_range_uses_signed_Int64_not_new_clock_domain",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F12_source_initial_deadline_range_uses_signed_Int64_not_new_clock_domain",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M056",
    "module": "test_readiness_policy",
    "source_name": "test_F04_T2_delayed_continuation_R2_allowed_R3_requires_its_own_gate",
    "root_alias": "test_F04_T2_delayed_continuation_R2_allowed_R3_requires_its_own_gate",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F04_T2_delayed_continuation_R2_allowed_R3_requires_its_own_gate",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M057",
    "module": "test_readiness_policy",
    "source_name": "test_F11_F13_overflow_before_session_latches_without_unowned_dispatch",
    "root_alias": "test_F11_F13_overflow_before_session_latches_without_unowned_dispatch",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F11_F13_overflow_before_session_latches_without_unowned_dispatch",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M058",
    "module": "test_readiness_policy",
    "source_name": "test_F10_required_returned_observation_257_fails_writer_never_becomes_success",
    "root_alias": "test_F10_required_returned_observation_257_fails_writer_never_becomes_success",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F10_required_returned_observation_257_fails_writer_never_becomes_success",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M059",
    "module": "test_readiness_policy",
    "source_name": "test_F11_serializer_normalizer_output_throwing_callbacks_fail_closed",
    "root_alias": "test_F11_serializer_normalizer_output_throwing_callbacks_fail_closed",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F11_serializer_normalizer_output_throwing_callbacks_fail_closed[failure0]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_F11_serializer_normalizer_output_throwing_callbacks_fail_closed[failure1]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F11_serializer_normalizer_output_throwing_callbacks_fail_closed[failure2]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M060",
    "module": "test_readiness_policy",
    "source_name": "test_F13_serialization_ignores_hidden_model_counts_results_and_errors",
    "root_alias": "test_F13_serialization_ignores_hidden_model_counts_results_and_errors",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F13_serialization_ignores_hidden_model_counts_results_and_errors",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M061",
    "module": "test_readiness_policy",
    "source_name": "test_F07_explicit_error_or_invalid_exit_cannot_admit_input",
    "root_alias": "test_F07_explicit_error_or_invalid_exit_cannot_admit_input",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F07_explicit_error_or_invalid_exit_cannot_admit_input[reply0]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F07_explicit_error_or_invalid_exit_cannot_admit_input[reply1]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_F07_explicit_error_or_invalid_exit_cannot_admit_input[reply2]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M062",
    "module": "test_readiness_policy",
    "source_name": "test_F10_oversized_selected_error_is_marked_prefix_with_ERROR_precedence",
    "root_alias": "test_F10_oversized_selected_error_is_marked_prefix_with_ERROR_precedence",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F10_oversized_selected_error_is_marked_prefix_with_ERROR_precedence",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M063",
    "module": "test_readiness_policy",
    "source_name": "test_F13_conflicting_entry_does_not_erase_visible_ERROR",
    "root_alias": "test_F13_conflicting_entry_does_not_erase_visible_ERROR",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F13_conflicting_entry_does_not_erase_visible_ERROR",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "M064",
    "module": "test_readiness_policy",
    "source_name": "test_F07_F10_agent_error_and_omission_guards_static_only",
    "root_alias": "test_F07_F10_agent_error_and_omission_guards_static_only",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_F07_F10_agent_error_and_omission_guards_static_only",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "P001",
    "module": "test_payload_stream_regression",
    "source_name": "test_F12_T4_post_writer_denial_controls_actual_caller",
    "root_alias": "test_r4_payload_stream_regression_F12_T4_post_writer_denial_controls_actual_caller",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_payload_stream_regression_F12_T4_post_writer_denial_controls_actual_caller[backward]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.011",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_F12_T4_post_writer_denial_controls_actual_caller[bool]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.009",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_F12_T4_post_writer_denial_controls_actual_caller[eq]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.029",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_F12_T4_post_writer_denial_controls_actual_caller[missing]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.008",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_F12_T4_post_writer_denial_controls_actual_caller[overflow]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.008",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_F12_T4_post_writer_denial_controls_actual_caller[past]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.014",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_F12_T4_post_writer_denial_controls_actual_caller[preorigin]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.009",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_F12_T4_post_writer_denial_controls_actual_caller[raised]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.009",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_F12_T4_post_writer_denial_controls_actual_caller[zero]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.010",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "P002",
    "module": "test_payload_stream_regression",
    "source_name": "test_F12_F13_admitted_output_is_independent_of_scalar_control",
    "root_alias": "test_r4_payload_stream_regression_F12_F13_admitted_output_is_independent_of_scalar_control",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_payload_stream_regression_F12_F13_admitted_output_is_independent_of_scalar_control",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.009",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "P003",
    "module": "test_payload_stream_regression",
    "source_name": "test_F12_writer_callback_advances_clock_at_operative_gate",
    "root_alias": "test_r4_payload_stream_regression_F12_writer_callback_advances_clock_at_operative_gate",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_payload_stream_regression_F12_writer_callback_advances_clock_at_operative_gate",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.008",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "P004",
    "module": "test_payload_stream_regression",
    "source_name": "test_HYI08_001_historical_mixed_output_static_counterexample",
    "root_alias": "test_r4_payload_stream_regression_HYI08_001_historical_mixed_output_static_counterexample",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_payload_stream_regression_HYI08_001_historical_mixed_output_static_counterexample[backward]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.011",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_001_historical_mixed_output_static_counterexample[error]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.011",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_001_historical_mixed_output_static_counterexample[expiry]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.014",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "P005",
    "module": "test_payload_stream_regression",
    "source_name": "test_HYI08_001_bounded_success_stream_truth",
    "root_alias": "test_r4_payload_stream_regression_HYI08_001_bounded_success_stream_truth",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_payload_stream_regression_HYI08_001_bounded_success_stream_truth[empty]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_001_bounded_success_stream_truth[emptystr]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_001_bounded_success_stream_truth[false]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_001_bounded_success_stream_truth[row]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_001_bounded_success_stream_truth[rowfalse]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_001_bounded_success_stream_truth[true]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_001_bounded_success_stream_truth[twofalse]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "P006",
    "module": "test_payload_stream_regression",
    "source_name": "test_HYI08_002_post_writer_gate_removal_is_rejected_with_comment_retained",
    "root_alias": "test_r4_payload_stream_regression_HYI08_002_post_writer_gate_removal_is_rejected_with_comment_retained",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_post_writer_gate_removal_is_rejected_with_comment_retained",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.002",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "P007",
    "module": "test_payload_stream_regression",
    "source_name": "test_HYI08_002_post_writer_gate_inversion_changes_dispatch",
    "root_alias": "test_r4_payload_stream_regression_HYI08_002_post_writer_gate_inversion_changes_dispatch",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_post_writer_gate_inversion_changes_dispatch",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.025",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "P008",
    "module": "test_payload_stream_regression",
    "source_name": "test_HYI08_002_caller_gate_inversion_changes_dispatch_independently_of_output",
    "root_alias": "test_r4_payload_stream_regression_HYI08_002_caller_gate_inversion_changes_dispatch_independently_of_output",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_caller_gate_inversion_changes_dispatch_independently_of_output",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.017",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "P009",
    "module": "test_payload_stream_regression",
    "source_name": "test_HYI08_002_output_capture_or_discard_is_rejected",
    "root_alias": "test_r4_payload_stream_regression_HYI08_002_output_capture_or_discard_is_rejected",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_output_capture_or_discard_is_rejected[array]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.006",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_output_capture_or_discard_is_rejected[conditional]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.005",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_output_capture_or_discard_is_rejected[pipe]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.005",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_output_capture_or_discard_is_rejected[void]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.006",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "P010",
    "module": "test_payload_stream_regression",
    "source_name": "test_F13_caller_reset_prevents_stale_true_on_next_denial",
    "root_alias": "test_r4_payload_stream_regression_F13_caller_reset_prevents_stale_true_on_next_denial",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_payload_stream_regression_F13_caller_reset_prevents_stale_true_on_next_denial",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.010",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "P011",
    "module": "test_payload_stream_regression",
    "source_name": "test_HYI08_002_missing_or_reordered_reset_is_rejected",
    "root_alias": "test_r4_payload_stream_regression_HYI08_002_missing_or_reordered_reset_is_rejected",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_missing_or_reordered_reset_is_rejected[aftercall]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.007",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_missing_or_reordered_reset_is_rejected[remove]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.007",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_missing_or_reordered_reset_is_rejected[true]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.008",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "P012",
    "module": "test_payload_stream_regression",
    "source_name": "test_F10_F11_T5_local_writer_fault_denies_without_retry_or_second_clock",
    "root_alias": "test_r4_payload_stream_regression_F10_F11_T5_local_writer_fault_denies_without_retry_or_second_clock",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_payload_stream_regression_F10_F11_T5_local_writer_fault_denies_without_retry_or_second_clock[outputfault]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.009",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_F10_F11_T5_local_writer_fault_denies_without_retry_or_second_clock[row64]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.008",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "P013",
    "module": "test_payload_stream_regression",
    "source_name": "test_F10_row63_admission_is_final_budgeted_row",
    "root_alias": "test_r4_payload_stream_regression_F10_row63_admission_is_final_budgeted_row",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_payload_stream_regression_F10_row63_admission_is_final_budgeted_row",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.010",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "P014",
    "module": "test_payload_stream_regression",
    "source_name": "test_F11_local_writer_fault_retains_existing_primary_error",
    "root_alias": "test_r4_payload_stream_regression_F11_local_writer_fault_retains_existing_primary_error",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_payload_stream_regression_F11_local_writer_fault_retains_existing_primary_error",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.008",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "P015",
    "module": "test_payload_stream_regression",
    "source_name": "test_F01_F08_F13_local_state_denies_before_clock_and_output",
    "root_alias": "test_r4_payload_stream_regression_F01_F08_F13_local_state_denies_before_clock_and_output",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_payload_stream_regression_F01_F08_F13_local_state_denies_before_clock_and_output[count]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.007",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_F01_F08_F13_local_state_denies_before_clock_and_output[identity]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.007",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_F01_F08_F13_local_state_denies_before_clock_and_output[order]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.007",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_F01_F08_F13_local_state_denies_before_clock_and_output[outcome]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.007",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_F01_F08_F13_local_state_denies_before_clock_and_output[stop]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.007",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_F01_F08_F13_local_state_denies_before_clock_and_output[writer]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.007",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "P016",
    "module": "test_payload_stream_regression",
    "source_name": "test_HYI08_002_extra_admission_statements_fail_closed",
    "root_alias": "test_r4_payload_stream_regression_HYI08_002_extra_admission_statements_fail_closed",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_extra_admission_statements_fail_closed[assign]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.002",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_extra_admission_statements_fail_closed[output]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.003",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_extra_admission_statements_fail_closed[return]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.003",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_extra_admission_statements_fail_closed[throw]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.002",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_extra_admission_statements_fail_closed[true]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.002",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "P017",
    "module": "test_payload_stream_regression",
    "source_name": "test_HYI08_002_extra_predicate_statements_fail_closed",
    "root_alias": "test_r4_payload_stream_regression_HYI08_002_extra_predicate_statements_fail_closed",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_extra_predicate_statements_fail_closed[assign]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.006",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_extra_predicate_statements_fail_closed[output]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.006",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_extra_predicate_statements_fail_closed[return]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.006",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_extra_predicate_statements_fail_closed[throw]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.006",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "P018",
    "module": "test_payload_stream_regression",
    "source_name": "test_HYI08_002_unsupported_support_body_fails_closed",
    "root_alias": "test_r4_payload_stream_regression_HYI08_002_unsupported_support_body_fails_closed",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_unsupported_support_body_fails_closed[clock]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_unsupported_support_body_fails_closed[error]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_unsupported_support_body_fails_closed[writer]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.002",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "P019",
    "module": "test_payload_stream_regression",
    "source_name": "test_HYI08_002_dispatch_before_admission_or_extra_caller_return_fails_closed",
    "root_alias": "test_r4_payload_stream_regression_HYI08_002_dispatch_before_admission_or_extra_caller_return_fails_closed",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_dispatch_before_admission_or_extra_caller_return_fails_closed",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.014",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "P020",
    "module": "test_payload_stream_regression",
    "source_name": "test_HYI08_002_unreachable_unsupported_predicate_condition_is_rejected",
    "root_alias": "test_r4_payload_stream_regression_HYI08_002_unreachable_unsupported_predicate_condition_is_rejected",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_unreachable_unsupported_predicate_condition_is_rejected",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "P021",
    "module": "test_payload_stream_regression",
    "source_name": "test_HYI08_002_writer_gate_inversion_changes_fault_control",
    "root_alias": "test_r4_payload_stream_regression_HYI08_002_writer_gate_inversion_changes_fault_control",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_writer_gate_inversion_changes_fault_control",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.015",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "P022",
    "module": "test_payload_stream_regression",
    "source_name": "test_HYI08_002_unsupported_statement_or_comparison_semantics_fail_closed",
    "root_alias": "test_r4_payload_stream_regression_HYI08_002_unsupported_statement_or_comparison_semantics_fail_closed",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_unsupported_statement_or_comparison_semantics_fail_closed[interpolated]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.007",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_unsupported_statement_or_comparison_semantics_fail_closed[joined]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.005",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_unsupported_statement_or_comparison_semantics_fail_closed[splitreturn]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.006",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_unsupported_statement_or_comparison_semantics_fail_closed[uncased]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.006",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "P023",
    "module": "test_payload_stream_regression",
    "source_name": "test_HYI08_002_callback_state_mutation_or_reentry_fails_closed",
    "root_alias": "test_r4_payload_stream_regression_HYI08_002_callback_state_mutation_or_reentry_fails_closed",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_callback_state_mutation_or_reentry_fails_closed",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.010",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "P024",
    "module": "test_payload_stream_regression",
    "source_name": "test_HYI08_002_exact_mixed_writer_clause_fails_closed_before_lowering",
    "root_alias": "test_r4_payload_stream_regression_HYI08_002_exact_mixed_writer_clause_fails_closed_before_lowering",
    "revision_scope": "ADDED_R5",
    "actual_cases": [
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_exact_mixed_writer_clause_fails_closed_before_lowering",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.002",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "P025",
    "module": "test_payload_stream_regression",
    "source_name": "test_HYI08_002_mixed_logical_family_is_rejected_in_every_group",
    "root_alias": "test_r4_payload_stream_regression_HYI08_002_mixed_logical_family_is_rejected_in_every_group",
    "revision_scope": "ADDED_R5",
    "actual_cases": [
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_mixed_logical_family_is_rejected_in_every_group[case]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.002",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_mixed_logical_family_is_rejected_in_every_group[leftgroup]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.002",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_mixed_logical_family_is_rejected_in_every_group[nestednot]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.003",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_mixed_logical_family_is_rejected_in_every_group[reverse]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.002",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_mixed_logical_family_is_rejected_in_every_group[rightgroup]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.002",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "P026",
    "module": "test_payload_stream_regression",
    "source_name": "test_HYI08_002_single_logical_family_nested_writer_conditions_preserved",
    "root_alias": "test_r4_payload_stream_regression_HYI08_002_single_logical_family_nested_writer_conditions_preserved",
    "revision_scope": "ADDED_R5",
    "actual_cases": [
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_single_logical_family_nested_writer_conditions_preserved[andallow]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.009",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_single_logical_family_nested_writer_conditions_preserved[anddeny]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.007",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_single_logical_family_nested_writer_conditions_preserved[orallow]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.008",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_payload_stream_regression_HYI08_002_single_logical_family_nested_writer_conditions_preserved[ordeny]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.007",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "E001",
    "module": "test_evidence_regression",
    "source_name": "test_F05_F13_session_Number_safe_integer_domain",
    "root_alias": "test_r4_evidence_regression_F05_F13_session_Number_safe_integer_domain",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_evidence_regression_F05_F13_session_Number_safe_integer_domain[edge-plus-one]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F05_F13_session_Number_safe_integer_domain[false]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F05_F13_session_Number_safe_integer_domain[fraction]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F05_F13_session_Number_safe_integer_domain[infinity]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F05_F13_session_Number_safe_integer_domain[integral-number]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F05_F13_session_Number_safe_integer_domain[nan]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F05_F13_session_Number_safe_integer_domain[negative-safe]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F05_F13_session_Number_safe_integer_domain[negative-unsafe]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F05_F13_session_Number_safe_integer_domain[negative-zero]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F05_F13_session_Number_safe_integer_domain[null]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F05_F13_session_Number_safe_integer_domain[one]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F05_F13_session_Number_safe_integer_domain[safe-edge-number]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F05_F13_session_Number_safe_integer_domain[safe-edge]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F05_F13_session_Number_safe_integer_domain[string]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F05_F13_session_Number_safe_integer_domain[true]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F05_F13_session_Number_safe_integer_domain[unsafe-number]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F05_F13_session_Number_safe_integer_domain[zero]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "E002",
    "module": "test_evidence_regression",
    "source_name": "test_F07_exit_Number_safe_integer_domain_and_missing_exit",
    "root_alias": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[input-false]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[input-fraction]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[input-infinity]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[input-nan]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[input-null]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[input-one-number]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[input-safe-negative]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[input-safe-positive]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[input-string]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[input-true]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[input-unsafe-negative]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[input-unsafe-number]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[input-unsafe-positive]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[input-zero-number]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[input-zero]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[launch-false]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[launch-fraction]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[launch-infinity]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[launch-nan]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[launch-null]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[launch-one-number]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[launch-safe-negative]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[launch-safe-positive]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[launch-string]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[launch-true]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[launch-unsafe-negative]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[launch-unsafe-number]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[launch-unsafe-positive]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[launch-zero-number]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[launch-zero]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "E003",
    "module": "test_evidence_regression",
    "source_name": "test_F07_explicit_tool_error_precedes_exit_and_session_validation",
    "root_alias": "test_r4_evidence_regression_F07_explicit_tool_error_precedes_exit_and_session_validation",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_evidence_regression_F07_explicit_tool_error_precedes_exit_and_session_validation[empty-error-input]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F07_explicit_tool_error_precedes_exit_and_session_validation[empty-error-launch]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F07_explicit_tool_error_precedes_exit_and_session_validation[false-error-input]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F07_explicit_tool_error_precedes_exit_and_session_validation[false-error-launch]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F07_explicit_tool_error_precedes_exit_and_session_validation[isError-input]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F07_explicit_tool_error_precedes_exit_and_session_validation[isError-launch]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F07_explicit_tool_error_precedes_exit_and_session_validation[zero-error-input]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F07_explicit_tool_error_precedes_exit_and_session_validation[zero-error-launch]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "E004",
    "module": "test_evidence_regression",
    "source_name": "test_F07_explicit_safe_exit_precedes_invalid_session_and_null_error_is_not_failure",
    "root_alias": "test_r4_evidence_regression_F07_explicit_safe_exit_precedes_invalid_session_and_null_error_is_not_failure",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_evidence_regression_F07_explicit_safe_exit_precedes_invalid_session_and_null_error_is_not_failure",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "E005",
    "module": "test_evidence_regression",
    "source_name": "test_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED",
    "root_alias": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r1-257]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r1-empty-status]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r1-empty]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r1-extra]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r1-name]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r1-null]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r1-status-missing]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r1-type]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r2-namespace-missing]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r2-namespace]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r2-null]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r2-type]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r3-extra]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r3-name-missing]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r3-name]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r3-not-list]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r3-null]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r3-two]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r3-type]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r3-zero]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "E006",
    "module": "test_evidence_regression",
    "source_name": "test_F09_missing_value_key_valid_values_and_nonrunning_R1_terminal",
    "root_alias": "test_r4_evidence_regression_F09_missing_value_key_valid_values_and_nonrunning_R1_terminal",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_evidence_regression_F09_missing_value_key_valid_values_and_nonrunning_R1_terminal",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "E007",
    "module": "test_evidence_regression",
    "source_name": "test_F09_F13_visible_ERROR_survives_malformed_value_denial_and_conflict",
    "root_alias": "test_r4_evidence_regression_F09_F13_visible_ERROR_survives_malformed_value_denial_and_conflict",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_evidence_regression_F09_F13_visible_ERROR_survives_malformed_value_denial_and_conflict[error-first-False]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F09_F13_visible_ERROR_survives_malformed_value_denial_and_conflict[error-first-True]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F09_F13_visible_ERROR_survives_malformed_value_denial_and_conflict[error-last-False]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F09_F13_visible_ERROR_survives_malformed_value_denial_and_conflict[error-last-True]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "E008",
    "module": "test_evidence_regression",
    "source_name": "test_F10_common64_event_cap_counts_generated_publication_and_omission",
    "root_alias": "test_r4_evidence_regression_F10_common64_event_cap_counts_generated_publication_and_omission",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_evidence_regression_F10_common64_event_cap_counts_generated_publication_and_omission[False-63]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F10_common64_event_cap_counts_generated_publication_and_omission[False-64]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F10_common64_event_cap_counts_generated_publication_and_omission[False-65]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F10_common64_event_cap_counts_generated_publication_and_omission[True-63]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.032",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F10_common64_event_cap_counts_generated_publication_and_omission[True-64]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.033",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F10_common64_event_cap_counts_generated_publication_and_omission[True-65]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.028",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "E009",
    "module": "test_evidence_regression",
    "source_name": "test_F10_F13_dropped_visible_primary_ERROR_and_entry_are_preserved_outside_event_prefix",
    "root_alias": "test_r4_evidence_regression_F10_F13_dropped_visible_primary_ERROR_and_entry_are_preserved_outside_event_prefix",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_evidence_regression_F10_F13_dropped_visible_primary_ERROR_and_entry_are_preserved_outside_event_prefix[False]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F10_F13_dropped_visible_primary_ERROR_and_entry_are_preserved_outside_event_prefix[True]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.030",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "E010",
    "module": "test_evidence_regression",
    "source_name": "test_F10_F13_hidden_ERROR_is_not_imported_and_visible_overall_ERROR_is_not_downgraded",
    "root_alias": "test_r4_evidence_regression_F10_F13_hidden_ERROR_is_not_imported_and_visible_overall_ERROR_is_not_downgraded",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_evidence_regression_F10_F13_hidden_ERROR_is_not_imported_and_visible_overall_ERROR_is_not_downgraded",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "E011",
    "module": "test_evidence_regression",
    "source_name": "test_F10_known_prior100_plus_current1_has_separate_cumulative_and_prefix_scopes",
    "root_alias": "test_r4_evidence_regression_F10_known_prior100_plus_current1_has_separate_cumulative_and_prefix_scopes",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_evidence_regression_F10_known_prior100_plus_current1_has_separate_cumulative_and_prefix_scopes[False]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.030",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F10_known_prior100_plus_current1_has_separate_cumulative_and_prefix_scopes[True]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.030",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "E012",
    "module": "test_evidence_regression",
    "source_name": "test_F10_known_returned_domain_no_prior_omission_still_reports_one_byte",
    "root_alias": "test_r4_evidence_regression_F10_known_returned_domain_no_prior_omission_still_reports_one_byte",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_evidence_regression_F10_known_returned_domain_no_prior_omission_still_reports_one_byte",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.033",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "E013",
    "module": "test_evidence_regression",
    "source_name": "test_F10_unknown_source_total_and_prior_loss_remain_null_with_current_prefix_known",
    "root_alias": "test_r4_evidence_regression_F10_unknown_source_total_and_prior_loss_remain_null_with_current_prefix_known",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_evidence_regression_F10_unknown_source_total_and_prior_loss_remain_null_with_current_prefix_known[prefix-without-total]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.033",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F10_unknown_source_total_and_prior_loss_remain_null_with_current_prefix_known[unknown-loss-without-total]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.031",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F10_unknown_source_total_and_prior_loss_remain_null_with_current_prefix_known[unknown-total-known-loss]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.028",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F10_unknown_source_total_and_prior_loss_remain_null_with_current_prefix_known[unknown-total-unknown-loss]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.033",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F10_unknown_source_total_and_prior_loss_remain_null_with_current_prefix_known[unscoped-known-loss]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.034",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "E014",
    "module": "test_evidence_regression",
    "source_name": "test_F10_malformed_or_contradictory_omission_accounting_fails_closed",
    "root_alias": "test_r4_evidence_regression_F10_malformed_or_contradictory_omission_accounting_fails_closed",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_evidence_regression_F10_malformed_or_contradictory_omission_accounting_fails_closed[boolean-loss]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F10_malformed_or_contradictory_omission_accounting_fails_closed[boolean-total]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F10_malformed_or_contradictory_omission_accounting_fails_closed[inconsistent-loss]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F10_malformed_or_contradictory_omission_accounting_fails_closed[negative-loss]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F10_malformed_or_contradictory_omission_accounting_fails_closed[negative-total]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F10_malformed_or_contradictory_omission_accounting_fails_closed[noninteger-loss]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F10_malformed_or_contradictory_omission_accounting_fails_closed[string-total]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F10_malformed_or_contradictory_omission_accounting_fails_closed[total-below-returned]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "E015",
    "module": "test_evidence_regression",
    "source_name": "test_F10_escaping_UTF8_surrogate_clipping_counts_source_bytes_and_final_JSON",
    "root_alias": "test_r4_evidence_regression_F10_escaping_UTF8_surrogate_clipping_counts_source_bytes_and_final_JSON",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_evidence_regression_F10_escaping_UTF8_surrogate_clipping_counts_source_bytes_and_final_JSON[astral]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.017",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F10_escaping_UTF8_surrogate_clipping_counts_source_bytes_and_final_JSON[backslash]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.036",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F10_escaping_UTF8_surrogate_clipping_counts_source_bytes_and_final_JSON[korean]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.023",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F10_escaping_UTF8_surrogate_clipping_counts_source_bytes_and_final_JSON[lone-surrogate]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.024",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F10_escaping_UTF8_surrogate_clipping_counts_source_bytes_and_final_JSON[nul]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.019",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_evidence_regression_F10_escaping_UTF8_surrogate_clipping_counts_source_bytes_and_final_JSON[quote]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.034",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "E016",
    "module": "test_evidence_regression",
    "source_name": "test_F10_explicit_surrogate_pair_not_split_and_invalid_UTF8_bytes_reversible",
    "root_alias": "test_r4_evidence_regression_F10_explicit_surrogate_pair_not_split_and_invalid_UTF8_bytes_reversible",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_evidence_regression_F10_explicit_surrogate_pair_not_split_and_invalid_UTF8_bytes_reversible",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.071",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "E017",
    "module": "test_evidence_regression",
    "source_name": "test_F10_summary_budget_and_metadata_errors_fail_closed_without_sidefiles",
    "root_alias": "test_r4_evidence_regression_F10_summary_budget_and_metadata_errors_fail_closed_without_sidefiles",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_evidence_regression_F10_summary_budget_and_metadata_errors_fail_closed_without_sidefiles",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "E018",
    "module": "test_evidence_regression",
    "source_name": "test_F10_r5_isolated_prior_event_loss_cannot_become_complete_without_new_loss",
    "root_alias": "test_r4_evidence_regression_F10_r5_isolated_prior_event_loss_cannot_become_complete_without_new_loss",
    "revision_scope": "ADDED_R5",
    "actual_cases": [
      {
        "name": "test_r4_evidence_regression_F10_r5_isolated_prior_event_loss_cannot_become_complete_without_new_loss",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "E019",
    "module": "test_evidence_regression",
    "source_name": "test_F10_r5_isolated_raw_prefix_with_zero_source_loss_fails_closed",
    "root_alias": "test_r4_evidence_regression_F10_r5_isolated_raw_prefix_with_zero_source_loss_fails_closed",
    "revision_scope": "ADDED_R5",
    "actual_cases": [
      {
        "name": "test_r4_evidence_regression_F10_r5_isolated_raw_prefix_with_zero_source_loss_fails_closed",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.000",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "A001",
    "module": "test_agent_source_regression",
    "source_name": "test_F01_agent_lane_reference_is_exact_not_current_source_authority",
    "root_alias": "test_r4_agent_source_regression_F01_agent_lane_reference_is_exact_not_current_source_authority",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_agent_source_regression_F01_agent_lane_reference_is_exact_not_current_source_authority",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "A002",
    "module": "test_agent_source_regression",
    "source_name": "test_F01_agent_lane_parent_payload_pin_only_change_is_supported_and_gated",
    "root_alias": "test_r4_agent_source_regression_F01_agent_lane_parent_payload_pin_only_change_is_supported_and_gated",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_agent_source_regression_F01_agent_lane_parent_payload_pin_only_change_is_supported_and_gated",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.002",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "A003",
    "module": "test_agent_source_regression",
    "source_name": "test_F01_agent_lane_pin_declaration_must_be_valid64hex",
    "root_alias": "test_r4_agent_source_regression_F01_agent_lane_pin_declaration_must_be_valid64hex",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_agent_source_regression_F01_agent_lane_pin_declaration_must_be_valid64hex[long]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F01_agent_lane_pin_declaration_must_be_valid64hex[nonhex]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F01_agent_lane_pin_declaration_must_be_valid64hex[short]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "A004",
    "module": "test_agent_source_regression",
    "source_name": "test_F01_agent_lane_uppercase_payload_pin_preserves_exact_payload_guard",
    "root_alias": "test_r4_agent_source_regression_F01_agent_lane_uppercase_payload_pin_preserves_exact_payload_guard",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_agent_source_regression_F01_agent_lane_uppercase_payload_pin_preserves_exact_payload_guard",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "A005",
    "module": "test_agent_source_regression",
    "source_name": "test_F01_agent_lane_admission_rejects_before_attempt_reservation",
    "root_alias": "test_r4_agent_source_regression_F01_agent_lane_admission_rejects_before_attempt_reservation",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_agent_source_regression_F01_agent_lane_admission_rejects_before_attempt_reservation[activation]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F01_agent_lane_admission_rejects_before_attempt_reservation[activationpin]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F01_agent_lane_admission_rejects_before_attempt_reservation[agentpin]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F01_agent_lane_admission_rejects_before_attempt_reservation[id]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F01_agent_lane_admission_rejects_before_attempt_reservation[invocationpin]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F01_agent_lane_admission_rejects_before_attempt_reservation[policy]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F01_agent_lane_admission_rejects_before_attempt_reservation[review]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F01_agent_lane_admission_rejects_before_attempt_reservation[reviewedpin]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "A006",
    "module": "test_agent_source_regression",
    "source_name": "test_T1_agent_lane_missing_route_or_existing_reservation_denies",
    "root_alias": "test_r4_agent_source_regression_T1_agent_lane_missing_route_or_existing_reservation_denies",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_agent_source_regression_T1_agent_lane_missing_route_or_existing_reservation_denies[attempt_reserved]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_T1_agent_lane_missing_route_or_existing_reservation_denies[timers_available]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_T1_agent_lane_missing_route_or_existing_reservation_denies[tools_available]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "A007",
    "module": "test_agent_source_regression",
    "source_name": "test_F03_agent_lane_actual_timer_branch_mutation_changes_call_trace",
    "root_alias": "test_r4_agent_source_regression_F03_agent_lane_actual_timer_branch_mutation_changes_call_trace",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_agent_source_regression_F03_agent_lane_actual_timer_branch_mutation_changes_call_trace[deleted_guard]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F03_agent_lane_actual_timer_branch_mutation_changes_call_trace[deleted_statement]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F03_agent_lane_actual_timer_branch_mutation_changes_call_trace[inverted]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F03_agent_lane_actual_timer_branch_mutation_changes_call_trace[original]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "A008",
    "module": "test_agent_source_regression",
    "source_name": "test_F13_agent_lane_guard_deletion_differs_at_false_continuation_state",
    "root_alias": "test_r4_agent_source_regression_F13_agent_lane_guard_deletion_differs_at_false_continuation_state",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_agent_source_regression_F13_agent_lane_guard_deletion_differs_at_false_continuation_state",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "A009",
    "module": "test_agent_source_regression",
    "source_name": "test_HYI08_002_agent_lane_unknown_control_mutations_fail_closed",
    "root_alias": "test_r4_agent_source_regression_HYI08_002_agent_lane_unknown_control_mutations_fail_closed",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_agent_source_regression_HYI08_002_agent_lane_unknown_control_mutations_fail_closed[attempt_reservation]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_HYI08_002_agent_lane_unknown_control_mutations_fail_closed[early_return]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_HYI08_002_agent_lane_unknown_control_mutations_fail_closed[early_throw]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_HYI08_002_agent_lane_unknown_control_mutations_fail_closed[exit_presence]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_HYI08_002_agent_lane_unknown_control_mutations_fail_closed[finally_await]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_HYI08_002_agent_lane_unknown_control_mutations_fail_closed[gate_await]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_HYI08_002_agent_lane_unknown_control_mutations_fail_closed[input_await]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_HYI08_002_agent_lane_unknown_control_mutations_fail_closed[input_guard]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_HYI08_002_agent_lane_unknown_control_mutations_fail_closed[input_reservation]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_HYI08_002_agent_lane_unknown_control_mutations_fail_closed[launch_await]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_HYI08_002_agent_lane_unknown_control_mutations_fail_closed[owned_session]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_HYI08_002_agent_lane_unknown_control_mutations_fail_closed[selected_projection]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_HYI08_002_agent_lane_unknown_control_mutations_fail_closed[session_predicate]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_HYI08_002_agent_lane_unknown_control_mutations_fail_closed[settlement]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_HYI08_002_agent_lane_unknown_control_mutations_fail_closed[successor]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_HYI08_002_agent_lane_unknown_control_mutations_fail_closed[terminal_projection]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_HYI08_002_agent_lane_unknown_control_mutations_fail_closed[tool_error]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "A010",
    "module": "test_agent_source_regression",
    "source_name": "test_HYI08_002_agent_lane_reordering_reservation_not_just_anchor_presence_is_rejected",
    "root_alias": "test_r4_agent_source_regression_HYI08_002_agent_lane_reordering_reservation_not_just_anchor_presence_is_rejected",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_agent_source_regression_HYI08_002_agent_lane_reordering_reservation_not_just_anchor_presence_is_rejected",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "A011",
    "module": "test_agent_source_regression",
    "source_name": "test_F02_T5_agent_lane_explicit_exit_precedes_owned_session_even_late",
    "root_alias": "test_r4_agent_source_regression_F02_T5_agent_lane_explicit_exit_precedes_owned_session_even_late",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_agent_source_regression_F02_T5_agent_lane_explicit_exit_precedes_owned_session_even_late[negative]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F02_T5_agent_lane_explicit_exit_precedes_owned_session_even_late[negative_safe]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F02_T5_agent_lane_explicit_exit_precedes_owned_session_even_late[positive]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F02_T5_agent_lane_explicit_exit_precedes_owned_session_even_late[safe]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F02_T5_agent_lane_explicit_exit_precedes_owned_session_even_late[zero]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "A012",
    "module": "test_agent_source_regression",
    "source_name": "test_F07_agent_lane_invalid_explicit_exit_is_error_before_any_input",
    "root_alias": "test_r4_agent_source_regression_F07_agent_lane_invalid_explicit_exit_is_error_before_any_input",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_agent_source_regression_F07_agent_lane_invalid_explicit_exit_is_error_before_any_input[-9007199254740992]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F07_agent_lane_invalid_explicit_exit_is_error_before_any_input[0]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F07_agent_lane_invalid_explicit_exit_is_error_before_any_input[9007199254740992]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F07_agent_lane_invalid_explicit_exit_is_error_before_any_input[False]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F07_agent_lane_invalid_explicit_exit_is_error_before_any_input[True]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "A013",
    "module": "test_agent_source_regression",
    "source_name": "test_F05_agent_lane_no_owned_safe_positive_initial_session_means_no_input",
    "root_alias": "test_r4_agent_source_regression_F05_agent_lane_no_owned_safe_positive_initial_session_means_no_input",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_agent_source_regression_F05_agent_lane_no_owned_safe_positive_initial_session_means_no_input[-1]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F05_agent_lane_no_owned_safe_positive_initial_session_means_no_input[-9007199254740992]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F05_agent_lane_no_owned_safe_positive_initial_session_means_no_input[0]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F05_agent_lane_no_owned_safe_positive_initial_session_means_no_input[7]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F05_agent_lane_no_owned_safe_positive_initial_session_means_no_input[9007199254740992]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F05_agent_lane_no_owned_safe_positive_initial_session_means_no_input[False]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.002",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F05_agent_lane_no_owned_safe_positive_initial_session_means_no_input[None]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F05_agent_lane_no_owned_safe_positive_initial_session_means_no_input[True]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "A014",
    "module": "test_agent_source_regression",
    "source_name": "test_F13_agent_lane_only_owned_initial_session_used_reservation_before_dispatch",
    "root_alias": "test_r4_agent_source_regression_F13_agent_lane_only_owned_initial_session_used_reservation_before_dispatch",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_agent_source_regression_F13_agent_lane_only_owned_initial_session_used_reservation_before_dispatch[1]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F13_agent_lane_only_owned_initial_session_used_reservation_before_dispatch[9007199254740991]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "A015",
    "module": "test_agent_source_regression",
    "source_name": "test_F07_agent_lane_initial_tool_errors_have_precedence_and_no_successors",
    "root_alias": "test_r4_agent_source_regression_F07_agent_lane_initial_tool_errors_have_precedence_and_no_successors",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_agent_source_regression_F07_agent_lane_initial_tool_errors_have_precedence_and_no_successors[array]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F07_agent_lane_initial_tool_errors_have_precedence_and_no_successors[empty_error]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F07_agent_lane_initial_tool_errors_have_precedence_and_no_successors[error]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F07_agent_lane_initial_tool_errors_have_precedence_and_no_successors[false_error]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F07_agent_lane_initial_tool_errors_have_precedence_and_no_successors[isError]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F07_agent_lane_initial_tool_errors_have_precedence_and_no_successors[null]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F07_agent_lane_initial_tool_errors_have_precedence_and_no_successors[scalar]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F07_agent_lane_initial_tool_errors_have_precedence_and_no_successors[zero_error]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "A016",
    "module": "test_agent_source_regression",
    "source_name": "test_F07_agent_lane_error_response_beats_exit_zero_session_and_apparent_rows",
    "root_alias": "test_r4_agent_source_regression_F07_agent_lane_error_response_beats_exit_zero_session_and_apparent_rows",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_agent_source_regression_F07_agent_lane_error_response_beats_exit_zero_session_and_apparent_rows",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "A017",
    "module": "test_agent_source_regression",
    "source_name": "test_F07_agent_lane_input_error_response_consumes_reservation_without_capture",
    "root_alias": "test_r4_agent_source_regression_F07_agent_lane_input_error_response_consumes_reservation_without_capture",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_agent_source_regression_F07_agent_lane_input_error_response_consumes_reservation_without_capture",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "A018",
    "module": "test_agent_source_regression",
    "source_name": "test_F06_F07_agent_lane_rejected_promises_are_consumed_and_lifetime_awaited",
    "root_alias": "test_r4_agent_source_regression_F06_F07_agent_lane_rejected_promises_are_consumed_and_lifetime_awaited",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_agent_source_regression_F06_F07_agent_lane_rejected_promises_are_consumed_and_lifetime_awaited[arm]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F06_F07_agent_lane_rejected_promises_are_consumed_and_lifetime_awaited[input]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F06_F07_agent_lane_rejected_promises_are_consumed_and_lifetime_awaited[launch]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "A019",
    "module": "test_agent_source_regression",
    "source_name": "test_F13_agent_lane_disarm_throw_still_settles_gate_without_claiming_timer_clear",
    "root_alias": "test_r4_agent_source_regression_F13_agent_lane_disarm_throw_still_settles_gate_without_claiming_timer_clear",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_agent_source_regression_F13_agent_lane_disarm_throw_still_settles_gate_without_claiming_timer_clear",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "A020",
    "module": "test_agent_source_regression",
    "source_name": "test_F06_F07_agent_lane_input_exit_response_preserves_transport_and_error",
    "root_alias": "test_r4_agent_source_regression_F06_F07_agent_lane_input_exit_response_preserves_transport_and_error",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_agent_source_regression_F06_F07_agent_lane_input_exit_response_preserves_transport_and_error[bool]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F06_F07_agent_lane_input_exit_response_preserves_transport_and_error[missing]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F06_F07_agent_lane_input_exit_response_preserves_transport_and_error[nonzero]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F06_F07_agent_lane_input_exit_response_preserves_transport_and_error[safe]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F06_F07_agent_lane_input_exit_response_preserves_transport_and_error[unsafe]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F06_F07_agent_lane_input_exit_response_preserves_transport_and_error[zero]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "A021",
    "module": "test_agent_source_regression",
    "source_name": "test_F03_F11_agent_lane_early_overflow_uses_same_reservation_and_awaits_input",
    "root_alias": "test_r4_agent_source_regression_F03_F11_agent_lane_early_overflow_uses_same_reservation_and_awaits_input",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_agent_source_regression_F03_F11_agent_lane_early_overflow_uses_same_reservation_and_awaits_input",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.052",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "A022",
    "module": "test_agent_source_regression",
    "source_name": "test_F11_agent_lane_payload_error_suppresses_overflow_input_and_preserves_primary",
    "root_alias": "test_r4_agent_source_regression_F11_agent_lane_payload_error_suppresses_overflow_input_and_preserves_primary",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_agent_source_regression_F11_agent_lane_payload_error_suppresses_overflow_input_and_preserves_primary",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.048",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "A023",
    "module": "test_agent_source_regression",
    "source_name": "test_F09_agent_lane_complete_selected_records_project_without_readiness_claim",
    "root_alias": "test_r4_agent_source_regression_F09_agent_lane_complete_selected_records_project_without_readiness_claim",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_agent_source_regression_F09_agent_lane_complete_selected_records_project_without_readiness_claim",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "A024",
    "module": "test_agent_source_regression",
    "source_name": "test_F09_agent_lane_missing_selected_row_preserves_entry_but_downgrades_outcome",
    "root_alias": "test_r4_agent_source_regression_F09_agent_lane_missing_selected_row_preserves_entry_but_downgrades_outcome",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_agent_source_regression_F09_agent_lane_missing_selected_row_preserves_entry_but_downgrades_outcome[R1_Name]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F09_agent_lane_missing_selected_row_preserves_entry_but_downgrades_outcome[R1_Status]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F09_agent_lane_missing_selected_row_preserves_entry_but_downgrades_outcome[R2_class_name]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F09_agent_lane_missing_selected_row_preserves_entry_but_downgrades_outcome[R2_namespace]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F09_agent_lane_missing_selected_row_preserves_entry_but_downgrades_outcome[R3_Name]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F09_agent_lane_missing_selected_row_preserves_entry_but_downgrades_outcome[R3_cardinality]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "A025",
    "module": "test_agent_source_regression",
    "source_name": "test_F09_agent_lane_inconsistent_selected_values_cannot_support_observed_terminal",
    "root_alias": "test_r4_agent_source_regression_F09_agent_lane_inconsistent_selected_values_cannot_support_observed_terminal",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_agent_source_regression_F09_agent_lane_inconsistent_selected_values_cannot_support_observed_terminal[R1_Name-other]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F09_agent_lane_inconsistent_selected_values_cannot_support_observed_terminal[R1_Status-Stopped]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F09_agent_lane_inconsistent_selected_values_cannot_support_observed_terminal[R2_class_name-other]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F09_agent_lane_inconsistent_selected_values_cannot_support_observed_terminal[R2_namespace-other]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F09_agent_lane_inconsistent_selected_values_cannot_support_observed_terminal[R3_Name-other]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F09_agent_lane_inconsistent_selected_values_cannot_support_observed_terminal[R3_cardinality-0]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F09_agent_lane_inconsistent_selected_values_cannot_support_observed_terminal[R3_cardinality-2]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "A026",
    "module": "test_agent_source_regression",
    "source_name": "test_F09_agent_lane_missing_bound_or_terminal_rows_fail_evidence_projection",
    "root_alias": "test_r4_agent_source_regression_F09_agent_lane_missing_bound_or_terminal_rows_fail_evidence_projection",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_agent_source_regression_F09_agent_lane_missing_bound_or_terminal_rows_fail_evidence_projection[attempt_id]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F09_agent_lane_missing_bound_or_terminal_rows_fail_evidence_projection[overall]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F09_agent_lane_missing_bound_or_terminal_rows_fail_evidence_projection[purpose]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F09_agent_lane_missing_bound_or_terminal_rows_fail_evidence_projection[result]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F09_agent_lane_missing_bound_or_terminal_rows_fail_evidence_projection[schema_version]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "A027",
    "module": "test_agent_source_regression",
    "source_name": "test_F13_agent_lane_admission_intent_and_exit_do_not_supply_actual_entry",
    "root_alias": "test_r4_agent_source_regression_F13_agent_lane_admission_intent_and_exit_do_not_supply_actual_entry",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_agent_source_regression_F13_agent_lane_admission_intent_and_exit_do_not_supply_actual_entry",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "A028",
    "module": "test_agent_source_regression",
    "source_name": "test_T5_F11_agent_lane_local_writer_omission_does_not_invent_hidden_no_start",
    "root_alias": "test_r4_agent_source_regression_T5_F11_agent_lane_local_writer_omission_does_not_invent_hidden_no_start",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_agent_source_regression_T5_F11_agent_lane_local_writer_omission_does_not_invent_hidden_no_start",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "A029",
    "module": "test_agent_source_regression",
    "source_name": "test_T4_agent_lane_not_run_requires_returned_denial_fields",
    "root_alias": "test_r4_agent_source_regression_T4_agent_lane_not_run_requires_returned_denial_fields",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_agent_source_regression_T4_agent_lane_not_run_requires_returned_denial_fields[lost_denial_reason]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_T4_agent_lane_not_run_requires_returned_denial_fields[usable_denial]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "A030",
    "module": "test_agent_source_regression",
    "source_name": "test_F11_agent_lane_visible_primary_error_survives_missing_rows_and_event_loss",
    "root_alias": "test_r4_agent_source_regression_F11_agent_lane_visible_primary_error_survives_missing_rows_and_event_loss",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_agent_source_regression_F11_agent_lane_visible_primary_error_survives_missing_rows_and_event_loss",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "A031",
    "module": "test_agent_source_regression",
    "source_name": "test_F09_F10_agent_lane_invalid_selected_scalar_remains_unknown",
    "root_alias": "test_r4_agent_source_regression_F09_F10_agent_lane_invalid_selected_scalar_remains_unknown",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_agent_source_regression_F09_F10_agent_lane_invalid_selected_scalar_remains_unknown[bool]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F09_F10_agent_lane_invalid_selected_scalar_remains_unknown[invalid_json]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F09_F10_agent_lane_invalid_selected_scalar_remains_unknown[null]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F09_F10_agent_lane_invalid_selected_scalar_remains_unknown[number]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_F09_F10_agent_lane_invalid_selected_scalar_remains_unknown[overlength]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "A032",
    "module": "test_agent_source_regression",
    "source_name": "test_F10_agent_lane_duplicate_and_row65_do_not_restore_evidence_complete",
    "root_alias": "test_r4_agent_source_regression_F10_agent_lane_duplicate_and_row65_do_not_restore_evidence_complete",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_agent_source_regression_F10_agent_lane_duplicate_and_row65_do_not_restore_evidence_complete",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  },
  {
    "ref": "A033",
    "module": "test_agent_source_regression",
    "source_name": "test_agent_lane_unsupported_scenario_values_fail_closed",
    "root_alias": "test_r4_agent_source_regression_agent_lane_unsupported_scenario_values_fail_closed",
    "revision_scope": "INHERITED",
    "actual_cases": [
      {
        "name": "test_r4_agent_source_regression_agent_lane_unsupported_scenario_values_fail_closed[ansi]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_agent_lane_unsupported_scenario_values_fail_closed[decoded_unicode]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_agent_lane_unsupported_scenario_values_fail_closed[fractional_metadata]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_agent_lane_unsupported_scenario_values_fail_closed[fractional_session]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_agent_lane_unsupported_scenario_values_fail_closed[lone_cr]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      },
      {
        "name": "test_r4_agent_source_regression_agent_lane_unsupported_scenario_values_fail_closed[raw_unicode]",
        "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
        "time": "0.001",
        "outcome": "PASS"
      }
    ]
  }
]
```

## Union and unlabelled actual names

Requirement-union full names (deduplicated; no adequacy labels inferred):

```json
[
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F01_F08_F13_saved_read_admission_state_predicates[patch0-ALLOW]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F01_F08_F13_saved_read_admission_state_predicates[patch1-LOCAL_STATE_ERROR]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F01_F08_F13_saved_read_admission_state_predicates[patch2-LOCAL_STATE_ERROR]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F01_F08_F13_saved_read_admission_state_predicates[patch3-LOCAL_STATE_ERROR]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F01_F08_F13_saved_read_admission_state_predicates[patch4-LOCAL_STATE_ERROR]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F01_F08_F13_saved_read_admission_state_predicates[patch5-LOCAL_DENIED]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F01_F08_F13_saved_read_admission_state_predicates[patch6-LOCAL_DENIED]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F01_F08_F13_saved_read_admission_state_predicates[patch7-LOCAL_DENIED]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F01_T1_missing_actual_requirement_rejects_before_controller_launch[bad0]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F01_T1_missing_actual_requirement_rejects_before_controller_launch[bad1]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F01_T1_missing_actual_requirement_rejects_before_controller_launch[bad2]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F01_T1_missing_actual_requirement_rejects_before_controller_launch[bad3]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F01_T1_wrong_payload_identity_never_dispatches"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F01_cross_boundary_latch_absence_is_not_rejection"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F02_F03_F07_F13_JS_timer_lifetime_and_input_reservation_static_anchors"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F02_T5_explicit_exit_zero_disarms_settles_no_input_even_late[1]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F02_T5_explicit_exit_zero_disarms_settles_no_input_even_late[29999]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F02_T5_explicit_exit_zero_disarms_settles_no_input_even_late[32000]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F02_three_actual_modeled_callbacks_once_in_order"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F03_timer_29999_then_30000_single_owned_input_exit_observed_separately"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F04_T2_delayed_continuation_R2_allowed_R3_requires_its_own_gate"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F04_T2_delayed_payload_origin_continues_after_external_target"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F04_T2_timer_latches_before_delayed_owned_response_no_guessed_session"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F04_T4_ordinary_origin_late_R1_denies_R2_at_local_clock_gate"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F05_no_session_missing_exit_terminal_text_never_stops_provider[response0]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F05_no_session_missing_exit_terminal_text_never_stops_provider[response1]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F05_no_session_missing_exit_terminal_text_never_stops_provider[response2]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F05_no_session_missing_exit_terminal_text_never_stops_provider[response3]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F05_no_session_missing_exit_terminal_text_never_stops_provider[response4]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F06_input_failure_or_missing_exit_consumes_attempt_no_later_calls[None-error3-CANCEL_INPUT_FAILED]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F06_input_failure_or_missing_exit_consumes_attempt_no_later_calls[response0-None-CANCEL_INPUT_SENT]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F06_input_failure_or_missing_exit_consumes_attempt_no_later_calls[response1-None-CANCEL_INPUT_SENT]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F06_input_failure_or_missing_exit_consumes_attempt_no_later_calls[response2-None-CANCEL_INPUT_FAILED]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F06_input_failure_or_missing_exit_consumes_attempt_no_later_calls[response4-None-CANCEL_INPUT_FAILED]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F07_F10_agent_error_and_omission_guards_static_only"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F07_explicit_error_or_invalid_exit_cannot_admit_input[reply0]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F07_explicit_error_or_invalid_exit_cannot_admit_input[reply1]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F07_explicit_error_or_invalid_exit_cannot_admit_input[reply2]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F07_tool_error_disarms_no_input_no_absence_inference[None]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F07_tool_error_disarms_no_input_no_absence_inference[reply0]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F07_tool_error_disarms_no_input_no_absence_inference[reply1]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F08_F09_F10_F13_saved_payload_order_writer_and_error_branch_anchors"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F08_R1_nonrunning_stops_before_R2_without_reread[Paused]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F08_R1_nonrunning_stops_before_R2_without_reread[StartPending]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F08_R1_nonrunning_stops_before_R2_without_reread[StopPending]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F08_R1_nonrunning_stops_before_R2_without_reread[Stopped]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F08_R1_nonrunning_stops_before_R2_without_reread[Unknown]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F08_exact_error_identity_retained_no_fallback[R1-NoServiceFoundForGivenName,Microsoft.PowerShell.Commands.GetServiceCommand-ObjectNotFound-404]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F08_exact_error_identity_retained_no_fallback[R1-PermissionDenied,Get-Service-PermissionDenied-5]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F08_exact_error_identity_retained_no_fallback[R2-CommandNotFoundException,Get-CimClass-ObjectNotFound-UNSUPPORTED]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F08_exact_error_identity_retained_no_fallback[R2-InvalidNamespace,Get-CimClass-MetadataError-0x8004100e]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F08_exact_error_identity_retained_no_fallback[R2-PermissionDenied,Get-CimClass-PermissionDenied-5]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F09_cardinality_schema_selected_fields_no_followup[R1-value0]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F09_cardinality_schema_selected_fields_no_followup[R1-value1]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F09_cardinality_schema_selected_fields_no_followup[R1-value2]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F09_cardinality_schema_selected_fields_no_followup[R2-value3]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F09_cardinality_schema_selected_fields_no_followup[R2-value4]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F09_cardinality_schema_selected_fields_no_followup[R2-value5]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F09_cardinality_schema_selected_fields_no_followup[R3-None]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F09_cardinality_schema_selected_fields_no_followup[R3-value10]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F09_cardinality_schema_selected_fields_no_followup[R3-value6]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F09_cardinality_schema_selected_fields_no_followup[R3-value7]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F09_cardinality_schema_selected_fields_no_followup[R3-value8]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F09_cardinality_schema_selected_fields_no_followup[R3-value9]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_64_rows_size_includes_JSON_escapes_and_line_endings"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_65th_total_model_row_fails_before_first_query"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_F11_primary_read_error_survives_secondary_writer_fault"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_all_application_row_classes_share_64_cap[ATTEMPT]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_all_application_row_classes_share_64_cap[ERROR_ID]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_all_application_row_classes_share_64_cap[OMITTED]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_all_application_row_classes_share_64_cap[P0]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_all_application_row_classes_share_64_cap[R1_ADMISSION]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_all_application_row_classes_share_64_cap[SCHEMA_VERSION]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_all_application_row_classes_share_64_cap[TERMINAL]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_evidence_raw_envelope_exact_and_one_more_includes_JSON_not_char_count"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_exact_1MiB_final_valid_JSON_plus_summary_and_each_plus_one_boundary"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_invalid_UTF8_raw_bytes_preserve_reversible_byte_map"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_label_64_65_ASCII_boundaries[-False]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_label_64_65_ASCII_boundaries[123-False]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_label_64_65_ASCII_boundaries[A B-False]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_label_64_65_ASCII_boundaries[A-B-False]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_label_64_65_ASCII_boundaries[AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA-True]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_label_64_65_ASCII_boundaries[AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA-False]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_label_64_65_ASCII_boundaries[A\\n-False]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_label_64_65_ASCII_boundaries[None-False]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_label_64_65_ASCII_boundaries[\\ud55c-False]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_label_64_65_ASCII_boundaries[_09azAZ-True]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_oversized_selected_error_is_marked_prefix_with_ERROR_precedence"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_primary_error_survives_large_raw_omission_and_terminal_success"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_required_returned_observation_257_fails_writer_never_becomes_success"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_required_scalar_257_or_nonstring_is_rejected_never_clipped[17]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_required_scalar_257_or_nonstring_is_rejected_never_clipped[None]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_required_scalar_257_or_nonstring_is_rejected_never_clipped[True]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_required_scalar_257_or_nonstring_is_rejected_never_clipped[\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600x]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_required_scalar_257_or_nonstring_is_rejected_never_clipped[\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_required_scalar_257_or_nonstring_is_rejected_never_clipped[\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_required_scalar_257_or_nonstring_is_rejected_never_clipped[xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_row_count_type_and_range_match_saved_source[-1]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_row_count_type_and_range_match_saved_source[0.0]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_row_count_type_and_range_match_saved_source[2147483648]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_row_count_type_and_range_match_saved_source[64]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_row_count_type_and_range_match_saved_source[65]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_row_count_type_and_range_match_saved_source[None]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_row_count_type_and_range_match_saved_source[True]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_scalar_utf16_json_semantics_and_ASCII_normalization[\"\\\\\\x08\\x0c\\n\\r\\t\\x00\\ud55c\\U0001f600\\ud800-12]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_scalar_utf16_json_semantics_and_ASCII_normalization[-0]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_scalar_utf16_json_semantics_and_ASCII_normalization[\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600\\U0001f600-256]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_scalar_utf16_json_semantics_and_ASCII_normalization[\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c\\ud55c-256]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_scalar_utf16_json_semantics_and_ASCII_normalization[\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800\\ud800-256]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_scalar_utf16_json_semantics_and_ASCII_normalization[\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00\\ud83d\\ude00-256]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_scalar_utf16_json_semantics_and_ASCII_normalization[xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx-256]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_selected_error_prefix_marker_fits_UTF16_even_split_surrogate"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_serialized_JSON_escape_UTF8_overflow_marked_not_complete[ascii-envelope-plus-one]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_serialized_JSON_escape_UTF8_overflow_marked_not_complete[backslash-500k]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_serialized_JSON_escape_UTF8_overflow_marked_not_complete[emoji-80k]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_serialized_JSON_escape_UTF8_overflow_marked_not_complete[korean-160k]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_serialized_JSON_escape_UTF8_overflow_marked_not_complete[nul-160k]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_serialized_JSON_escape_UTF8_overflow_marked_not_complete[quotes-500k]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_serialized_JSON_escape_UTF8_overflow_marked_not_complete[surrogate-160k]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_serializer_metadata_normalizer_and_provenance_faults_fail_closed[record0-x]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_serializer_metadata_normalizer_and_provenance_faults_fail_closed[record1-x]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_serializer_metadata_normalizer_and_provenance_faults_fail_closed[record2-x]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_serializer_metadata_normalizer_and_provenance_faults_fail_closed[record3-x]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_serializer_metadata_normalizer_and_provenance_faults_fail_closed[record4-x]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_serializer_metadata_normalizer_and_provenance_faults_fail_closed[record5-x]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F10_serializer_metadata_normalizer_and_provenance_faults_fail_closed[record6-raw6]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F11_F13_overflow_before_session_latches_without_unowned_dispatch"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F11_T3_receiver_loss_is_not_local_writer_failure_and_hidden_events_stay_unknown"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F11_T5_local_writer_failure_with_time_remaining_denies_next_read"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F11_receiver_incomplete_prefix_cannot_restore_complete_or_hidden_history"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F11_serializer_normalizer_output_throwing_callbacks_fail_closed[failure0]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F11_serializer_normalizer_output_throwing_callbacks_fail_closed[failure1]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F11_serializer_normalizer_output_throwing_callbacks_fail_closed[failure2]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F11_writer_callback_fault_phase_has_no_successors[admission]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F11_writer_callback_fault_phase_has_no_successors[header]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F11_writer_callback_fault_phase_has_no_successors[selected]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F11_writer_callback_fault_phase_has_no_successors[terminal]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_clock_check_dispatch_gap_is_unmeasured_no_retroactive_denial"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_clock_failure_before_first_query_no_probe[-1]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_clock_failure_before_first_query_no_probe[0]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_clock_failure_before_first_query_no_probe[9223372036854775808]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_clock_failure_before_first_query_no_probe[None]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_clock_failure_before_first_query_no_probe[bad_clock4]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_deadline_last_safe_long_boundary"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_forward_jump_denies_next_read_despite_short_controller_elapsed"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_invalid_initial_clock_never_substitutes[-1]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_invalid_initial_clock_never_substitutes[0]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_invalid_initial_clock_never_substitutes[1.5]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_invalid_initial_clock_never_substitutes[1]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_invalid_initial_clock_never_substitutes[9223372036554775808]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_invalid_initial_clock_never_substitutes[9223372036854775808]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_invalid_initial_clock_never_substitutes[False]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_invalid_initial_clock_never_substitutes[None]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_post_admission_writer_clock_recheck_denies_dispatch[300000010]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_post_admission_writer_clock_recheck_denies_dispatch[5]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_post_admission_writer_clock_recheck_denies_dispatch[None]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_post_admission_writer_clock_recheck_denies_dispatch[sample2]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_saved_clock_conditions_independently_match_model[-1-100-100-LOCAL_CLOCK_ERROR]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_saved_clock_conditions_independently_match_model[0-100-100-LOCAL_CLOCK_ERROR]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_saved_clock_conditions_independently_match_model[100-100-100-ALLOW]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_saved_clock_conditions_independently_match_model[100-100-100-LOCAL_CLOCK_ERROR]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_saved_clock_conditions_independently_match_model[100.0-100-100-LOCAL_CLOCK_ERROR]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_saved_clock_conditions_independently_match_model[101-100-102-LOCAL_CLOCK_ERROR]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_saved_clock_conditions_independently_match_model[300000099-100-101-ALLOW]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_saved_clock_conditions_independently_match_model[300000100-100-101-LOCAL_TARGET_REACHED]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_saved_clock_conditions_independently_match_model[300000101-100-101-LOCAL_TARGET_REACHED]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_saved_clock_conditions_independently_match_model[9223372036854775808-100-100-LOCAL_CLOCK_ERROR]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_saved_clock_conditions_independently_match_model[99-100-100-LOCAL_CLOCK_ERROR]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_saved_clock_conditions_independently_match_model[None-100-100-LOCAL_CLOCK_ERROR]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_saved_clock_conditions_independently_match_model[True-100-100-LOCAL_CLOCK_ERROR]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_source_admission_callbacks_compare_model_gate[20-ALLOW]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_source_admission_callbacks_compare_model_gate[300000010-LOCAL_TARGET_REACHED]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_source_admission_callbacks_compare_model_gate[9-LOCAL_CLOCK_ERROR]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_source_boundary_mutation_is_detected"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F12_source_initial_deadline_range_uses_signed_Int64_not_new_clock_domain"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F13_T4_complete_local_denial_proves_model_no_start_dropping_evidence_does_not"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F13_T5_lost_writer_fault_terminal_does_not_fill_receiver_error_or_no_start"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F13_actor_spoof_and_hidden_entry_are_not_projected"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F13_conflicting_entry_and_no_start_fail_closed"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F13_conflicting_entry_does_not_erase_visible_ERROR"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F13_dispatch_error_completion_intent_alone_retains_error_but_entry_unknown"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F13_early_overflow_timer_share_reservation_before_reentrant_dispatch[overflow]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F13_early_overflow_timer_share_reservation_before_reentrant_dispatch[timer]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F13_intent_increment_before_dispatch_failure_is_not_native_entry"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_F13_serialization_ignores_hidden_model_counts_results_and_errors"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F01_agent_lane_admission_rejects_before_attempt_reservation[activation]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F01_agent_lane_admission_rejects_before_attempt_reservation[activationpin]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F01_agent_lane_admission_rejects_before_attempt_reservation[agentpin]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F01_agent_lane_admission_rejects_before_attempt_reservation[id]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F01_agent_lane_admission_rejects_before_attempt_reservation[invocationpin]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F01_agent_lane_admission_rejects_before_attempt_reservation[policy]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F01_agent_lane_admission_rejects_before_attempt_reservation[review]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F01_agent_lane_admission_rejects_before_attempt_reservation[reviewedpin]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F01_agent_lane_parent_payload_pin_only_change_is_supported_and_gated"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F01_agent_lane_pin_declaration_must_be_valid64hex[long]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F01_agent_lane_pin_declaration_must_be_valid64hex[nonhex]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F01_agent_lane_pin_declaration_must_be_valid64hex[short]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F01_agent_lane_reference_is_exact_not_current_source_authority"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F01_agent_lane_uppercase_payload_pin_preserves_exact_payload_guard"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F02_T5_agent_lane_explicit_exit_precedes_owned_session_even_late[negative]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F02_T5_agent_lane_explicit_exit_precedes_owned_session_even_late[negative_safe]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F02_T5_agent_lane_explicit_exit_precedes_owned_session_even_late[positive]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F02_T5_agent_lane_explicit_exit_precedes_owned_session_even_late[safe]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F02_T5_agent_lane_explicit_exit_precedes_owned_session_even_late[zero]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F03_F11_agent_lane_early_overflow_uses_same_reservation_and_awaits_input"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F03_agent_lane_actual_timer_branch_mutation_changes_call_trace[deleted_guard]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F03_agent_lane_actual_timer_branch_mutation_changes_call_trace[deleted_statement]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F03_agent_lane_actual_timer_branch_mutation_changes_call_trace[inverted]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F03_agent_lane_actual_timer_branch_mutation_changes_call_trace[original]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F05_agent_lane_no_owned_safe_positive_initial_session_means_no_input[-1]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F05_agent_lane_no_owned_safe_positive_initial_session_means_no_input[-9007199254740992]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F05_agent_lane_no_owned_safe_positive_initial_session_means_no_input[0]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F05_agent_lane_no_owned_safe_positive_initial_session_means_no_input[7]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F05_agent_lane_no_owned_safe_positive_initial_session_means_no_input[9007199254740992]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F05_agent_lane_no_owned_safe_positive_initial_session_means_no_input[False]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F05_agent_lane_no_owned_safe_positive_initial_session_means_no_input[None]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F05_agent_lane_no_owned_safe_positive_initial_session_means_no_input[True]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F06_F07_agent_lane_input_exit_response_preserves_transport_and_error[bool]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F06_F07_agent_lane_input_exit_response_preserves_transport_and_error[missing]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F06_F07_agent_lane_input_exit_response_preserves_transport_and_error[nonzero]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F06_F07_agent_lane_input_exit_response_preserves_transport_and_error[safe]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F06_F07_agent_lane_input_exit_response_preserves_transport_and_error[unsafe]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F06_F07_agent_lane_input_exit_response_preserves_transport_and_error[zero]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F06_F07_agent_lane_rejected_promises_are_consumed_and_lifetime_awaited[arm]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F06_F07_agent_lane_rejected_promises_are_consumed_and_lifetime_awaited[input]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F06_F07_agent_lane_rejected_promises_are_consumed_and_lifetime_awaited[launch]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F07_agent_lane_error_response_beats_exit_zero_session_and_apparent_rows"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F07_agent_lane_initial_tool_errors_have_precedence_and_no_successors[array]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F07_agent_lane_initial_tool_errors_have_precedence_and_no_successors[empty_error]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F07_agent_lane_initial_tool_errors_have_precedence_and_no_successors[error]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F07_agent_lane_initial_tool_errors_have_precedence_and_no_successors[false_error]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F07_agent_lane_initial_tool_errors_have_precedence_and_no_successors[isError]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F07_agent_lane_initial_tool_errors_have_precedence_and_no_successors[null]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F07_agent_lane_initial_tool_errors_have_precedence_and_no_successors[scalar]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F07_agent_lane_initial_tool_errors_have_precedence_and_no_successors[zero_error]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F07_agent_lane_input_error_response_consumes_reservation_without_capture"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F07_agent_lane_invalid_explicit_exit_is_error_before_any_input[-9007199254740992]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F07_agent_lane_invalid_explicit_exit_is_error_before_any_input[0]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F07_agent_lane_invalid_explicit_exit_is_error_before_any_input[9007199254740992]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F07_agent_lane_invalid_explicit_exit_is_error_before_any_input[False]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F07_agent_lane_invalid_explicit_exit_is_error_before_any_input[True]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F09_F10_agent_lane_invalid_selected_scalar_remains_unknown[bool]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F09_F10_agent_lane_invalid_selected_scalar_remains_unknown[invalid_json]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F09_F10_agent_lane_invalid_selected_scalar_remains_unknown[null]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F09_F10_agent_lane_invalid_selected_scalar_remains_unknown[number]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F09_F10_agent_lane_invalid_selected_scalar_remains_unknown[overlength]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F09_agent_lane_complete_selected_records_project_without_readiness_claim"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F09_agent_lane_inconsistent_selected_values_cannot_support_observed_terminal[R1_Name-other]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F09_agent_lane_inconsistent_selected_values_cannot_support_observed_terminal[R1_Status-Stopped]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F09_agent_lane_inconsistent_selected_values_cannot_support_observed_terminal[R2_class_name-other]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F09_agent_lane_inconsistent_selected_values_cannot_support_observed_terminal[R2_namespace-other]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F09_agent_lane_inconsistent_selected_values_cannot_support_observed_terminal[R3_Name-other]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F09_agent_lane_inconsistent_selected_values_cannot_support_observed_terminal[R3_cardinality-0]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F09_agent_lane_inconsistent_selected_values_cannot_support_observed_terminal[R3_cardinality-2]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F09_agent_lane_missing_bound_or_terminal_rows_fail_evidence_projection[attempt_id]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F09_agent_lane_missing_bound_or_terminal_rows_fail_evidence_projection[overall]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F09_agent_lane_missing_bound_or_terminal_rows_fail_evidence_projection[purpose]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F09_agent_lane_missing_bound_or_terminal_rows_fail_evidence_projection[result]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F09_agent_lane_missing_bound_or_terminal_rows_fail_evidence_projection[schema_version]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F09_agent_lane_missing_selected_row_preserves_entry_but_downgrades_outcome[R1_Name]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F09_agent_lane_missing_selected_row_preserves_entry_but_downgrades_outcome[R1_Status]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F09_agent_lane_missing_selected_row_preserves_entry_but_downgrades_outcome[R2_class_name]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F09_agent_lane_missing_selected_row_preserves_entry_but_downgrades_outcome[R2_namespace]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F09_agent_lane_missing_selected_row_preserves_entry_but_downgrades_outcome[R3_Name]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F09_agent_lane_missing_selected_row_preserves_entry_but_downgrades_outcome[R3_cardinality]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F10_agent_lane_duplicate_and_row65_do_not_restore_evidence_complete"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F11_agent_lane_payload_error_suppresses_overflow_input_and_preserves_primary"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F11_agent_lane_visible_primary_error_survives_missing_rows_and_event_loss"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F13_agent_lane_admission_intent_and_exit_do_not_supply_actual_entry"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F13_agent_lane_disarm_throw_still_settles_gate_without_claiming_timer_clear"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F13_agent_lane_guard_deletion_differs_at_false_continuation_state"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F13_agent_lane_only_owned_initial_session_used_reservation_before_dispatch[1]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_F13_agent_lane_only_owned_initial_session_used_reservation_before_dispatch[9007199254740991]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_T1_agent_lane_missing_route_or_existing_reservation_denies[attempt_reserved]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_T1_agent_lane_missing_route_or_existing_reservation_denies[timers_available]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_T1_agent_lane_missing_route_or_existing_reservation_denies[tools_available]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_T4_agent_lane_not_run_requires_returned_denial_fields[lost_denial_reason]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_T4_agent_lane_not_run_requires_returned_denial_fields[usable_denial]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_agent_source_regression_T5_F11_agent_lane_local_writer_omission_does_not_invent_hidden_no_start"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F05_F13_session_Number_safe_integer_domain[edge-plus-one]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F05_F13_session_Number_safe_integer_domain[false]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F05_F13_session_Number_safe_integer_domain[fraction]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F05_F13_session_Number_safe_integer_domain[infinity]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F05_F13_session_Number_safe_integer_domain[integral-number]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F05_F13_session_Number_safe_integer_domain[nan]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F05_F13_session_Number_safe_integer_domain[negative-safe]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F05_F13_session_Number_safe_integer_domain[negative-unsafe]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F05_F13_session_Number_safe_integer_domain[negative-zero]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F05_F13_session_Number_safe_integer_domain[null]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F05_F13_session_Number_safe_integer_domain[one]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F05_F13_session_Number_safe_integer_domain[safe-edge-number]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F05_F13_session_Number_safe_integer_domain[safe-edge]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F05_F13_session_Number_safe_integer_domain[string]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F05_F13_session_Number_safe_integer_domain[true]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F05_F13_session_Number_safe_integer_domain[unsafe-number]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F05_F13_session_Number_safe_integer_domain[zero]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[input-false]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[input-fraction]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[input-infinity]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[input-nan]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[input-null]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[input-one-number]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[input-safe-negative]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[input-safe-positive]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[input-string]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[input-true]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[input-unsafe-negative]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[input-unsafe-number]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[input-unsafe-positive]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[input-zero-number]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[input-zero]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[launch-false]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[launch-fraction]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[launch-infinity]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[launch-nan]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[launch-null]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[launch-one-number]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[launch-safe-negative]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[launch-safe-positive]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[launch-string]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[launch-true]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[launch-unsafe-negative]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[launch-unsafe-number]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[launch-unsafe-positive]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[launch-zero-number]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_exit_Number_safe_integer_domain_and_missing_exit[launch-zero]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_explicit_safe_exit_precedes_invalid_session_and_null_error_is_not_failure"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_explicit_tool_error_precedes_exit_and_session_validation[empty-error-input]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_explicit_tool_error_precedes_exit_and_session_validation[empty-error-launch]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_explicit_tool_error_precedes_exit_and_session_validation[false-error-input]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_explicit_tool_error_precedes_exit_and_session_validation[false-error-launch]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_explicit_tool_error_precedes_exit_and_session_validation[isError-input]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_explicit_tool_error_precedes_exit_and_session_validation[isError-launch]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_explicit_tool_error_precedes_exit_and_session_validation[zero-error-input]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F07_explicit_tool_error_precedes_exit_and_session_validation[zero-error-launch]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F09_F13_visible_ERROR_survives_malformed_value_denial_and_conflict[error-first-False]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F09_F13_visible_ERROR_survives_malformed_value_denial_and_conflict[error-first-True]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F09_F13_visible_ERROR_survives_malformed_value_denial_and_conflict[error-last-False]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F09_F13_visible_ERROR_survives_malformed_value_denial_and_conflict[error-last-True]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r1-257]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r1-empty-status]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r1-empty]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r1-extra]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r1-name]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r1-null]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r1-status-missing]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r1-type]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r2-namespace-missing]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r2-namespace]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r2-null]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r2-type]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r3-extra]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r3-name-missing]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r3-name]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r3-not-list]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r3-null]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r3-two]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r3-type]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED[r3-zero]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F09_missing_value_key_valid_values_and_nonrunning_R1_terminal"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F10_F13_dropped_visible_primary_ERROR_and_entry_are_preserved_outside_event_prefix[False]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F10_F13_dropped_visible_primary_ERROR_and_entry_are_preserved_outside_event_prefix[True]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F10_F13_hidden_ERROR_is_not_imported_and_visible_overall_ERROR_is_not_downgraded"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F10_common64_event_cap_counts_generated_publication_and_omission[False-63]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F10_common64_event_cap_counts_generated_publication_and_omission[False-64]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F10_common64_event_cap_counts_generated_publication_and_omission[False-65]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F10_common64_event_cap_counts_generated_publication_and_omission[True-63]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F10_common64_event_cap_counts_generated_publication_and_omission[True-64]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F10_common64_event_cap_counts_generated_publication_and_omission[True-65]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F10_escaping_UTF8_surrogate_clipping_counts_source_bytes_and_final_JSON[astral]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F10_escaping_UTF8_surrogate_clipping_counts_source_bytes_and_final_JSON[backslash]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F10_escaping_UTF8_surrogate_clipping_counts_source_bytes_and_final_JSON[korean]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F10_escaping_UTF8_surrogate_clipping_counts_source_bytes_and_final_JSON[lone-surrogate]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F10_escaping_UTF8_surrogate_clipping_counts_source_bytes_and_final_JSON[nul]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F10_escaping_UTF8_surrogate_clipping_counts_source_bytes_and_final_JSON[quote]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F10_explicit_surrogate_pair_not_split_and_invalid_UTF8_bytes_reversible"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F10_known_prior100_plus_current1_has_separate_cumulative_and_prefix_scopes[False]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F10_known_prior100_plus_current1_has_separate_cumulative_and_prefix_scopes[True]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F10_known_returned_domain_no_prior_omission_still_reports_one_byte"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F10_malformed_or_contradictory_omission_accounting_fails_closed[boolean-loss]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F10_malformed_or_contradictory_omission_accounting_fails_closed[boolean-total]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F10_malformed_or_contradictory_omission_accounting_fails_closed[inconsistent-loss]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F10_malformed_or_contradictory_omission_accounting_fails_closed[negative-loss]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F10_malformed_or_contradictory_omission_accounting_fails_closed[negative-total]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F10_malformed_or_contradictory_omission_accounting_fails_closed[noninteger-loss]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F10_malformed_or_contradictory_omission_accounting_fails_closed[string-total]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F10_malformed_or_contradictory_omission_accounting_fails_closed[total-below-returned]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F10_r5_isolated_prior_event_loss_cannot_become_complete_without_new_loss"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F10_r5_isolated_raw_prefix_with_zero_source_loss_fails_closed"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F10_summary_budget_and_metadata_errors_fail_closed_without_sidefiles"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F10_unknown_source_total_and_prior_loss_remain_null_with_current_prefix_known[prefix-without-total]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F10_unknown_source_total_and_prior_loss_remain_null_with_current_prefix_known[unknown-loss-without-total]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F10_unknown_source_total_and_prior_loss_remain_null_with_current_prefix_known[unknown-total-known-loss]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F10_unknown_source_total_and_prior_loss_remain_null_with_current_prefix_known[unknown-total-unknown-loss]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_evidence_regression_F10_unknown_source_total_and_prior_loss_remain_null_with_current_prefix_known[unscoped-known-loss]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_payload_stream_regression_F01_F08_F13_local_state_denies_before_clock_and_output[count]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_payload_stream_regression_F01_F08_F13_local_state_denies_before_clock_and_output[identity]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_payload_stream_regression_F01_F08_F13_local_state_denies_before_clock_and_output[order]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_payload_stream_regression_F01_F08_F13_local_state_denies_before_clock_and_output[outcome]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_payload_stream_regression_F01_F08_F13_local_state_denies_before_clock_and_output[stop]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_payload_stream_regression_F01_F08_F13_local_state_denies_before_clock_and_output[writer]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_payload_stream_regression_F10_F11_T5_local_writer_fault_denies_without_retry_or_second_clock[outputfault]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_payload_stream_regression_F10_F11_T5_local_writer_fault_denies_without_retry_or_second_clock[row64]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_payload_stream_regression_F10_row63_admission_is_final_budgeted_row"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_payload_stream_regression_F11_local_writer_fault_retains_existing_primary_error"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_payload_stream_regression_F12_F13_admitted_output_is_independent_of_scalar_control"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_payload_stream_regression_F12_T4_post_writer_denial_controls_actual_caller[backward]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_payload_stream_regression_F12_T4_post_writer_denial_controls_actual_caller[bool]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_payload_stream_regression_F12_T4_post_writer_denial_controls_actual_caller[eq]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_payload_stream_regression_F12_T4_post_writer_denial_controls_actual_caller[missing]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_payload_stream_regression_F12_T4_post_writer_denial_controls_actual_caller[overflow]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_payload_stream_regression_F12_T4_post_writer_denial_controls_actual_caller[past]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_payload_stream_regression_F12_T4_post_writer_denial_controls_actual_caller[preorigin]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_payload_stream_regression_F12_T4_post_writer_denial_controls_actual_caller[raised]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_payload_stream_regression_F12_T4_post_writer_denial_controls_actual_caller[zero]"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_payload_stream_regression_F12_writer_callback_advances_clock_at_operative_gate"
  },
  {
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "name": "test_r4_payload_stream_regression_F13_caller_reset_prevents_stale_true_on_next_denial"
  }
]
```

Names not labelled by any of the 18 authored requirement maps:

```json
[
  {
    "name": "test_r4_payload_stream_regression_HYI08_001_historical_mixed_output_static_counterexample[expiry]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.014",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_001_historical_mixed_output_static_counterexample[backward]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.011",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_001_historical_mixed_output_static_counterexample[error]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.011",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_001_bounded_success_stream_truth[empty]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.000",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_001_bounded_success_stream_truth[false]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.000",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_001_bounded_success_stream_truth[true]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.001",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_001_bounded_success_stream_truth[emptystr]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.000",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_001_bounded_success_stream_truth[row]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.000",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_001_bounded_success_stream_truth[rowfalse]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.000",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_001_bounded_success_stream_truth[twofalse]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.000",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_post_writer_gate_removal_is_rejected_with_comment_retained",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.002",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_post_writer_gate_inversion_changes_dispatch",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.025",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_caller_gate_inversion_changes_dispatch_independently_of_output",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.017",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_output_capture_or_discard_is_rejected[array]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.006",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_output_capture_or_discard_is_rejected[conditional]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.005",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_output_capture_or_discard_is_rejected[void]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.006",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_output_capture_or_discard_is_rejected[pipe]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.005",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_missing_or_reordered_reset_is_rejected[remove]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.007",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_missing_or_reordered_reset_is_rejected[true]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.008",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_missing_or_reordered_reset_is_rejected[aftercall]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.007",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_extra_admission_statements_fail_closed[return]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.003",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_extra_admission_statements_fail_closed[true]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.002",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_extra_admission_statements_fail_closed[throw]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.002",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_extra_admission_statements_fail_closed[output]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.003",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_extra_admission_statements_fail_closed[assign]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.002",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_extra_predicate_statements_fail_closed[return]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.006",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_extra_predicate_statements_fail_closed[throw]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.006",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_extra_predicate_statements_fail_closed[output]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.006",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_extra_predicate_statements_fail_closed[assign]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.006",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_unsupported_support_body_fails_closed[error]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.001",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_unsupported_support_body_fails_closed[clock]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.001",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_unsupported_support_body_fails_closed[writer]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.002",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_dispatch_before_admission_or_extra_caller_return_fails_closed",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.014",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_unreachable_unsupported_predicate_condition_is_rejected",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.001",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_writer_gate_inversion_changes_fault_control",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.015",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_unsupported_statement_or_comparison_semantics_fail_closed[joined]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.005",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_unsupported_statement_or_comparison_semantics_fail_closed[splitreturn]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.006",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_unsupported_statement_or_comparison_semantics_fail_closed[interpolated]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.007",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_unsupported_statement_or_comparison_semantics_fail_closed[uncased]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.006",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_callback_state_mutation_or_reentry_fails_closed",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.010",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_exact_mixed_writer_clause_fails_closed_before_lowering",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.002",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_mixed_logical_family_is_rejected_in_every_group[reverse]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.002",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_mixed_logical_family_is_rejected_in_every_group[leftgroup]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.002",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_mixed_logical_family_is_rejected_in_every_group[rightgroup]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.002",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_mixed_logical_family_is_rejected_in_every_group[nestednot]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.003",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_mixed_logical_family_is_rejected_in_every_group[case]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.002",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_single_logical_family_nested_writer_conditions_preserved[orallow]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.008",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_single_logical_family_nested_writer_conditions_preserved[ordeny]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.007",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_single_logical_family_nested_writer_conditions_preserved[anddeny]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.007",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_payload_stream_regression_HYI08_002_single_logical_family_nested_writer_conditions_preserved[andallow]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.009",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_agent_source_regression_HYI08_002_agent_lane_unknown_control_mutations_fail_closed[attempt_reservation]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.001",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_agent_source_regression_HYI08_002_agent_lane_unknown_control_mutations_fail_closed[input_reservation]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.001",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_agent_source_regression_HYI08_002_agent_lane_unknown_control_mutations_fail_closed[input_guard]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.001",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_agent_source_regression_HYI08_002_agent_lane_unknown_control_mutations_fail_closed[session_predicate]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.001",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_agent_source_regression_HYI08_002_agent_lane_unknown_control_mutations_fail_closed[exit_presence]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.001",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_agent_source_regression_HYI08_002_agent_lane_unknown_control_mutations_fail_closed[settlement]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.001",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_agent_source_regression_HYI08_002_agent_lane_unknown_control_mutations_fail_closed[gate_await]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.001",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_agent_source_regression_HYI08_002_agent_lane_unknown_control_mutations_fail_closed[launch_await]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.001",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_agent_source_regression_HYI08_002_agent_lane_unknown_control_mutations_fail_closed[input_await]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.001",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_agent_source_regression_HYI08_002_agent_lane_unknown_control_mutations_fail_closed[finally_await]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.001",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_agent_source_regression_HYI08_002_agent_lane_unknown_control_mutations_fail_closed[selected_projection]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.001",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_agent_source_regression_HYI08_002_agent_lane_unknown_control_mutations_fail_closed[terminal_projection]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.001",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_agent_source_regression_HYI08_002_agent_lane_unknown_control_mutations_fail_closed[tool_error]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.001",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_agent_source_regression_HYI08_002_agent_lane_unknown_control_mutations_fail_closed[owned_session]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.001",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_agent_source_regression_HYI08_002_agent_lane_unknown_control_mutations_fail_closed[early_return]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.001",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_agent_source_regression_HYI08_002_agent_lane_unknown_control_mutations_fail_closed[early_throw]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.001",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_agent_source_regression_HYI08_002_agent_lane_unknown_control_mutations_fail_closed[successor]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.001",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_agent_source_regression_HYI08_002_agent_lane_reordering_reservation_not_just_anchor_presence_is_rejected",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.001",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_agent_source_regression_agent_lane_unsupported_scenario_values_fail_closed[ansi]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.001",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_agent_source_regression_agent_lane_unsupported_scenario_values_fail_closed[lone_cr]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.001",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_agent_source_regression_agent_lane_unsupported_scenario_values_fail_closed[decoded_unicode]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.001",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_agent_source_regression_agent_lane_unsupported_scenario_values_fail_closed[raw_unicode]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.001",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_agent_source_regression_agent_lane_unsupported_scenario_values_fail_closed[fractional_metadata]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.001",
    "outcome": "PASS"
  },
  {
    "name": "test_r4_agent_source_regression_agent_lane_unsupported_scenario_values_fail_closed[fractional_session]",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.001",
    "outcome": "PASS"
  },
  {
    "name": "test_source_adapter_rejects_code_outside_narrow_predicate_language",
    "classname": ".orchestration.reports.PREP-HYPERV-READINESS-001-03.test_readiness_policy",
    "time": "0.000",
    "outcome": "PASS"
  }
]
```

Names unmatched by the full 142-alias inventory:

```json
[]
```

## Historical evidence and limitations

Prior human r4 480 PASS remains separate bound predecessor history. This support neither reran it nor changed its reports, receipts or finding dispositions. The unchanged source alias prefix does not reattribute this new saved r5 run to r4.

Current support establishes names/ref/outcome correspondence only. It does not evaluate test assertions, adapter semantics, PS/JS grammar fidelity, runtime qualification, complete input integrity, human execution provenance or native executable readiness. No phase acceptance, finding closure, dispatch, reviewer activation or native grant follows from this report. Saved XML absence of failure children is not proof of assertion adequacy. No collected count is inferred. All agent behavioral execution remains NOT_RUN_BY_AGENT.

The first correspondence orchestration call was rejected by the JavaScript tool parser before shell dispatch; no Python or DATA command ran in that call. The corrected tool encoding dispatched the only correspondence process. No failed shell/runtime command was retried or bypassed. Only this NEW report is written; parent intake/activation and role08 review remain independent responsibilities.

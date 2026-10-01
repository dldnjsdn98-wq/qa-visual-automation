# Independent observer validation review12

Disposition: **PASS_SCOPED_HOST_FOCUSED_VALIDATION**.

Authority: `.orchestration/handoffs/PHASE-3-observer-focused-validation-01.md`. This review assesses frozen saved execution evidence for the applied observer refactor. Reviewer activity was file reading, hashing and static inspection only; no imports, collection, tests, Docker, native pressure, database calls, source changes or reruns. Requested reviewer configuration was Mill Sol/high; actual model configuration is unverified.

## Actual results

| Assigned lane | Saved result | Independent assessment |
|---|---|---|
| Primary | Exit0; 24 passed, 1 deselected | JUnit24 tests, zero failures/errors/skips. Eight environment cases and sixteen diagnostic parser/persistence/control-flow cases passed. |
| Separate re-export | Exit0; 1 passed | JUnit1 test, zero failures/errors/skips; recorded `db_connect_calls=0`. |
| Pure oracle | Exit0; 12 passed | JUnit12 tests, zero failures/errors/skips. |
| Collection only | Exit0; exactly1 collected | JUnit0 executed tests; inventory confirms1 collected item and345 modules. This is not an additional passing test. |

Total: **37 executed host tests passed**, with one primary deselection and a separate one-item collection check. Saved commands show each assigned check executed once. All stderr artifacts are empty. The primary exercises adopted diagnostic functions with synthetic Path/os/launch/handle/select/time behavior; it does not establish actual native pressure behavior. Final authoritative read/parse failure, mixed snapshot parsing, persistence and JUnit serialization/cleanup paths are represented in the focused checks.

The separate fresh-process re-export check installs synthetic settings and a psycopg connection denial guard before importing the runner. The saved zero-call property supports that guarded execution only. Its xunit2 `record_property` warning remains in evidence; the property is present in XML, so this does not invalidate the check.

## Collection isolation and commands

The full actual345-module inventory was inspected, beyond the plugin's finite denylist. It contains standard-library and pytest support modules (including colorama, pygments, iniconfig, pluggy, py and `_distutils_hack`), observer/test modules, and exactly these five backend modules: `backend`, `backend.app`, `backend.app.workers`, `backend.app.workers.ocr_child_environment`, and `backend.app.workers.ocr_containment`.

No conftest, application config/database/full runner, SQLAlchemy, psycopg, FastAPI, provider modules (including paddlex), numpy, PIL, cv2 or worker modules appear in that snapshot. The inventory is7414 bytes, with345 names and maximum name length41, within the reviewed bounds. This is a collection_finish snapshot, not proof about transient removed modules or later imports. Presence of `_pytest.cacheprovider` as a module does not establish activation of the disabled cache plugin.

Saved commands use the approved project interpreter, `-B -m pytest --noconftest -p no:cacheprovider -o addopts=`, normal project cwd, disabled plugin autoload and bytecode writes, and removed native flags/PYTEST_ADDOPTS/PYTEST_PLUGINS. Collection adds only the evidence plugin directory to process PYTHONPATH, loads `observer_inventory12`, and selects `--collect-only` for the exact shortpeak node. Interpreter SHA256: `0b471133e110cfb53a061cad528ce8e517d7b9ac41a0a396c39ad795a487fc14`.

## Source stability

Independent current readback and saved primary/re-export/oracle before/after comparisons match the applied11 identities; collection before/after raw pairs also match.

| Applied file | Raw SHA256 | LF SHA256 |
|---|---|---|
| backend/app/workers/ocr_child_environment.py | 4329d761e0885c40635abe4eba7c1f99114b7dd5ccfc6bb2a52492cad4d757eb | 06f2ca8428fca1740d77b3b9dd7515eeecbf28d9760cc87b3688f6501fd23c0d |
| backend/app/workers/ocr.py | b2fed1ebec25069821e3ddcd3f7c7368375dbf810575c232dad005b55a4fd314 | 3eecadf757f4ad945f67ff02c7f4347efda342e491ed85250780010d7d55d9f1 |
| tests/backend/test_ocr_containment.py | 06a18c444f3013e3f0779c7281a0479f9648a158d562dc14c30bdbb021777a09 | 0df9a14848f66024eaa2aef8aa301ba35871f8c29c230df32d172030c18c689d |
| tests/backend/test_ocr_child_environment.py | 9af76bb156d689ce2b10361f7d689ce08bfcd50a63028e15b9a62f3b55a87068 | Same as raw |

Production containment remains `9a47c3348980b4f5d25afafce5407ed067cd974caff2b60b87d2dc5f8228dbd9`. Parent's final saved summary additionally records114 other baseline entries and16 frozen11 artifacts unchanged; those aggregate counts are parent evidence, distinguished from the independent four-source comparisons above.

## Frozen evidence identities

Paths below are relative to `.orchestration/reports/`; lane files are under `BACKEND-OCR-001-observer-validation-evidence-12/`.

| Artifact | SHA256 |
|---|---|
| BACKEND-OCR-001-observer-primary-report-12.md | 4c37bb6eb145c41cfd2216a7e43e8ddf4a250adc2a4c53adde6d05d066ab3160 |
| primary/artifact-hashes.json | 773ed3be8de5b8f0200370fa613040b933437baa3ce211851e07124777a53a11 |
| primary/result.json | 20f74def2645897e698ace43c4c56bdc7ee6f158cd86b0ba275c115d21d94765 |
| primary/result.xml | 6f01640464cc58640d62dd7b9cdc423dd15837b54b8904d82684c180930dcb64 |
| BACKEND-OCR-001-observer-secondary-validation-12.md | ca9cd38146cd010c7b851024646940418dd2fe70801b89e95482ea73214042be |
| secondary-summary.json | f598f2add1c54f4af3ed1f80a16a06e50b6876ca67fa2ee85994628b75d4a146 |
| reexport/result.json | 91aad6c2fc4a113a97597ddfeecd1b3536f57faa17f5a52baf1e034da8512524 |
| reexport/junit.xml | 935c3f45b6244791480d1f0af5bbed06c36b39946154945c7226352cf92ea5e6 |
| oracle/result.json | aed14d21c503ca0c949c8de4e83124278673b8743e076122c69be89ff6d39782 |
| oracle/junit.xml | 16c7aefe7a248c2ba92ef82da36496f99e49d42faf6a5d65daf03edde180d03c |
| BACKEND-OCR-001-observer-collection-validation-12.md | e895633b9e2abbfad94424f79a9be35c818b1d4a1c5c0fab2750fab5554a2dc1 |
| collection/result.json | 95e5fdd3b063b6e4aa58351efa479fbf0fb3b1e9b5539e9b6cb61842e18fca9a |
| collection/result.xml | 1a09af0961e3b48c966e1c4066b0dd17c8e878dd4dd044dca727677dbcad1660 |
| collection/modules.json | 5b345eda757d79ffff8dc1af8d2985e40dbfc380076a16061b9a7259c734770d |
| collection/inventory-assessment.json | 1fd00db5f80c647187da45e9f48ca3a2836846ea164d4518ff14e6828d7ab7c3 |
| parent-final-results.json | ea0b4678e119866e87a807c6ba317fff8fb3db8d5a1b6e6783cc37d427ccdc7a |

All ten primary indexed file sizes/hashes and each secondary result's four indexed artifact hashes were independently verified without mismatch. The parent final JSON agrees with the independently inspected counts. Collection plugin SHA256 remains `3a2745f747f6bfdd42b8cb5ba465357a96931a3bf1b66d7fc42e1dd1b859dabe`; its prior independent static review remains frozen at `67d99402d9f9bbfc69a50589b670231f51c560eb8ca01b481f1f8e2927a5ef4e`.

## Limits and remaining gates

No blocking discrepancy was found for this host focused-validation scope. Python3.12.14 and pytest9.1.1 were used. Installed SQLAlchemy2.0.54 and psycopg3.3.6 differ from unchanged lock versions2.0.52 and3.3.5; no exact lock-parity claim is made. Lock SHA256 is `30c023d97b69a0d4e82a449bb88bc0fb542e95bf5c07674215821bd769661352`.

No image build or native execution occurred in this validation phase. It does not establish Linux memory headroom, increment execution, causal OOM attribution, strict timing, observer survival, lease recovery or production admission. The08 headroom failure before the224MiB increment remains unchanged, as do the06 failure and07 recovery evidence. Windows3/historical cleanup2 and04/08/AC/admission gates remain unchanged. Future build/native work requires its separate authorization and evidence gates. Actual model access or execution is not attested.

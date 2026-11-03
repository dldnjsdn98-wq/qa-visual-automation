# 03 CPython selected-row P2 correction

Review9285/bcc014926e32b689ef6ac5cb39c2787d9ed7b8c857d0f33770f467b4666d733d requested rejection of an extra _ssl.pyd alias after all31 required rows. This corrects a source-level selection guard; no actual native/HOLD bypass was observed.

Only builder48341/SHA256 e089761fcb4a00a0a218b486867477632ba00fbc6d9ec6036b10a27071a4578e and existing builder test21008/5dc570cf74a86e27389b777c302cfe71933328cdee0351567b09332c80e270bd changed in product source.

cpython_runtime_bindings now filters same-artifact selected_rows, requires their count to equal the31 unique observations, and retains exactly-one artifact/member/path/SHA/length match per observation plus exact PYD module comparison. Unique observed members + equal total + exactly-one matches consume every selected row. Other artifacts remain separate validation responsibility.

Original18PASS, source bytes, candidate2fed34eb..., plan/result/submission remain unchanged. Before-selection-correction source snapshots preserve909312e5.../814d1b5d.... Explicit new fixed candidate/provenance paths and current builder self-pin avoid any silent replacement or hash cycle:
candidate-verification-lock-selection-correction.json148408/d4626c6adf1aca9da335148e08d0cc927fafa519e81a441d8810a6b48b0d0d2d;
source-binding-selection-correction.json2833/54e3cd9b66a5921ae7786b999e62bcd429c078da8a346db84508dfe21bbcccb6.
All original35/599 observations, null runtime_files/signatures and qualification UNKNOWNs are unchanged.

## Actual narrow regression

New9 cases: valid31; valid31+other artifact; extra alias retaining31 originals; extra duplicate; replaced alias; wrongPYDmodule; wrongdigest; missingrow; duplicate after omission. Positive selections use copied observation metadata with fake signature-kind/module fields solely for structural validation; no signer/runtime authorization occurs.

Pre-fixed correction plan14162/SHA256 edd909c96350e0b4ed068a36c5c16d60ef86da2a10f89405c84154b24d50bb37.
Exact child .venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider --noconftest tests/backend/test_desktop_builder_binding.py -k cpython_selection_correction --tb=short; cwd C:/Dev/qa-visual-automation.

9 passed/0failed/0skipped,62 deselected in5.66s; attempt1/max2, first sufficientPASS ended execution. Old18/44/67 were not rerun. Session36760 launch3064ac/terminal4f3342; wrapperPID2824/child16068 both exit0, no unknown. Exact UTC06:04:54.0989190 -> child06:05:00.5184830 -> post06:05:06.8493803 (KST15:05:06.8493803).

Raw stdout115/SHA256 d3af265a9385159ddd592b3b18812ba452aa3aa7a956e43676bd55b75cea728a; stderr0/e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855. Post artifact42/source12/raw2 and unchanged target297-file guards match. No download/install/extract/vendor execution/native/build/DB/ACL/delete.

selection-correction-result.json5846/SHA2563039b2f304d72ac112b3b421d264d4b39ffadcccf4c7859aeb8532b5cae86dda carries command/environment/raw/terminal/session/post pins.

Readonly Bernoulli reused only for this count/bijection/module delta and nine cases: no actionable major finding, no execution, completed/closed. Requested sol/high, actual unverified. No duplicate supply/old-suite audit.

NOT_RUN: real runtime/signature/publisher selection, downloaded code/runtime/native/build/qualification, old18/44/67 suites. Product/native HOLD and all prior UNKNOWNs remain. Next: one08 P2 delta re-review via PM; no further run after PASS.


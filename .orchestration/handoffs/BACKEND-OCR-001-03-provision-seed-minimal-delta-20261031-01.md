# 03 fresh provision: minimum signed seed input

2026-10-31 KST. Existing BACKEND-OCR-001 source batch; requested sol/xhigh, actual unverified. This is a proposed finite schema delta, not trust selection, provisioning or launch activation. No production anchors, keys or credentials are created.

The implemented installed-current verifier reads root registration, accepted-current and high-water below an existing root. Reusing that entry for a fresh root is circular. A fresh provision entry must instead start from the sealed host's independent embedded public TUF root and verify current, unexpired installation metadata before creating anything.

Proposed producer: the existing release/installation custodian publishes an additional TUF target, selected by the sealed build manifest, alongside the signed installed component catalog. It uses the same adopted public TUF anchor and publisher policy; it does not introduce another trust root or accept a CLI/env-selected file. Installer retains these exact metadata/target bytes in the protected installation. No downloader or updater is added.

Proposed closed seed target body:

```json
{"schema_version":1,"profile":"closed-startup/1","product":"<policy product>","channel":"<policy channel>","component_target":"<relative TUF target>","component_digest":"<sha256>","release_digest":"<sha256>","active_slot_digest":"<sha256>","release_sequence":1,"minimum_bootstrap":1,"root_location_policy_sha256":"<sha256 of canonical embedded location policy>","operator_identity_mode":"CURRENT_OPERATOR","initial_epoch":0,"initial_root_state":"ABSENT_ONLY"}
```

The literal 1 values above are example integer fields, not selected release facts. Epoch is exactly zero. Paths/digests/version/sequence come from signed targets and are cross-checked, never user assertions. The actual seed target path and retained bundle location are sealed build inputs; no discovery or fallback is allowed.

Native entry `validate_provision_evidence` would return only native-held policy/install/location/seed-bundle facts without reading root-registration. `verify_installed_for_provision` would use the real standard TUF implementation to verify the current cached root/timestamp/snapshot/targets chain, both seed and component targets, exact hashes/lengths/platform/minimum bootstrap/publisher/artifact closure and the embedded location-policy binding. It must not call the fixture seam or accept unsigned high-water as its starting authority.

Only after this verification and a positively absent destination under retained local NTFS/Known Folder ancestors may the provision writer generate a local root UUID, exclusively create the new root/control/trust files, and record their actual volume/file identities. UUID generation is bookkeeping after signed authority, not a substitute for it. It derives accepted-current/high-water from the verified chain and records the same metadata bytes, creates the fixed lock and two 4096-byte epoch-zero records, flushes and reads back before reporting provisioned. Existing or partial roots are preserved and rejected; no repair, move, deletion or data import. PG/spool/originals/models are not created.

Required internal decision: adopt this seed target schema/producer and the two new native/verifier entry contracts within the existing 03 files, or provide an equivalent already authenticated seed producer. Until that decision, only the fresh-provision producer/body is held. Existing-current source implementation and native finalization tail continue. Actual trust-policy status remains UNCONFIGURED and actual provision/build/launch remain unauthorized. No execution or tests were performed for this proposal.

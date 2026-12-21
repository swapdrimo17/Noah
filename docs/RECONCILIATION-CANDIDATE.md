> Released as **native v1.5.0** on 2026-12-21 (labels, registry and manifest only). Use `docs/release/noah-v1.5.0.sha256`.

# Reconciliation candidate: native v1.4.3-rc.1 / companion v1.4.5
**UNAPPROVED; NOT INSTALLED OR PUSHED**

Based on public main d9145e416a63253ca148bb83480cdbeda8a6bd4a and Claude's verified return package. This package contains a candidate source tree and tests, not the entire Git history or an installation artifact. The two old v1.4.3 manifests are historical; do not validate this changed candidate against either old manifest.

## Evidence
- 45/45 return package checksums, 20/20 Claude candidate manifest checksums and 5/5 frozen dataset hashes verified.
- Adopted strict opt-in brief retrieval and COMM-16 acceptance criteria. Preserved existing native memory safeguards, all guard and role permissions, core/security protocol, and companion engine/bridge. Distinct candidate version labels and regenerated registry; candidate manifest 20/20.
- 320/320 serial tests passed and both original retrieval diagnostics completed. Initial candidate version consistency test failed when labels were temporarily inconsistent; fixed all labels, rebuilt registry and manifest, reran full suite successfully.
- Frozen benchmark reproduced exactly. Default protects against unrelated injection but misses all relevant generic-objective cases; opt-in fails independent acceptance. No new retrieval ranking improvement or native intelligence claim.
- No actual Mac memory read/write or model invocation occurred in this local build.

## Pending gates
1. Founder chooses the reconciled candidate and reviews the patch; no automatic install or public update.
2. Claude compares the candidate, verifies candidate manifest and suite, and checks native installation compatibility with pre-release version labeling. Only install on explicit approval, then test actual runtime and rollback.
3. Audit target logging remains deferred: the returned Claude design logged raw paths and command prefixes, so the prior decision not to adopt it stands. Native guard remains a tripwire, not a sandbox; historical read isolation remains unproven. Future privacy-reviewed instrumentation must not change decision scope.
4. Native Sage baseline can proceed on the currently installed v1.4.2 from the sealed clean-chat runbook, then blinded grading, held-out, Echo, Forge. Avoid changing model/version within a paired exam.
5. Continue private Izu supervised outcomes and canonical read/write approvals. Unified always-on server remains deferred. No tests used real memory, hidden exam answers or client data.

## Verify offline
```sh
(cd plugin && shasum -a 256 -c ../docs/release/noah-v1.4.3-rc.1.sha256)
sh scripts/run_tests.sh
```
The original Claude return package is needed for historical benchmark reproduction; see experiments/retrieval-v143/README.md.

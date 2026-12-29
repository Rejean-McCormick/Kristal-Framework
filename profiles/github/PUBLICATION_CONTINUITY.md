# GitHub publication continuity — candidate operational profile

**Proposed contract:** `kristal.github-publication-continuity/1.0`.  
**Status:** opt-in additive draft for owner review; no release version, existing schema, compatibility pin, existing qualification or authority is replaced by this document.

This profile extends the operational read/sync contracts described in [GitHub host profile](README.md) with a comparative **observation of publication continuity**. It does not extend the semantic state and does not define an independent qualification authority.

## 1. The continuity invariant

A routine GitHub update MUST preserve the selected Kristal's `slug`, `state_ref`, verified repository binding and previously adopted projection profile. Its new files are an exact derived projection produced by the adopted Kit. The working source and previous hosted manifests are not interchangeable authorities.

| Projection format | Reader |
| --- | --- |
| `kristal.github-read-surface/1.0` | Full portable AI reader capsule, `AI_START_HERE.md` |
| `kristal.github-private-read-surface/1.0` | Limited private reader surface, `README.md` |

A limited surface is not a defect when chosen by its owner; enabling the full reader on every Kristal would disclose more material and is prohibited as an automatic migration. Conversely, a local `portable_ai.enabled=false` is not authority to reduce a previously full hosted profile.

The previous reference MUST be the actual committed, validated hosted member and its owner-approved profile; initial adoption is an explicit decision. For existing members the observed hosted profile is a conservative continuity baseline until the owner records a durable policy; observation is not adoption. If the baseline or an already-adopted policy cannot be verified, or they disagree, the operation is blocked and escalated. It is not converted into an initial publication. A local source date, old inventory cache, historical migration seed, proposed commit, unvalidated registry or screenshot is not the current hosted baseline. Privately scoped routes and bindings remain checked by the existing federation and Bootstrap contracts.

Same-profile updates MUST compute complete inventories from verified old and candidate projections. Missing paths are retirements, not automatic deletions. Every profile transition (including limited to full), **every retirement**, identity drift, ambiguous membership, invalid manifest, unvalidated previous surface or unrecognized profile is a blocker. No percentage or file-count threshold permits silent retirement. A renamed path appears as a retirement plus an addition and therefore requires review. A reduced file's byte size, or a same-path content substitution, can also harm knowledge; continuity is not a semantic equivalence assertion. Complete content diff and independent qualification requirements still apply.

The safe default is no profile change, no retirement. If reduction, expansion or document retirement is desired, it belongs to a separate owner-reviewed migration. Keep tools and source state unmodified until separate approval. Never repair an inconsistency by forcing the local profile setting, accepting destructive synchronization, changing the canonical state, or retaining unlisted files in a derived exact-surface subtree.

## 2. What is recorded

The JSON schema is [kristal-github-publication-continuity.schema.json](schemas/kristal-github-publication-continuity.schema.json). A single record describes one selected member. Manager may group records in a private operational batch envelope with a distinct format identifier; this does not make that envelope a Framework authority.

- `repository` is the exact owner/repository route, or `null` for an offline prospective comparison without a binding. A supplied string is an assertion, not alone proof of destination.
- `slug` and `state_ref` identify the same Kristal on both endpoints. A mismatch MUST be rejected before emitting a record.
- `previous.commit` is the exact full previous Git SHA when known; the publisher MUST independently resolve and verify it in the authoritative repository. `candidate.commit` is `null` until a candidate has actually been committed. These strings do not certify that the objects exist or have been verified. Both may be `null` in an authoring-only observation with no Git access.
- Both endpoints carry the recognized read-surface profile, observed surface digest, state logical commitment, and complete manifest file list of that specific read surface. Files are projected to `path`, `role`, `size` and `sha256`; the sync manifest envelope is not itself a listed member file. No materialization objects or authorization is synthesized from that list.
- Files and differences are sorted by case-sensitive path strings. Reject duplicated paths, Windows/casefold aliases, unsafe path components or traversal. `added` is the new paths absent from old inventory, `retired` is the old paths absent from new, and `modified` is the common paths for which role, size or SHA-256 changes. Sets must be exact, disjoint and sorted.
- `REVIEW_REQUIRED` means the profile differs or any retirement exists. In this case `requires_independent_authorization` is true; the record still establishes neither qualification nor authority.
- `UNCHANGED` means matching profile, surface digest, state logical commitment, and identical file inventory.
- Otherwise, the same-profile, retirement-free transition is `CONTINUITY_OK` (not permission to publish). This permits a changed logical commitment as part of normal authoring.

Schema validation alone cannot establish those comparative facts. The [reference checker](../../tools/check_github_publication_continuity.py) validates the schema and recomputes exact change sets and status from supplied records. It does not access GitHub, load credentials, resolve commits, read source files, recompute a read-surface digest or prove ownership. The original read-surface digest may include materialization/metadata fields absent from a sync manifest: do not recompute or replace it using a smaller projection. Native Kit and Manager validators remain responsible for checking real endpoints.

`qualification_established` and `publication_authorized` are always false. A continuity record can exist before or after local commit and can be bound to the exact observed SHA, but is never itself an authorization, a qualification receipt, a v10 Publication Record, a release, an activation, or a new semantic state. Protect operational records outside published surfaces; do not publish their private paths, identities, proofs or route mapping.

## 3. Separate migration and publication controls

No migration-grant format or trusted signer registry is introduced by this draft, and no existing public qualification gate is redirected to a private host. Until applicable independent owner mechanisms are established, a proposed exception remains blocked.

A future owner-adopted authorization, verified by the appropriate authority **outside this observation**, must identify at minimum:

1. Applicable profile/authority policy, owner identity and verified destination, previous exact commit, member identity/state and before surface digest.
2. Proposed exact new state/surface digest and commit object (authorization cannot float to a different commit), before/after profile and complete exact added/modified/retired path lists. A prospective migration review may precede a commit, but final approval must bind actual commit.
3. Explicit justification for each profile transition or retired path, allowed disclosure scope, validity/scope, and independent issuer/verifier evidence under adopted qualification policy.
4. Distinct release/publication decision for exact approved commit and destination. It does not replace required qualification, owner authorization, host access control, non-forced push, or remote commit verification.

A text reference, checkbox, authoring-tool self-assessment, checksum or unsigned JSON label, local successful diagnostic, test suite, historical receipt or installation of this schema MUST NOT be accepted as independent qualification. Even unchanged continuity must not be promoted to permission. If a required mechanism or verified evidence is unavailable, report its absence; preserve pending local commit and source without pushing.

## 4. Consumer boundaries

- Framework defines the observation contract and comparative reference checks; this additive draft requires owner adoption before normative promotion.
- Authoring Kit owns deterministic local projection preparation and prospective comparison without granting migration/publication authority. It MUST NOT toggle source profile to satisfy the comparison.
- KristalDiag/independent qualifier retains the adopted diagnosis/qualification boundary.
- Manager checks clean verified local/remote base, host manifests, all selected identities and exact candidates, generates continuity and planned diffs, and blocks before writing on mismatch. It preserves non-selected members and obtains separate explicit owner migration decisions, if available. On resume after local commit, re-verify the exact base/candidate and their manifests before seeking publication authority. New local changes, stale remote base, different candidate or missing proof invalidate pending authorization.
- Updater orchestrates only these authorized boundaries. Installation does not qualify or publish installed tooling and does not rewrite 127 Kristals. Audit current baselines in place; preserve existing immutable registry, seal a new privately scoped observation generation only via the adopted workflow.

## 5. Local validation

From the Framework directory:

```sh
python tools/check_github_publication_continuity.py profiles/github/examples/publication-continuity.example.json
python -m unittest discover -s tools/tests -p "test_github_publication_continuity.py" -v
```

Exit code 0 is a structurally and comparatively valid retirement-free observation, not publication permission; 3 means a valid observation that requires independent review; 2 means invalid/unavailable evidence. No repository/source/host mutation occurs. Existing v9/v10/v11 release versions, locks and qualification records are intentionally untouched.

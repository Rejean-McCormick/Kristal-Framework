# Experimental documentary companion 0.1 — 2026-12-28

The adopted V11 graph schema, historical native-structured 0.1 packet, Framework
VERSION and compatibility locks are unchanged. This new opt-in companion follows
the established principle of binding structured, lossless interpretations to
source evidence. It is not another canonical graph format, a property registry,
a truth check or a release qualification.

## Contract
`schemas/experimental/documentary-companion-0.1.schema.json` and
`tools/v11/documentary_companion.py` define and check the private companion.
Each submitted occurrence is indexed once by ordinal and SHA-256 of its full
normalized proposal. Source text is read only from the supplied original
document, hash checked, and the quote offset and scoped subject and predicate
are verified. Graph proofs and deferred records must form an exact partition.
The original proposal (including all context and additional value fields) is
retained. The validator reconstructs descriptors and compares them, and validates
the output schema. This checks representation only, not entailment or independent
qualification.

- GRAPH_CANDIDATE: linked to its V11 candidate assertion and source, never canonical.
- COMPANION_ONLY: exact source-scoped claim remains inspectable in the companion,
  not a V11 assertion. Its original reason and qualifications survive.
- UNVERIFIED_INPUT: a source evidence check failed; do not promote this record.

Date descriptors distinguish year, month and day without filling missing
precision. A temporal context, including uncertainty, calendar and bounds,
remains intact. Typed qualifiers retain their value descriptors. Conditions,
geographic context, units, attribution, conflicting statements, complex tables
and additional qualifying spans are preserved as structured original context;
only explicit, attestable semantic mappings can become V11 qualifiers. No
automatic inference of units, calendars, QIDs, property meaning or truth. Native
date-time, quantity, causation or jurisdiction extensions to the published
graph contract require separate versioned adoption, compatible readers, and
independent qualification.

## Verified documentary metadata
A small, conservative list of ordinary section headings and source infobox
fields can be separated only when checked against the quoted location; fields
must match the existing predicate through an explicit allowlist. A section name
must be active at the source location (introduction before first heading).
Non-neutral headings, arbitrary free-text notes and unverified locators remain
semantic context. An explicit provenance object follows the same checks.
The full original context remains attached to the occurrence and graph proof.

The Authoring Kit builds this private companion; Kristalizer consumes the
Framework rules and builds V11 only when losslessly possible. EncyK verifies
original receipts and replays alternative versions without changing past results.
A graph plus companion is not an authority grant. No publication, admission,
profile lock migration or production activation is implied.

Run `python -B tests/test_documentary_companion.py` from this repository.

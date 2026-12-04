# C3 — Framework foundation handoff

Read [the constitution](KRISTAL_ECOSYSTEM_AI_INSTRUCTIONS.md). The native draft.4 source and strict draft.3 semantic contracts are unchanged. Use `spec/v11/Identity-and-Wikidata.md` and `schemas/v11/` for namespace-scoped native identity, external Q/P, reviewed exact mappings and source evidence. Keep v6–v10 contracts frozen.

Commands (from repository root):

- `python tools/v11/validate_v11.py` (shipped fixtures only).
- `python tools/v11/check_consumer_pin.py --consumer-pin PATH_TO_CONSUMER_PIN` (source hashes only).
- `python tools/v11/qualify_batch_local.py CASES.json --output NEW_REPORT.json` (explicit batch of existing native checks). See the transfer Operating Guide for the case format. No independent v11 qualification, no automatic migration.

Both supplied consumer pins match 13 files. No schema, release version or compatibility lock was modified by the overlay. Do not regenerate historical release attestations as though this were a new qualified release.

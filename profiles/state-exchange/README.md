# Framework v6 state exchange 1.0.0

This candidate profile transports a complete Framework v6 state as a read-only reference. The recipient keeps the original state, applicability, assertion order, provenance, signatures and role data. The subject index exposes the same URNs as IRIs. The index grants no authority and is never a substitute for the original state.

Validate input against the pinned [Framework v6 schema](../../schemas/v6/kristal-state.schema.json) and check its declared identity. Supply a complete state with at least one assertion and a domain. Every subject must be exactly an item with an unambiguous URN in its id field. Reject a value-only subject, an additional field or any ambiguous mapping. The [producer](../../reference/js/src/state_exchange.mjs) emits canonical JSON under the [exchange schema](state-exchange.schema.json). The maximum size is 1 MiB.

The receiver must check both schemas and the source identity, then compare each subject to the original assertion at the same index. Keep the complete bytes in any package. A consumer must reject a mislabeled state, a reordered or incomplete index and any content that cannot round-trip canonically. Framework v6 states remain distinct from Linux-native states. The profile supplies no migration or activation authority.

Use `node reference/js/bin/kristal-ref.mjs export-state-exchange state.json` with a validated compact or canonical JSON source. The command writes bytes to standard output and rejects duplicate keys and lossy parsing. Use `node reference/js/tests/run_v6_tests.mjs` to run the local tests. The owner-specific locks and the historical v6 standard retain their original bytes.

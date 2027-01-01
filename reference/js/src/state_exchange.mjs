import { canonicalize } from './jcs.mjs';
import { verifyKristalState } from './kristal_state.mjs';

const subjectId = /^urn:[a-z0-9][a-z0-9-]*:[A-Za-z0-9._~:-]+$/;

// The exchange keeps the full source. The index is a checked, read-only projection.
export function stateExchange(state) {
  if (!verifyKristalState(state, { requireIdentity: true }).ok ||
      !state.applicability?.domain?.trim() || !Array.isArray(state.provenance) ||
      !state.assertions.length || Object.hasOwn(state, 'hash_target_policy')) {
    throw new Error('Expected a complete Framework v6 state');
  }
  const subjects = state.assertions.map(({ statement }) => {
    const subject = statement.subject;
    if (subject?.kind !== 'item' || Object.keys(subject).length !== 2 ||
        typeof subject.id !== 'string' || !subjectId.test(subject.id)) {
      throw new Error('Expected an unambiguous item URN');
    }
    return { iri: subject.id };
  });
  const exchange = {
    profile: 'kristal.framework.state-exchange/1.0.0',
    source_schema_sha256: '8f3df9a93d6a7c0ca8d7143946ed6f2009ae6d6b5105b8e7d7e873b5288e807c',
    state,
    subjects,
  };
  const bytes = Buffer.from(canonicalize(exchange), 'utf8');
  if (bytes.length > 1048576) throw new Error('State exchange exceeds 1 MiB');
  return bytes;
}

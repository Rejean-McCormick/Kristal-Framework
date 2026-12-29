#!/usr/bin/env python3
"""Validate routing and reader projections; neither creates nor authorizes publication."""
from __future__ import annotations
import argparse
import hashlib
import json
import re
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
SCHEMAS = ROOT / 'profiles' / 'github' / 'schemas'
REGISTRY = 'koa.manager.github-federation-registry/2.0'
CATALOG = 'kristal.github-reader-catalog/1.0'
SCHEMA_NAMES = {
    REGISTRY: 'kristal-github-federation-registry-v2.schema.json',
    CATALOG: 'kristal-github-reader-catalog.schema.json',
}

def require(test, message):
    if not test:
        raise ValueError(message)

def pairs(values):
    out = {}
    for key, value in values:
        require(key not in out, 'Duplicate JSON property')
        out[key] = value
    return out

def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'), object_pairs_hook=pairs,
                      parse_constant=lambda _: (_ for _ in ()).throw(ValueError('Invalid JSON number')))

def seal_digest(document, field):
    raw = json.dumps({k: v for k,v in document.items() if k != field}, sort_keys=True,
                     ensure_ascii=False, separators=(',', ':'), allow_nan=False).encode('utf8')
    return 'sha256:' + hashlib.sha256(raw).hexdigest()

def validate(document, *, expected_kind=None):
    try:
        from jsonschema import Draft202012Validator
    except ImportError as exc:
        raise RuntimeError('The existing Framework dependency jsonschema is required.') from exc
    require(isinstance(document, dict), 'JSON object required')
    kind = document.get('format')
    require(kind in SCHEMA_NAMES and (expected_kind is None or expected_kind == kind), 'Unknown document contract')
    schema = load(SCHEMAS / SCHEMA_NAMES[kind])
    # Avoid printing rejected values (they may contain private routing metadata).
    errors = list(Draft202012Validator(schema).iter_errors(document))
    require(not errors, 'JSON schema failed: ' + (str(errors[0].validator) if errors else ''))
    owner = document['owner']
    slug_pattern = r'[a-z0-9][a-z0-9-]*'
    oid_pattern = r'[0-9a-f]{40}'
    sha_pattern = r'sha256:[0-9a-f]{64}'
    require(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9-]*',owner),'Invalid owner')
    if kind == REGISTRY:
        require(document['source_repository'].split('/')[0].casefold() == owner.casefold(), 'Source owner mismatch')
        require(document['registry_digest'] == seal_digest(document, 'registry_digest'), 'Registry digest mismatch')
        require(re.fullmatch(oid_pattern,document['source_revision']) and re.fullmatch(sha_pattern,document['parent_registry_digest']),'Invalid source/parent pin')
        for name, host in document['repositories'].items():
            slug = name.removeprefix('kristal-')
            require(re.fullmatch(slug_pattern,slug) and set(host['members']) == {slug}, 'Singleton route identity mismatch')
            member=host['members'][slug]
            require(re.fullmatch(oid_pattern,host['baseline_commit']) and re.fullmatch(oid_pattern,member['tree']) and re.fullmatch(sha_pattern,member['surface_digest']),'Invalid Git pins')
            if 'categories' in host:
                require(host['categories'] == sorted(host['categories']) and all(re.fullmatch(slug_pattern,c) for c in host['categories']), 'Invalid categories')
            if 'provenance' in host:
                require(host['provenance']['repository'].split('/')[0].casefold() == owner.casefold(), 'Provenance owner mismatch')
    else:
        require(document['catalog_digest'] == seal_digest(document, 'catalog_digest'), 'Catalog digest mismatch')
        rows = document['kristals']
        slugs = [r['slug'] for r in rows]
        require(slugs == sorted(set(slugs)) and document['count'] == len(slugs), 'Count, order or identity mismatch')
        for r in rows:
            s = r['slug']
            require(re.fullmatch(slug_pattern,s) and r['repository'] == owner + '/kristal-' + s, 'Reader route mismatch')
            require(re.fullmatch(oid_pattern,r['commit']) and re.fullmatch(oid_pattern,r['tree']) and re.fullmatch(sha_pattern,r['surface_digest']) and re.fullmatch(sha_pattern,r['entrypoint_sha256']),'Invalid reader pins')
            require(r['entrypoint'] in (f'kristals/{s}/AI_START_HERE.md', f'kristals/{s}/README.md'), 'Reader path mismatch')
            if document['audience']=='public':
                require(r['entrypoint']==f'kristals/{s}/AI_START_HERE.md','Public reader requires full read-surface entrypoint')
            require(r['categories'] == sorted(r['categories']) and all(re.fullmatch(slug_pattern,c) for c in r['categories']), 'Invalid categories')
    return document

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('file', type=Path)
    ap.add_argument('--kind', choices=('registry','catalog'))
    args = ap.parse_args()
    try:
        d = validate(load(args.file),expected_kind={'registry':REGISTRY,'catalog':CATALOG}.get(args.kind))
        print(json.dumps({'status':'STRUCTURE_VERIFIED', 'format':d['format'], 'publication_authorized':False}))
        return 0
    except (ValueError, RuntimeError, OSError) as exc:
        print('STOP: ' + str(exc), file=sys.stderr)
        return 2

if __name__ == '__main__':
    raise SystemExit(main())

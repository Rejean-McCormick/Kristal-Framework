#!/usr/bin/env python3
"""Explicit local batch of existing v11 reference checks; never independent qualification."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from validate_v11 import validate_documents
from interop_preflight import preflight

ROOT = Path(__file__).resolve().parents[2]

def digest(p):
    with p.open('rb') as f:
        h = hashlib.sha256()
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
        return h.hexdigest()

def run_batch(manifest):
    manifest = Path(manifest).resolve()
    raw = manifest.read_bytes()
    items = json.loads(raw)
    if not isinstance(items, list) or not items:
        raise ValueError('Expected a nonempty JSON array of explicit cases')
    ids = [item.get('id') if isinstance(item, dict) else None for item in items]
    if any(not isinstance(i, str) or not i.strip() for i in ids) or len(set(ids)) != len(ids):
        raise ValueError('Each case must have a unique nonempty string id')
    report = {'framework_version': (ROOT/'VERSION').read_text().strip(),
              'manifest_sha256': hashlib.sha256(raw).hexdigest(),
              'qualification': 'NOT_ESTABLISHED', 'publication_authorized': False,
              'scope': 'Native v11 reference checks only; not independent KristalDiag, factual or publication qualification.',
              'cases': []}
    for item in items:
        row = {'id': item['id'], 'status': 'ERROR', 'input_sha256': {},
               'factual_quality': 'NOT_EVALUATED', 'publication_readiness': 'NOT_EVALUATED'}
        report['cases'].append(row)
        try:
            if set(item) - {'id','registry','graph','crosswalk','lexicons','catalog','locales'}:
                raise ValueError('Unknown case field')
            def path(value):
                if not isinstance(value, str) or not value:
                    raise ValueError('Expected explicit input path')
                return (manifest.parent / value).resolve(strict=True)
            paths = {k: path(item[k]) for k in ('registry','graph','crosswalk')}
            if ('catalog' in item) == ('lexicons' in item):
                raise ValueError('Specify exactly one of catalog or lexicons')
            if 'catalog' in item:
                paths['catalog'] = path(item['catalog'])
                locales = item.get('locales')
                if locales is not None and (not isinstance(locales,list) or not locales or any(not isinstance(x,str) or not x for x in locales)):
                    raise ValueError('locales must be a nonempty string array')
                row['input_sha256'] = {k:digest(p) for k,p in paths.items()}
                row['native_report'] = preflight(**paths, locales=locales)
                row['check'] = 'catalog_preflight'
                row['lexical_coverage'] = 'SEE_NATIVE_REPORT'
            else:
                if 'locales' in item or not isinstance(item['lexicons'],list) or not item['lexicons']:
                    raise ValueError('lexicons must be a nonempty array; locales require catalog')
                lex = [path(x) for x in item['lexicons']]
                paths.update({f'lexicon_{i}':p for i,p in enumerate(lex)})
                row['input_sha256'] = {k:digest(p) for k,p in paths.items()}
                validate_documents(**{k:json.loads(paths[k].read_bytes()) for k in ('registry','graph','crosswalk')},
                                   lexicons=[json.loads(p.read_bytes()) for p in lex])
                row['check'] = 'registry_graph_crosswalk_lexicon_integrity'
                row['lexical_coverage'] = 'NOT_EVALUATED'
            if row['input_sha256'] != {k:digest(p) for k,p in paths.items()}:
                raise ValueError('Input changed during check; retry with stable files')
            row['status'] = 'PASS_NATIVE_CHECK'
        except Exception as exc:
            # Continue the batch, but never interpret a refused or failed check as PASS.
            row['status'] = 'CHECK_NOT_PASSED'
            row['error'] = f'{type(exc).__name__}: {exc}'
    return report

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    if args.output.exists():
        parser.error('Output already exists; choose a new evidence path')
    try:
        report = run_batch(args.manifest)
        with args.output.open('x', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
            f.write('\n')
    except (OSError, ValueError) as exc:
        parser.exit(2, f'Refused: {exc}\n')
    passed = sum(row['status']=='PASS_NATIVE_CHECK' for row in report['cases'])
    print(f'{passed}/{len(report["cases"])} native checks passed; independent qualification NOT_ESTABLISHED')
    return 0 if passed == len(report['cases']) else 1

if __name__ == '__main__':
    raise SystemExit(main())

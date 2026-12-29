#!/usr/bin/env python3
"""Comparative validation only. No Git/network, proof claims or authorization."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import sys
import unicodedata
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "profiles/github/schemas/kristal-github-publication-continuity.schema.json"


def _read_json(path: Path) -> dict:
    def unique_keys(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError(f"duplicate JSON key: {key}")
            result[key] = value
        return result
    def invalid_constant(value):
        raise ValueError(f"invalid JSON constant: {value}")
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_keys, parse_constant=invalid_constant)


def _safe_path(path: str) -> str:
    reserved = {"CON", "PRN", "AUX", "NUL", "CONIN$", "CONOUT$",
                *("COM"+str(i) for i in range(1,10)), *("LPT"+str(i) for i in range(1,10))}
    if any(not part or part in (".","..") or part.endswith(("."," "))
           or any(c in '<>:"\\|?*' or ord(c)<32 or ord(c)==127 for c in part)
           or part.casefold()==".git" or part.split(".",1)[0].rstrip(" ").upper() in reserved
           for part in path.split("/")):
        raise ValueError(f"unsafe or non-portable path: {path!r}")
    return unicodedata.normalize("NFC",path).casefold()


def _index_files(endpoint: dict) -> dict:
    files = endpoint["files"]
    paths = [f["path"] for f in files]
    if paths != sorted(paths):
        raise ValueError("endpoint files not path-sorted")
    # Track every prefix so a/one and A/two cannot alias a directory,
    # and a file cannot overlap a directory. O(total path components).
    nodes = {}
    result = {}
    for f in files:
        path = f["path"]
        _safe_path(path)
        parts = path.split("/")
        for i in range(1,len(parts)+1):
            spelling = "/".join(parts[:i])
            alias = unicodedata.normalize("NFC",spelling).casefold()
            kind = "file" if i == len(parts) else "directory"
            previous = nodes.get(alias)
            if previous is not None and (previous != (spelling,kind) or kind == "file"):
                raise ValueError(f"duplicate, aliased or overlapping path: {path!r}")
            nodes[alias] = (spelling,kind)
        result[path] = (f["role"],f["size"],f["sha256"])
    return result


def validate_observation(record: dict) -> str:
    """Verify exact comparative facts in supplied observation; no authority."""
    schema = _read_json(SCHEMA)
    Draft202012Validator.check_schema(schema)
    errors = list(Draft202012Validator(schema).iter_errors(record))
    if errors:
        err = errors[0]
        raise ValueError(f"schema error at {list(err.absolute_path)}: {err.message}")
    prev, cand = record["previous"], record["candidate"]
    old, new = _index_files(prev), _index_files(cand)
    changes = {
        "added":sorted(new.keys()-old.keys()),
        "modified":sorted(p for p in old.keys()&new.keys() if old[p]!=new[p]),
        "retired":sorted(old.keys()-new.keys())}
    if record["changes"] != changes:
        raise ValueError("reported changes are not the exact path/role/size/digest comparison")
    review = prev["profile"] != cand["profile"] or bool(changes["retired"])
    unchanged = (not any(changes.values()) and prev["profile"]==cand["profile"]
                 and prev["surface_digest"]==cand["surface_digest"]
                 and prev["state_logical_commitment"]==cand["state_logical_commitment"])
    status = "REVIEW_REQUIRED" if review else "UNCHANGED" if unchanged else "CONTINUITY_OK"
    if record["status"] != status or record["requires_independent_authorization"] is not review:
        raise ValueError("observed status disagrees with profile/file comparison")
    return status


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record",type=Path,help="JSON observation")
    args = parser.parse_args(argv)
    try:
        status = validate_observation(_read_json(args.record))
    except (ValueError,OSError) as exc:
        print(f"INVALID OBSERVATION: {exc}",file=sys.stderr)
        return 2
    print(f"{status}: observation only; qualification NOT ESTABLISHED; publication NOT AUTHORIZED")
    return 3 if status=="REVIEW_REQUIRED" else 0


if __name__=="__main__":
    raise SystemExit(main())

import copy
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("continuity", ROOT/"tools/check_github_publication_continuity.py")
C = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(C)
EXAMPLE = ROOT/"profiles/github/examples/publication-continuity.example.json"


class TestContinuity(unittest.TestCase):
    def setUp(self):
        self.record = json.loads(EXAMPLE.read_text(encoding="utf8"))

    def test_valid_addition(self):
        self.assertEqual(C.validate_observation(self.record), "CONTINUITY_OK")

    def test_unchanged(self):
        self.record["candidate"] = copy.deepcopy(self.record["previous"])
        self.record["changes"] = {k:[] for k in self.record["changes"]}
        self.record["status"] = "UNCHANGED"
        self.assertEqual(C.validate_observation(self.record), "UNCHANGED")

    def test_modified_role(self):
        self.record["candidate"]["files"][0]["role"] = "updated_role"
        self.record["changes"]["modified"] = ["AI_START_HERE.md"]
        self.assertEqual(C.validate_observation(self.record), "CONTINUITY_OK")

    def test_full_to_limited_even_without_retirement(self):
        self.record["candidate"]["profile"] = "kristal.github-private-read-surface/1.0"
        with self.assertRaises(ValueError):
            C.validate_observation(self.record)
        self.record.update(status="REVIEW_REQUIRED",requires_independent_authorization=True)
        self.assertEqual(C.validate_observation(self.record), "REVIEW_REQUIRED")

    def test_limited_to_full_also_migration(self):
        self.record["previous"]["profile"] = "kristal.github-private-read-surface/1.0"
        with self.assertRaises(ValueError):
            C.validate_observation(self.record)
        self.record.update(status="REVIEW_REQUIRED",requires_independent_authorization=True)
        self.assertEqual(C.validate_observation(self.record), "REVIEW_REQUIRED")

    def test_retirement_and_rename_require_review(self):
        self.record["candidate"]["files"][0]["path"] = "AI_START_HERE_renamed.md"
        with self.assertRaises(ValueError):
            C.validate_observation(self.record)
        self.record["changes"]["added"] = ["AI_START_HERE_renamed.md","docs/new.md"]
        self.record["changes"]["retired"] = ["AI_START_HERE.md"]
        self.record.update(status="REVIEW_REQUIRED",requires_independent_authorization=True)
        self.assertEqual(C.validate_observation(self.record), "REVIEW_REQUIRED")
        self.record["changes"]["retired"] = []
        with self.assertRaises(ValueError):
            C.validate_observation(self.record)

    def test_duplicate_alias_invalid(self):
        f = copy.deepcopy(self.record["candidate"]["files"][0])
        f["path"] = f["path"].lower()
        self.record["candidate"]["files"].append(f)
        self.record["candidate"]["files"].sort(key=lambda item:item["path"])
        self.record["changes"]["added"].insert(0,f["path"])
        with self.assertRaises(ValueError):
            C.validate_observation(self.record)

    def test_directory_alias_invalid(self):
        f = copy.deepcopy(self.record["candidate"]["files"][-1])
        f["path"] = "DOCS/other.md"
        self.record["candidate"]["files"].append(f)
        self.record["candidate"]["files"].sort(key=lambda item:item["path"])
        self.record["changes"]["added"].insert(0,f["path"])
        with self.assertRaises(ValueError):
            C.validate_observation(self.record)

    def test_sha_trailing_newline_invalid(self):
        self.record["candidate"]["surface_digest"] += "\n"
        with self.assertRaises(ValueError):
            C.validate_observation(self.record)

    def test_relative_path_traversal_invalid(self):
        self.record["candidate"]["files"][2]["path"] = "../hidden"
        self.record["changes"]["added"] = ["../hidden"]
        with self.assertRaises(ValueError):
            C.validate_observation(self.record)

    def test_path_order_invalid(self):
        self.record["candidate"]["files"].reverse()
        with self.assertRaises(ValueError):
            C.validate_observation(self.record)

    def test_no_false_qualification_or_publication(self):
        for key in ("qualification_established","publication_authorized"):
            record = copy.deepcopy(self.record)
            record[key] = True
            with self.assertRaises(ValueError):
                C.validate_observation(record)

    def test_no_short_sha(self):
        self.record["candidate"]["commit"] = "78e632"
        with self.assertRaises(ValueError):
            C.validate_observation(self.record)

    def test_full_sha_is_observation_only(self):
        self.record["previous"]["commit"] = "0"*40
        self.record["candidate"]["commit"] = "1"*40
        self.assertEqual(C.validate_observation(self.record), "CONTINUITY_OK")
        self.assertIs(self.record["publication_authorized"],False)
        self.assertIs(self.record["qualification_established"],False)


if __name__ == "__main__":
    unittest.main()

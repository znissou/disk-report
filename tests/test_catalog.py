"""Tests that every rule in the catalog is well formed, so a new rule can't break a scan or show a half-empty item.

    py -m unittest discover tests

Nothing here touches the drive: the rules are only read.
"""
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import catalog as K  # noqa: E402
import disk_report  # noqa: E402

CATEGORIES = {K.USER, K.APP, K.APPDATA, K.CACHE, K.DEV, K.SYSTEM, K.OTHER}
LABELS = {K.SAFE, K.OPTIONAL, K.REVIEW, K.UNINSTALL, K.KEEP}     # UNKNOWN is for what no rule matched
PLACES = set(disk_report.path_tokens("C:"))                      # ~, %LOCAL%, %ROAMING%, %PF%...


def where(rule):
    return "the rule for %s (%s)" % (rule["path"], rule["name"])


class Rules(unittest.TestCase):
    def test_every_rule_says_what_the_folder_is(self):
        for rule in K.RULES:
            with self.subTest(where(rule)):
                self.assertIn(rule["cat"], CATEGORIES)
                self.assertIn(rule["safety"], LABELS)
                self.assertTrue(rule["name"].strip())
                self.assertTrue(rule["desc"].strip())
                self.assertIsInstance(rule["split"], bool)
                self.assertIsInstance(rule["yours"], bool)
                for field in ("action", "group", "merge", "special", "needs"):
                    self.assertIsInstance(rule[field], (str, type(None)), field)

    def test_safe_to_clean_always_says_how(self):
        for rule in K.RULES:
            if rule["safety"] == K.SAFE:
                with self.subTest(where(rule)):
                    self.assertTrue((rule["action"] or "").strip())

    def test_paths_start_from_a_place_the_scan_knows(self):
        for rule in K.RULES:
            path = rule["path"]
            with self.subTest(where(rule)):
                self.assertRegex(path, r"^(~|%[A-Z0-9]+%)(\\|$)")
                for place in re.findall(r"%[A-Z0-9]+%", path):
                    self.assertIn(place, PLACES)
                self.assertNotIn("/", path)
                self.assertFalse(path.endswith("\\"))

    def test_no_two_rules_claim_the_same_path(self):
        seen = {}
        for rule in K.RULES:
            key = rule["path"].lower()
            self.assertNotIn(key, seen, "%s is also claimed by %s" % (where(rule), seen.get(key)))
            seen[key] = rule["name"]

    def test_special_rules_have_their_code(self):
        for rule in K.RULES:
            if rule["special"]:
                with self.subTest(where(rule)):
                    self.assertTrue(callable(getattr(disk_report.Classifier, "special_" + rule["special"], None)))

    def test_commands_in_the_texts_are_closed(self):
        # a command is written between backticks; an odd count would turn the rest of the text into a command
        for rule in K.RULES:
            with self.subTest(where(rule)):
                self.assertEqual(((rule["desc"] or "") + (rule["action"] or "")).count("`") % 2, 0)


class OtherTables(unittest.TestCase):
    def test_rebuildable_project_folders(self):
        for name, (kind, condition) in K.ARTIFACTS.items():
            with self.subTest(name):
                self.assertEqual(name, name.lower())        # folder names are compared in lower case
                self.assertIn(kind, K.ARTIFACT_KINDS)
                if condition is not None:
                    place, marks = condition
                    self.assertIn(place, ("parent", "self"))
                    self.assertGreater(marks, 0)
        for kind, (name, cat, safety, desc, action) in K.ARTIFACT_KINDS.items():
            with self.subTest(kind):
                self.assertIn(cat, CATEGORIES)
                self.assertIn(safety, LABELS)
                self.assertTrue(name.strip() and desc.strip() and action.strip())

    def test_project_markers_are_one_bit_each(self):
        marks = [getattr(K, name) for name in dir(K) if name.startswith("MARK_")]
        self.assertEqual(len(marks), len(set(marks)))
        for mark in marks:
            self.assertEqual(bin(mark).count("1"), 1)

    def test_loose_file_holders(self):
        for path, key, name, cat, safety, desc in K.CONTAINERS:
            with self.subTest(path):
                self.assertRegex(path, r"^(~|%[A-Z0-9]+%)(\\|$)")
                self.assertIn(cat, CATEGORIES)
                self.assertIn(safety, LABELS)
                self.assertTrue(key and name.strip() and desc.strip())

    def test_app_name_patterns(self):
        for pattern, name, cat, safety, desc in K.GROUP_ALIASES:
            with self.subTest(pattern):
                re.compile(pattern)
                self.assertTrue(name.strip())
                self.assertIn(cat, CATEGORIES | {None})
                self.assertIn(safety, LABELS | {None})

    def test_runnable_commands_say_whether_they_need_administrator_rights(self):
        for command, admin in K.COMMANDS.items():
            with self.subTest(command):
                self.assertIsInstance(admin, bool)
                self.assertEqual(command, command.strip())


if __name__ == "__main__":
    unittest.main()

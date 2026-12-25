"""Tests for the app around the scan: saving on a full drive, files left behind, which scan opens, the window's size.

    py -m unittest discover tests

The app's data folder is a temporary one, and no window is opened.
"""
import datetime as dt
import errno
import json
import os
import shutil
import sys
import tempfile
import time
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if "DISK_REPORT_DATA" not in os.environ:       # before app is imported: it reads it once
    DATA = os.environ["DISK_REPORT_DATA"] = tempfile.mkdtemp(prefix="disk-report-test-data-")
else:
    DATA = None
sys.path.insert(0, HERE)
import app  # noqa: E402
import disk_report  # noqa: E402

FULL = OSError(errno.ENOSPC, "No space left on device")


def tearDownModule():
    if DATA:
        shutil.rmtree(DATA, True)


def scan(name="Files at the top of C:"):
    return {"meta": {"drive": "C:", "syncRoots": [], "cluster": 4096}, "apps": {},
            "items": [{"name": name, "cat": "other", "safety": "keep", "container": True, "paths": ["C:\\"]}]}


class DataFolder(unittest.TestCase):
    def setUp(self):
        shutil.rmtree(app.DATA_DIR, True)
        os.makedirs(app.SCANS_DIR)
        app._unsaved_settings.clear()
        quiet = mock.patch.object(app, "log_error")
        quiet.start()
        self.addCleanup(quiet.stop)
        self.addCleanup(app._unsaved_settings.clear)

    def scans(self):
        return sorted(os.listdir(app.SCANS_DIR))


class Saving(DataFolder):
    def test_half_a_character_in_a_name(self):
        path = os.path.join(app.SCANS_DIR, "C-2026-01-01_000000.json")
        app.write_json(path, {"name": "cut \ud83d.mp4"})
        self.assertEqual(app.read_json(path), {"name": "cut \ud83d.mp4"})

    def test_a_save_that_fails_leaves_nothing(self):
        path = os.path.join(app.SCANS_DIR, "C-2026-01-01_000000.json")
        app.write_json(path, {"old": True})
        with mock.patch.object(app.json, "dump", side_effect=FULL), self.assertRaises(OSError):
            app.write_json(path, {"old": False})
        self.assertEqual(app.read_json(path), {"old": True})
        self.assertEqual(self.scans(), ["C-2026-01-01_000000.json"])

    def test_a_setting_is_remembered_even_on_a_full_drive(self):
        with mock.patch.object(app, "write_json", side_effect=FULL):
            app.save_setting(theme="dark")
        self.assertEqual(app.settings()["theme"], "dark")
        app.save_setting(drive="C:")                       # there's room again: both are written
        app._unsaved_settings.clear()
        self.assertEqual((app.settings()["theme"], app.settings()["drive"]), ("dark", "C:"))

    def test_a_damaged_settings_file_is_ignored(self):
        with open(app.SETTINGS_FILE, "w") as f:
            f.write("[1, 2]")
        self.assertEqual(app.settings(), {})

    def test_leftovers_are_removed_when_the_app_starts(self):
        os.makedirs(app.TEMP_DIR, exist_ok=True)
        keep = os.path.join(app.SCANS_DIR, "C-2026-01-01_000000.json")
        half, old, new = keep + ".part", os.path.join(app.TEMP_DIR, "old.json"), os.path.join(app.TEMP_DIR, "new.json")
        for path in (keep, half, old, new):
            with open(path, "w") as f:
                f.write("{}")
        os.utime(old, (time.time() - 2 * 86400,) * 2)
        app.clean_leftovers()
        self.assertEqual([os.path.exists(p) for p in (keep, half, old, new)], [True, False, False, True])

    def test_errors_in_plain_words(self):
        self.assertIn("full", app.plain_error(FULL))
        self.assertIn("Drive E: was disconnected", app.scan_error(disk_report.DriveGone("E:")))
        self.assertNotIn("KeyError", app.plain_error(KeyError("meta")))


class WhichScan(DataFolder):
    def test_a_scan_made_after_the_clock_was_set_back_is_the_newest(self):
        ahead = (dt.datetime.now() + dt.timedelta(days=2)).strftime("C-%Y-%m-%d_%H%M%S.json")
        app.write_json(os.path.join(app.SCANS_DIR, ahead), scan())
        name = app.scan_name("C:")
        self.assertGreater(name, ahead)
        app.save_scan("C:", scan(), name)
        self.assertEqual(app.scan_files("C:")[0], name)

    def test_a_damaged_scan_gives_way_to_the_one_before(self):
        app.write_json(os.path.join(app.SCANS_DIR, "C-2026-01-01_000000.json"), scan())
        for name, text in (("C-2026-01-02_000000.json", '{"meta": {"dri'), ("C-2026-01-03_000000.json", "[]")):
            with open(os.path.join(app.SCANS_DIR, name), "w") as f:
                f.write(text)
        self.assertEqual(app.Api()._get("C:").id, "C-2026-01-01_000000.json")
        self.assertEqual(len(self.scans()), 3)             # nothing is deleted for it

    def test_a_scan_that_could_not_be_saved_is_shown_and_saved_later(self):
        api = app.Api()
        api._loaded["C:"] = loaded = app.Loaded("C-2026-01-01_000000.json", scan(), saved=False)
        with mock.patch.object(app, "save_scan", side_effect=FULL):
            self.assertFalse(api._keep("C:", loaded))
        self.assertTrue(api.state("C:")["unsaved"])
        self.assertTrue(api._keep("C:", loaded))           # something was deleted: there's room now
        self.assertFalse(api.state("C:")["unsaved"])
        self.assertEqual(self.scans(), ["C-2026-01-01_000000.json"])

    def test_the_page_is_told_when_the_report_cannot_open(self):
        with mock.patch.object(app, "fixed_drives", side_effect=FULL):
            self.assertEqual(app.Api().state(None), {"error": "The drive is full. Free some space, then try again."})


class WindowSize(DataFolder):
    def test_opens_as_it_was_closed(self):
        self.assertEqual(app.opening_size(), {"width": 1240, "height": 900, "maximized": False})
        app.save_setting(window={"width": 900, "height": 640, "maximized": True})
        self.assertEqual(app.opening_size(), {"width": 900, "height": 640, "maximized": True})

    def test_a_size_from_a_bigger_screen_or_a_broken_file(self):
        app.save_setting(window={"width": 99999, "height": 10, "maximized": False})
        size = app.opening_size()
        self.assertLess(size["width"], 99999)
        self.assertEqual(size["height"], app.SMALLEST[1])
        app.save_setting(window="big")
        self.assertEqual(app.opening_size()["width"], app.WINDOW[0])


if __name__ == "__main__":
    unittest.main()

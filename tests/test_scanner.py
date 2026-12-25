"""Tests for the scan itself: what is counted, what is skipped, and that a whole scan ends in a report that adds up.

    py -m unittest discover tests

Everything is scanned in temporary folders. The last test runs the command line the README gives on a small
made-up drive (a temporary folder given a drive letter with `subst`), so it also reads Windows' list of
installed apps, as every scan does. It is skipped where no drive letter can be made.
"""
import ctypes
import json
import os
import shutil
import string
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import catalog as K  # noqa: E402
import disk_report  # noqa: E402

LONG = disk_report.LONG
CLUSTER = 4096
OFFLINE = 0x1000      # what Windows sets on a cloud file that isn't on the PC
MB = 1024 ** 2


def write(path, size=5000):
    os.makedirs(os.path.dirname(LONG + path), exist_ok=True)
    with open(LONG + path, "wb") as f:
        f.truncate(size)


def on_disk(size):
    return 0 if size < 800 else -(-size // CLUSTER) * CLUSTER


class Walk(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="disk-report-test-")
        self.addCleanup(shutil.rmtree, LONG + self.root, True)

    def scan(self, stat_roots=(), windows="", cancel=None):
        scanner = disk_report.Scanner(CLUSTER, list(stat_roots), windows or self.root + "\\no-windows-here",
                                      cancel=cancel)
        scanner.quiet = True
        tree = disk_report.Node("root")
        scanner.scan(self.root, tree, None, False)
        return scanner, tree

    def test_sizes_are_sizes_on_disk(self):
        write(self.root + "\\tiny.txt", 100)              # lives in the file table: takes no cluster
        write(self.root + "\\one.bin", CLUSTER)
        write(self.root + "\\two.bin", CLUSTER + 1)
        write(self.root + "\\sub\\deeper\\three.bin", 5000)
        scanner, tree = self.scan()
        self.assertEqual(tree.size, 0 + CLUSTER + 2 * CLUSTER + 2 * CLUSTER)
        self.assertEqual(tree.files, 4)
        self.assertEqual((scanner.files, scanner.dirs, scanner.counted), (4, 3, tree.size))
        self.assertEqual(scanner.denied, [])

    def test_small_folders_are_counted_but_not_kept(self):
        write(self.root + "\\small\\a.bin", 5000)
        write(self.root + "\\large\\a.bin", 3 * MB)
        scanner, tree = self.scan()
        self.assertEqual(tree.size, on_disk(5000) + 3 * MB)
        self.assertIsNone(tree.kid("small"))               # under 2 MB: only its size is kept, in its parent
        self.assertEqual(tree.kid("LARGE").size, 3 * MB)   # names are found whatever their case

    def test_junctions_are_not_followed(self):
        write(self.root + "\\real\\a.bin", 3 * MB)
        link = self.root + "\\link"
        subprocess.run(["cmd", "/c", "mklink", "/J", link, self.root + "\\real"], check=True, capture_output=True)
        self.addCleanup(os.rmdir, link)
        scanner, tree = self.scan()
        self.assertEqual(tree.size, 3 * MB)                # once, where it really is
        self.assertEqual(tree.files, 1)
        self.assertIsNone(tree.kid("link"))

    def test_files_that_are_only_in_the_cloud_use_no_space(self):
        write(self.root + "\\photos\\here.jpg", 3 * MB)
        write(self.root + "\\photos\\online.jpg", 4 * MB)
        ctypes.windll.kernel32.SetFileAttributesW(self.root + "\\photos\\online.jpg", OFFLINE)
        scanner, tree = self.scan()
        self.assertEqual((tree.size, tree.files, tree.cloud), (3 * MB, 1, 4 * MB))

    def test_a_folder_that_cannot_be_listed_is_reported(self):
        scanner = disk_report.Scanner(CLUSTER, [], self.root)
        scanner.quiet = True
        missing = self.root + "\\not-there"
        scanner.scan(missing, disk_report.Node("x"), None, False)
        self.assertEqual(scanner.denied, [missing])

    def test_paths_longer_than_260_characters(self):
        deep = self.root + "".join("\\" + "d" * 60 for _ in range(6))
        write(deep + "\\a.bin", 3 * MB)
        self.assertGreater(len(deep), 260)
        scanner, tree = self.scan()
        self.assertEqual((tree.size, tree.files, scanner.denied), (3 * MB, 1, []))

    def test_project_files_mark_their_folder(self):
        for name in ("web\\package.json", "app\\pubspec.yaml", "crate\\Cargo.toml", "net\\Tool.csproj",
                     "py\\.venv\\pyvenv.cfg", "plain\\notes.txt"):
            write(self.root + "\\" + name, 100)
            write(self.root + "\\" + os.path.dirname(name) + "\\weight.bin", 3 * MB)   # so the folder is kept
        scanner, tree = self.scan()
        self.assertEqual(tree.kid("web").marks, K.MARK_PACKAGE_JSON)
        self.assertEqual(tree.kid("app").marks, K.MARK_PUBSPEC)
        self.assertEqual(tree.kid("crate").marks, K.MARK_CARGO)
        self.assertEqual(tree.kid("net").marks, K.MARK_DOTNET)
        self.assertEqual(tree.kid("py").kid(".venv").marks, K.MARK_PYVENV)
        self.assertEqual(tree.kid("plain").marks, 0)

    def test_build_folders_count_as_rebuildable_only_inside_their_kind_of_project(self):
        ok = disk_report.Classifier.artifact_ok
        flutter, plain, venv = disk_report.Node("app"), disk_report.Node("photos"), disk_report.Node(".venv")
        flutter.marks, venv.marks = K.MARK_PUBSPEC, K.MARK_PYVENV
        build = disk_report.Node("build")
        self.assertTrue(ok(K.ARTIFACTS["build"][1], flutter, build))
        self.assertFalse(ok(K.ARTIFACTS["build"][1], plain, build))           # a folder you happened to call build
        self.assertFalse(ok(K.ARTIFACTS["target"][1], flutter, build))        # target is for Cargo and Maven
        self.assertTrue(ok(K.ARTIFACTS[".venv"][1], plain, venv))
        self.assertFalse(ok(K.ARTIFACTS["env"][1], plain, disk_report.Node("env")))   # no pyvenv.cfg inside
        web, modules = disk_report.Node("shop"), disk_report.Node("node_modules")
        web.marks = K.MARK_PACKAGE_JSON
        self.assertTrue(ok(K.ARTIFACTS["node_modules"][1], web, modules))
        self.assertFalse(ok(K.ARTIFACTS["node_modules"][1], plain, modules))  # an installed program's own: npm can't

    def test_big_files_are_listed_and_the_biggest_get_their_own_row(self):
        with mock.patch.object(disk_report, "BIG_FILE", 2 * CLUSTER), \
                mock.patch.object(disk_report, "FILE_NODE", 4 * CLUSTER), \
                mock.patch.object(disk_report, "KEEP_NODE", 2 * CLUSTER):
            write(self.root + "\\videos\\small.mp4", CLUSTER)
            write(self.root + "\\videos\\big.mp4", 2 * CLUSTER)
            write(self.root + "\\videos\\huge.mp4", 4 * CLUSTER)
            scanner, tree = self.scan()
        self.assertEqual(sorted(os.path.basename(f[0]) for f in scanner.big_files), ["big.mp4", "huge.mp4"])
        videos = tree.kid("videos")
        self.assertEqual(list(videos.kids), ["huge.mp4"])
        self.assertTrue(videos.kid("huge.mp4").isfile)
        self.assertEqual(videos.size, 7 * CLUSTER)

    def test_your_folders_get_their_file_types_and_ages(self):
        docs = self.root + "\\Documents"
        write(docs + "\\a.pdf", 5000)
        write(docs + "\\sub\\b.pdf", 5000)
        write(docs + "\\old.zip", 5000)
        os.utime(docs + "\\old.zip", (0, 86400 * 365 * 30))    # modified in 2000
        write(self.root + "\\elsewhere\\c.pdf", 5000)
        scanner, tree = self.scan(stat_roots=[docs])
        types, ages = scanner.stats[docs.lower()]
        self.assertEqual(sum(count for size, count in types.values()), 3)     # not the one elsewhere
        self.assertEqual(sum(size for size, count in types.values()), 3 * on_disk(5000))
        self.assertEqual(ages, [2 * on_disk(5000), 0, 0, on_disk(5000)])      # under a month ... over three years

    def test_windows_files_stored_once_are_counted_once(self):
        windows = self.root + "\\Windows"
        write(windows + "\\System32\\a.dll", 5000)
        os.makedirs(windows + "\\WinSxS\\x")
        os.link(windows + "\\System32\\a.dll", windows + "\\WinSxS\\x\\a.dll")
        write(windows + "\\WinSxS\\x\\other.dll", 5000)
        scanner, tree = self.scan(windows=windows)
        self.assertEqual((tree.size, tree.files), (3 * on_disk(5000), 3))
        saved = scanner.dedupe_windows()
        self.assertEqual(saved, on_disk(5000))
        self.assertEqual((tree.size, tree.files), (2 * on_disk(5000), 2))

    def test_a_folder_measured_on_its_own_joins_the_tree(self):
        # Store apps: their parent folder can't be listed, so each one is scanned by its own path
        write(self.root + "\\Program Files\\WindowsApps\\Notes_1.0\\app.exe", 3 * MB)
        drive, rest = self.root[:2], self.root[2:]
        scanner = disk_report.Scanner(CLUSTER, [], self.root + "\\no-windows-here")
        scanner.quiet = True
        tree = disk_report.Node(drive)
        scanner.graft(tree, drive, self.root + "\\Program Files\\WindowsApps\\Notes_1.0")
        self.assertEqual((tree.size, tree.files), (3 * MB, 1))
        node = tree
        for part in (rest + "\\Program Files\\WindowsApps\\Notes_1.0").strip("\\").split("\\"):
            node = node.kid(part)
        self.assertEqual(node.size, 3 * MB)

    def test_a_folder_on_another_drive_stays_out_of_the_tree(self):
        # scanning D: must not count the Store apps of C: as if they were on D:
        write(self.root + "\\Program Files\\WindowsApps\\Notes_1.0\\app.exe", 3 * MB)
        other = "Q:" if self.root[:2].upper() != "Q:" else "R:"
        scanner = disk_report.Scanner(CLUSTER, [], self.root + "\\no-windows-here")
        scanner.quiet = True
        tree = disk_report.Node(other)
        scanner.graft(tree, other, self.root + "\\Program Files\\WindowsApps\\Notes_1.0")
        self.assertEqual((tree.size, tree.files, tree.kids, scanner.files), (0, 0, None, 0))

    def test_stopping_a_scan(self):
        write(self.root + "\\a.bin")
        stop = threading.Event()
        stop.set()
        with self.assertRaises(disk_report.Cancelled):
            self.scan(cancel=stop)


class FakeScanner:
    def __init__(self, big_files=()):
        self.big_files, self.cancel = list(big_files), None


class Duplicates(unittest.TestCase):
    """Which files and folders are called duplicates. The limits (50 MB, 100 MB) are met by files left empty inside."""

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="disk-report-test-")
        self.addCleanup(shutil.rmtree, self.root, True)
        self.info = mock.Mock()
        self.info.sync_root_of.return_value = None

    def folder(self, name, change=""):
        """A folder of 101 MB; `change` is a file of it to write something else in, at the same size."""
        path = os.path.join(self.root, name)
        for file, size in (("video.mp4", 100 * MB), ("notes.txt", 40), ("sub\\photo.jpg", MB)):
            write(path + "\\" + file, size)
            if file == change:
                with open(path + "\\" + file, "r+b") as f:
                    f.write(b"something else")
        return path

    def same_folders(self, *paths):
        cls = mock.Mock(items=[], claims={})
        for path in paths:
            node = disk_report.Node(os.path.basename(path))
            node.size, node.files = 101 * MB, 3
            cls.items.append(mock.Mock(cat=K.USER, container=False, nodes=[node], paths=[path]))
        return [group["paths"] for group in disk_report.find_duplicate_folders(cls, self.info)]

    def test_folders_with_the_same_files(self):
        a, b = self.folder("a"), self.folder("b")
        self.assertEqual(self.same_folders(a, b), [[a, b]])

    def test_same_names_and_sizes_but_other_content(self):
        a, b = self.folder("a"), self.folder("b", change="notes.txt")
        self.assertEqual(self.same_folders(a, b), [])

    def test_a_link_to_the_same_folder_is_not_its_content(self):
        a, b, elsewhere = self.folder("a"), self.folder("b"), self.folder("elsewhere")
        subprocess.run(["cmd", "/c", "mklink", "/J", b + "\\linked", elsewhere], check=True, capture_output=True)
        self.assertEqual(self.same_folders(a, b), [[a, b]])
        self.assertEqual(len(disk_report.list_files(b)), 3)

    def test_a_folder_that_cannot_be_read_whole_is_not_compared(self):
        a, b = self.folder("a"), self.folder("b")
        with mock.patch.object(disk_report, "sample_hash", return_value=None):
            self.assertEqual(self.same_folders(a, b), [])
        self.assertIsNone(disk_report.list_files(self.root + "\\not there"))

    def test_a_file_with_two_names_is_no_duplicate(self):
        one, two, copy = (os.path.join(self.root, n) for n in ("one.iso", "two.iso", "copy.iso"))
        write(one, 60 * MB)
        write(copy, 60 * MB)
        os.link(one, two)                                        # one file, stored once, with two names
        cls = mock.Mock()
        cls.owner.return_value = mock.Mock(cat=K.USER)
        big = [(p, 60 * MB, 60 * MB, 0) for p in (one, two)]
        self.assertEqual(disk_report.find_duplicates(cls, FakeScanner(big), self.info), [])
        found = disk_report.find_duplicates(cls, FakeScanner(big + [(copy, 60 * MB, 60 * MB, 0)]), self.info)
        self.assertEqual([c[0] for c in found[0]["copies"]], [one, copy])


class Interrupted(unittest.TestCase):
    """What stops a scan, and what doesn't."""

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="disk-report-test-")
        self.addCleanup(shutil.rmtree, self.root, True)

    def scanner(self, root):
        scanner = disk_report.Scanner(CLUSTER, [], self.root + "\\no-windows-here", root=root)
        scanner.quiet = True
        return scanner

    def test_a_drive_unplugged_stops_the_scan(self):
        gone = self.root + "\\unplugged"
        with self.assertRaises(disk_report.DriveGone):
            self.scanner(gone).scan(gone, disk_report.Node("root"), None, False)

    def test_unplugged_at_any_other_moment(self):
        with mock.patch.object(disk_report, "_run", side_effect=FileNotFoundError(2, "no such drive")):
            with self.assertRaises(disk_report.DriveGone):
                disk_report.run(self.root + "\\unplugged")
            with self.assertRaises(FileNotFoundError):           # the drive is there: something else went wrong
                disk_report.run(self.root)

    def test_a_folder_that_vanished_does_not(self):
        scanner, tree = self.scanner(self.root), disk_report.Node("root")
        scanner.scan(self.root + "\\deleted meanwhile", tree, None, False)
        self.assertEqual(scanner.denied, [self.root + "\\deleted meanwhile"])

    def test_a_folder_that_stops_answering_halfway_keeps_what_it_listed(self):
        write(self.root + "\\first.bin", CLUSTER)
        real = os.scandir

        class Damaged:
            def __init__(self, path):
                self.entries = real(path)

            def __enter__(self):
                return self

            def __exit__(self, *error):
                self.entries.close()

            def __iter__(self):
                yield next(self.entries)
                raise OSError(23, "Data error")

        scanner, tree = self.scanner(self.root), disk_report.Node("root")
        with mock.patch.object(disk_report.os, "scandir", Damaged):
            scanner.scan(self.root, tree, None, False)
        self.assertEqual((tree.size, tree.files), (CLUSTER, 1))
        self.assertEqual(scanner.denied, [self.root])

    def test_cancelling_does_not_wait_for_windows(self):
        cancel = threading.Event()
        threading.Timer(0.5, cancel.set).start()
        started = time.time()
        with self.assertRaises(disk_report.Cancelled):
            disk_report.run_powershell("Start-Sleep 60", cancel=cancel)
        self.assertLess(time.time() - started, 20)


def free_drive_letter():
    for letter in reversed(string.ascii_uppercase[3:]):
        if not os.path.exists(letter + ":\\"):
            return letter
    return None


class WholeScan(unittest.TestCase):
    """`py disk_report.py --drive X --no-open`, as in the README, on a made-up drive."""

    @classmethod
    def setUpClass(cls):
        cls.root = tempfile.mkdtemp(prefix="disk-report-test-drive-")
        cls.out = tempfile.mkdtemp(prefix="disk-report-test-out-")
        cls.addClassCleanup(shutil.rmtree, cls.out, True)
        cls.addClassCleanup(shutil.rmtree, cls.root, True)
        write(cls.root + "\\projects\\shop\\package.json", 300)
        write(cls.root + "\\projects\\shop\\src\\main.js", 5000)
        write(cls.root + "\\projects\\shop\\node_modules\\lib\\index.bin", 3 * MB)
        write(cls.root + "\\videos\\holiday.mp4", 5 * MB)
        write(cls.root + "\\videos\\cut \ud83d.mp4", 2 * MB)      # half an emoji, as some download tools leave
        write(cls.root + "\\Users\\" + os.path.basename(os.path.expanduser("~")) + "\\old.zip", 2 * MB)
        letter = free_drive_letter()
        if letter is None:
            raise unittest.SkipTest("no free drive letter")
        made = subprocess.run(["subst", letter + ":", cls.root], capture_output=True)
        if made.returncode or not os.path.isdir(letter + ":\\"):
            raise unittest.SkipTest("subst can't make a drive here")
        cls.addClassCleanup(subprocess.run, ["subst", letter + ":", "/D"], capture_output=True)
        cls.drive = letter + ":"
        cls.json = os.path.join(cls.out, "scan.json")
        cls.done = subprocess.run([sys.executable, os.path.join(HERE, "disk_report.py"), "--drive", letter,
                                   "--no-open", "--out", cls.out, "--json", cls.json],
                                  capture_output=True, text=True, errors="replace", timeout=600)
        if cls.done.returncode == 0:
            with open(cls.json, encoding="utf-8") as f:
                cls.data = json.load(f)

    def test_the_command_ends_well(self):
        self.assertEqual(self.done.returncode, 0, self.done.stdout + self.done.stderr)
        self.assertIn("Report:", self.done.stdout)

    def test_what_was_counted(self):
        meta = self.data["meta"]
        self.assertEqual((meta["drive"], meta["version"]), (self.drive, disk_report.VERSION))
        self.assertEqual((meta["files"], meta["denied"]), (6, 0))

    def test_every_byte_in_use_is_in_one_item(self):
        items = sum(item["size"] for item in self.data["items"])
        small = sum(group["size"] for group in self.data["small"].values())
        self.assertEqual(items + small, self.data["meta"]["used"])

    def test_every_item_explains_itself(self):
        for item in self.data["items"]:
            with self.subTest(item["name"]):
                self.assertTrue(item["desc"].strip())
                self.assertIn(item["safety"], {K.SAFE, K.OPTIONAL, K.REVIEW, K.UNINSTALL, K.KEEP, K.UNKNOWN})

    def test_node_modules_is_found_as_safe_to_clean(self):
        found = [item for item in self.data["items"] if item.get("kind") == "artifacts"]
        self.assertEqual([(item["name"], item["safety"]) for item in found], [("node_modules folders", K.SAFE)])
        cluster = self.data["meta"]["cluster"]
        self.assertEqual(found[0]["size"], -(-3 * MB // cluster) * cluster)
        self.assertEqual(found[0]["paths"], [self.drive + "\\projects\\shop\\node_modules"])

    def test_your_folder_on_another_drive_is_yours(self):
        found = [item for item in self.data["items"] if item["name"] == "Your folder in %s\\Users" % self.drive]
        self.assertEqual([(item["cat"], item["safety"]) for item in found], [(K.USER, K.REVIEW)])

    def test_the_report_is_one_file_that_works_offline(self):
        reports = [name for name in os.listdir(self.out) if name.endswith(".html")]
        self.assertEqual(len(reports), 1)
        with open(os.path.join(self.out, reports[0]), encoding="utf-8") as f:
            html = f.read()
        self.assertNotIn("__REPORT_DATA__", html)
        self.assertIn("node_modules folders", html)
        self.assertNotRegex(html, r"<script[^>]+src=|<link[^>]+href=|<img[^>]+src=[\"']https?:")


if __name__ == "__main__":
    unittest.main()

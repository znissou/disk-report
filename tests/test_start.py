"""Tests for starting: the commands the README gives, and what the app says when it can't open its window.

    py -m unittest discover tests

No window is opened and nothing is downloaded: the window library and the question are imitated.
"""
import glob
import os
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if "DISK_REPORT_DATA" not in os.environ:       # before app is imported: it reads it once
    DATA = os.environ["DISK_REPORT_DATA"] = tempfile.mkdtemp(prefix="disk-report-test-data-")
else:
    DATA = None
sys.path.insert(0, HERE)
import app  # noqa: E402


def tearDownModule():
    if DATA:
        shutil.rmtree(DATA, True)


def launcher_finds_python():
    """True where `py -3` works: the launcher is installed and knows a Python 3."""
    try:
        return subprocess.run(["py", "-3", "--version"], capture_output=True, timeout=60).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


class CommandLine(unittest.TestCase):
    def test_no_script_starts_with_a_unix_line(self):
        # With "#!/usr/bin/env python3" as its first line, `py disk_report.py` looks for a program called
        # python3. On Windows that's the Microsoft Store shortcut, which answers "Python was not found".
        for path in glob.glob(os.path.join(HERE, "*.py")):
            with self.subTest(os.path.basename(path)), open(path, "rb") as f:
                self.assertNotEqual(f.read(2), b"#!")

    @unittest.skipUnless(launcher_finds_python(), "the py launcher isn't installed")
    def test_the_command_in_the_readme_starts(self):
        done = subprocess.run(["py", "disk_report.py", "--help"], cwd=HERE, capture_output=True, text=True,
                              errors="replace", timeout=60)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("--drive", done.stdout)


def window_library(renderer):
    """Stand-ins for pywebview's modules, as if it had picked this engine."""
    winforms = types.ModuleType("webview.platforms.winforms")
    winforms.renderer = renderer
    platforms = types.ModuleType("webview.platforms")
    platforms.winforms = winforms
    webview = types.ModuleType("webview")
    webview.platforms = platforms
    webview.calls = []

    class Event:
        def __iadd__(self, handler):
            return self

    def create_window(*args, **kwargs):
        webview.calls.append("window")
        return types.SimpleNamespace(events=types.SimpleNamespace(closing=Event()))

    webview.create_window = create_window
    webview.start = lambda **kwargs: webview.calls.append("start")
    return {"webview": webview, "webview.platforms": platforms, "webview.platforms.winforms": winforms}


class MissingWebView2(unittest.TestCase):
    def test_it_is_missing_when_only_the_old_engine_is_left(self):
        with mock.patch.dict(sys.modules, window_library("mshtml")):
            self.assertTrue(app.webview2_missing())
        with mock.patch.dict(sys.modules, window_library("edgechromium")):
            self.assertFalse(app.webview2_missing())

    def test_when_it_cannot_tell_the_app_starts_as_usual(self):
        with mock.patch.dict(sys.modules, {"webview": None, "webview.platforms": None}):
            self.assertFalse(app.webview2_missing())

    def test_the_message_names_what_is_missing_and_where_it_comes_from(self):
        self.assertIn("WebView2", app.WEBVIEW2_MISSING)
        self.assertIn("Microsoft", app.WEBVIEW2_MISSING)
        self.assertTrue(app.WEBVIEW2_SETUP.startswith("https://go.microsoft.com/"))

    def test_saying_no_opens_nothing(self):
        asked, opened = [], []
        self.assertFalse(app.explain_missing_webview2(lambda text: asked.append(text) and False, opened.append))
        self.assertEqual((asked, opened), ([app.WEBVIEW2_MISSING], []))

    def test_saying_yes_fetches_microsofts_installer(self):
        opened = []
        self.assertTrue(app.explain_missing_webview2(lambda text: True, opened.append))
        self.assertEqual(opened, [app.WEBVIEW2_SETUP])

    def test_a_browser_that_will_not_open_is_not_a_crash(self):
        def broken(link):
            raise OSError("no browser")
        self.assertFalse(app.explain_missing_webview2(lambda text: True, broken))

    def start(self, renderer):
        modules = window_library(renderer)
        explained = []
        with mock.patch.dict(sys.modules, modules), \
                mock.patch.object(app, "already_open", lambda: False), \
                mock.patch.object(app, "explain_missing_webview2", lambda: explained.append(True)), \
                mock.patch.object(sys, "argv", ["app.py"]):
            code = app.main()
        return code, modules["webview"].calls, explained

    def test_the_app_explains_instead_of_opening_a_broken_window(self):
        self.assertEqual(self.start("mshtml"), (1, [], [True]))

    def test_the_app_opens_its_window_when_the_engine_is_there(self):
        self.assertEqual(self.start("edgechromium"), (0, ["window", "start"], []))


if __name__ == "__main__":
    unittest.main()

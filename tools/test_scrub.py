#!/usr/bin/env python3
"""Tests for scrub.py (stdlib unittest).

Builds throwaway git repos. Test emails and GUIDs are assembled at run time because
task scrub scans this file.
"""
import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scrub  # noqa: E402

BAD_EMAIL = "mallory" + "@" + "corp" + ".test"
BAD_GUID = "-".join(["deadbeef", "dead", "beef", "dead", "beefdeadbeef"])
LAB_EMAIL = "platform" + "@" + "lab" + ".invalid"
SUBS = "/" + "subscriptions" + "/"
NOT_ROOT = os.geteuid() != 0


def git(repo, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null", GIT_CONFIG_NOSYSTEM="1",
               GIT_AUTHOR_NAME="T", GIT_AUTHOR_EMAIL="t@example.com",
               GIT_COMMITTER_NAME="T", GIT_COMMITTER_EMAIL="t@example.com")
    r = subprocess.run(["git", "-c", "commit.gpgsign=false", "-C", str(repo), *args],
                       env=env, capture_output=True)
    if r.returncode:
        raise AssertionError(f"git {args}: {r.stderr!r}")
    return r.stdout.decode(errors="replace").strip()


def make_repo(path):
    Path(path).mkdir(parents=True, exist_ok=True)
    git(path, "init", "-q", "-b", "main")
    return Path(path)


def commit(repo, files, msg="c"):
    for name, text in files.items():
        p = Path(repo) / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(text if isinstance(text, bytes) else text.encode())
        git(repo, "add", name)
    git(repo, "commit", "-q", "--allow-empty", "-m", msg)


class Base(unittest.TestCase):
    def setUp(self):
        self._td = tempfile.TemporaryDirectory()
        self.tmp = Path(os.path.realpath(self._td.name))
        self.addCleanup(self._td.cleanup)
        self.cur = make_repo(self.tmp / "cur")
        commit(self.cur, {"a.txt": "hello\n"})

    def chmod0(self, path, mode=0):
        path = Path(path)
        path.chmod(mode)
        self.addCleanup(path.chmod, 0o755)

    def run_scrub(self, args=()):
        out, err = io.StringIO(), io.StringIO()
        rc = 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                rc = scrub.main(list(args), root=self.cur)
            except SystemExit as e:
                rc = 1 if isinstance(e.code, str) else (e.code or 0)
                if isinstance(e.code, str):
                    print(e.code, file=sys.stderr)
        return rc, out.getvalue() + err.getvalue()

    def assertFails(self, **kw):
        rc, text = self.run_scrub(**kw)
        self.assertEqual(rc, 1, text)
        return text

    def assertPasses(self, **kw):
        rc, text = self.run_scrub(**kw)
        self.assertEqual(rc, 0, text)
        return text

    def make_site(self):
        (self.cur / ".gitignore").write_text("site/\n")
        commit(self.cur, {".gitignore": "site/\n"})
        (self.cur / "site" / "d").mkdir(parents=True)
        (self.cur / "site" / "ok.html").write_text("ok\n")
        (self.cur / "site" / "d" / "x.html").write_text("ok\n")


class CleanTests(Base):
    def test_clean_repo_passes(self):
        self.assertIn("0 hit(s)", self.assertPasses())

    def test_generic_hits_are_reported_by_file_line_and_rule(self):
        commit(self.cur, {"g.txt": "ok\n" + BAD_GUID + "\n", "e.txt": BAD_EMAIL + "\n", "s.txt": SUBS + "x\n"})
        text = self.assertFails()
        self.assertIn("g.txt:2: guid", text)
        self.assertIn("e.txt:1: email", text)
        self.assertIn("s.txt:1: azure-subscriptions-path", text)

    def test_allowed_values_are_hits_in_default_mode(self):
        commit(self.cur, {"x.txt": LAB_EMAIL + "\n"})
        text = self.assertFails()
        self.assertIn("x.txt:1: email", text)

    def test_default_mode_skips_scrub_py_entirely(self):
        commit(self.cur, {"tools/scrub.py": "x = '%s'\n" % SUBS})
        self.assertPasses()

    def test_unknown_flag(self):
        self.assertFails(args=("--bogus",))
        self.assertFails(args=("--site=1",))


class SiteTests(Base):
    @unittest.skipUnless(NOT_ROOT, "root ignores modes")
    def test_unreadable_site_dir_default_mode(self):
        self.make_site()
        self.chmod0(self.cur / "site" / "d")
        self.assertFails(args=("--site",))

    def test_readable_site_passes(self):
        self.make_site()
        self.assertPasses(args=("--site",))

    def test_site_content_is_scanned(self):
        self.make_site()
        (self.cur / "site" / "d" / "x.html").write_text(BAD_GUID + "\n")
        self.assertFails(args=("--site",))

    def test_missing_site_is_an_error(self):
        self.assertFails(args=("--site",))

    @unittest.skipUnless(NOT_ROOT, "root ignores modes")
    def test_site_file_in_listable_but_not_enterable_dir(self):
        self.make_site()
        for mode in (0o644, 0o444):
            self.chmod0(self.cur / "site" / "d", mode)
            self.assertFails(args=("--site",))
            (self.cur / "site" / "d").chmod(0o755)


class ReadErrorTests(Base):
    """A file whose stat or read fails is an error, whatever the directory's mode."""

    @unittest.skipUnless(NOT_ROOT, "root ignores modes")
    def test_tracked_file_in_listable_but_not_enterable_dir(self):
        commit(self.cur, {"d/x": "x\n"})
        for mode in (0, 0o644, 0o444):
            self.chmod0(self.cur / "d", mode)
            self.assertFails()
            (self.cur / "d").chmod(0o755)

    @unittest.skipUnless(NOT_ROOT, "root ignores modes")
    def test_unreadable_tracked_file_default_mode(self):
        self.chmod0(self.cur / "a.txt")
        self.assertFails()

    def test_dangling_symlink_is_skipped(self):
        os.symlink(self.tmp / "nowhere", self.cur / "ln")
        self.assertPasses()

    def test_fifo_is_skipped(self):
        os.mkfifo(self.cur / "ff")
        self.assertPasses()


class Utf8ReadingTests(Base):
    def test_generic_patterns_use_the_utf8_reading_only(self):
        # Read as UTF-8 (errors=replace) this has no match; read as Latin-1 it would.
        (self.cur / "n.bin").write_bytes(b"\xe9." + b"atlassian" + b".net\n")
        self.assertPasses()


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Tests for linkcheck.py media handling (stdlib unittest)."""
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import linkcheck  # noqa: E402


def run_site(files, labs=None):
    """Build a throwaway site/ from {name: text}, run linkcheck, return (code, output).

    `labs` is {relative path: text} for a throwaway labs checkout; links under
    https://labs.test are resolved against it.
    """
    with tempfile.TemporaryDirectory() as d:
        site = Path(d) / "site"
        ldir = Path(d) / "labs"
        for name, text in (labs or {}).items():
            f = ldir / name
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(text)
        for name, text in files.items():
            f = site / name
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(text)
        old = (linkcheck.SITE, linkcheck.labs_url, linkcheck.labs_dir)
        linkcheck.SITE = site
        linkcheck.labs_url = lambda: "https://labs.test" if labs is not None else None
        linkcheck.labs_dir = lambda: ldir if labs is not None else None
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                code = linkcheck.main()
        finally:
            linkcheck.SITE, linkcheck.labs_url, linkcheck.labs_dir = old
        return code, out.getvalue()


def page(body):
    return {"index.html": f"<html><body>{body}</body></html>", "a.png": "x", "b.png": "x", "v.mp4": "x"}


class MediaLinks(unittest.TestCase):
    def test_broken_source(self):
        code, out = run_site(page('<video><source src="missing.mp4"></video>'))
        self.assertEqual(code, 1)
        self.assertIn("broken link: missing.mp4", out)

    def test_good_source(self):
        code, _ = run_site(page('<video><source src="v.mp4"></video>'))
        self.assertEqual(code, 0)

    def test_broken_poster(self):
        code, out = run_site(page('<video poster="nope.png"></video>'))
        self.assertEqual(code, 1)
        self.assertIn("broken link: nope.png", out)

    def test_broken_srcset_candidate(self):
        code, out = run_site(page('<img src="a.png" srcset="a.png 1x, gone.png 2x">'))
        self.assertEqual(code, 1)
        self.assertIn("broken link: gone.png", out)

    def test_broken_source_srcset(self):
        code, out = run_site(page('<picture><source srcset="gone.webp 480w"><img src="a.png"></picture>'))
        self.assertEqual(code, 1)
        self.assertIn("broken link: gone.webp", out)

    def test_good_srcset(self):
        code, _ = run_site(page('<img src="a.png" srcset="a.png 1x, b.png 2x">'))
        self.assertEqual(code, 0)

    def test_srcset_comma_without_space(self):
        code, out = run_site(page('<img srcset="a.png 1x,gone.png 2x">'))
        self.assertEqual(code, 1)
        self.assertIn("broken link: gone.png", out)

    def test_srcset_data_uri_then_missing(self):
        code, out = run_site(page('<img srcset="data:image/png;base64,AAAA 1x, gone.png 2x">'))
        self.assertEqual(code, 1)
        self.assertIn("broken link: gone.png", out)
        self.assertNotIn("data:", out)

    def test_data_uri_img(self):
        code, out = run_site(page('<img src="data:image/png;base64,AAAA">'))
        self.assertEqual(code, 0, out)

    def test_data_uri_in_srcset(self):
        code, out = run_site(page('<img srcset="data:image/png;base64,AAAA 1x, b.png 2x">'))
        self.assertEqual(code, 0, out)


LAB = "modules/01-pull/README.md"


def labs_link(frag):
    return page(f'<a href="https://labs.test/{LAB}#{frag}">x</a>')


class LabsAnchors(unittest.TestCase):
    def test_slugs(self):
        self.assertEqual(
            linkcheck.github_slugs("### `tenant:apply` hangs?\n### b. Two worktrees, two agents\n"),
            {"tenantapply-hangs", "b-two-worktrees-two-agents"})

    def test_good_anchor(self):
        lab = "# Lab\n### `tenant:apply` hangs?\n### b. Two worktrees, two agents\n"
        for frag in ("tenantapply-hangs", "b-two-worktrees-two-agents"):
            code, out = run_site(labs_link(frag), {LAB: lab})
            self.assertEqual(code, 0, out)

    def test_missing_anchor(self):
        code, out = run_site(labs_link("no-such-step"), {LAB: "# Lab\n## b-probe\n"})
        self.assertEqual(code, 1)
        self.assertIn(f"labs anchor missing: {LAB}#no-such-step", out)

    def test_repeated_heading(self):
        lab = "## Step\n## Step\n"
        code, out = run_site(labs_link("step-1"), {LAB: lab})
        self.assertEqual(code, 0, out)
        code, out = run_site(labs_link("step-2"), {LAB: lab})
        self.assertEqual(code, 1)
        self.assertIn("labs anchor missing", out)

    def test_fenced_heading_is_not_a_target(self):
        lab = "# Lab\n```sh\n# not-a-heading\n```\n"
        code, out = run_site(labs_link("not-a-heading"), {LAB: lab})
        self.assertEqual(code, 1)
        self.assertIn("labs anchor missing", out)

    def test_no_fragment_and_non_md_unchanged(self):
        code, out = run_site(labs_link(""), {LAB: "# Lab\n"})
        self.assertEqual(code, 0, out)
        code, out = run_site(page('<a href="https://labs.test/Taskfile.yaml#x">x</a>'), {"Taskfile.yaml": "a: 1\n"})
        self.assertEqual(code, 0, out)


class LabsAddressInSources(unittest.TestCase):
    BASE = "https://labs.test"

    def errors(self, files, base=None):
        with tempfile.TemporaryDirectory() as d:
            docs = Path(d) / "docs"
            for name, text in files.items():
                f = docs / name
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_text(text)
            return linkcheck.source_errors(docs, base or self.BASE)

    def test_written_out_address_fails(self):
        errs = self.errors({"m/a.md": "ok\nSee [lab](https://labs.test/blob/main/x.md#y).\n"})
        self.assertEqual(len(errs), 1)
        self.assertIn("m/a.md:2", errs[0])
        self.assertIn("labs address written out", errs[0])

    def test_bare_and_trailing_slash_address_fails(self):
        self.assertEqual(len(self.errors({"a.md": "the [labs repo](https://labs.test)."})), 1)
        self.assertEqual(len(self.errors({"a.md": "<https://labs.test/>"})), 1)

    GH = "https://github.com/owner/repo-labs"

    def test_variants_of_the_address_fail(self):
        cases = {
            "sentence period": "See https://github.com/owner/repo-labs.",
            "dot git": "git clone https://github.com/owner/repo-labs.git",
            "http": "[l](http://github.com/owner/repo-labs/blob/main/a.md)",
            "www": "[l](https://www.github.com/owner/repo-labs)",
            "case": "[l](https://github.com/Owner/Repo-Labs/blob/main/a.md)",
        }
        for name, text in cases.items():
            with self.subTest(name):
                self.assertEqual(len(self.errors({"a.md": text}, self.GH)), 1)

    def test_longer_repo_name_passes(self):
        self.assertEqual(self.errors({"a.md": "https://github.com/owner/repo-labs-extra"}, self.GH), [])

    def test_macro_call_passes(self):
        self.assertEqual(self.errors({"a.md": '[lab]({{ lab("modules/01-pull/README.md#a") }})'}), [])

    def test_other_hosts_pass(self):
        self.assertEqual(self.errors({"a.md": "[x](https://labs.testing/y) [z](https://example.com)"}), [])

    def test_every_file_is_scanned(self):
        errs = self.errors({"a.md": "https://labs.test/x", "b/c.md": "https://labs.test/y"})
        self.assertEqual(len(errs), 2)

    def test_main_reports_source_errors(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "docs").mkdir()
            (root / "docs" / "a.md").write_text("[lab](https://labs.test/blob/main/x.md)")
            old = linkcheck.ROOT
            linkcheck.ROOT = root
            try:
                code, out = run_site(page("x"), labs={})
            finally:
                linkcheck.ROOT = old
        self.assertEqual(code, 1)
        self.assertIn("labs address written out", out)


if __name__ == "__main__":
    unittest.main()

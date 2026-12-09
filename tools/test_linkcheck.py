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

class LabsAddressSpellings(unittest.TestCase):
    """Spellings of the labs address that must fail, and near misses that must pass."""

    GH = "https://github.com/owner/repo-labs"

    def errors(self, text, base=None):
        with tempfile.TemporaryDirectory() as d:
            docs = Path(d) / "docs"
            docs.mkdir()
            (docs / "a.md").write_text(text, encoding="utf-8")
            return linkcheck.source_errors(docs, base or self.GH)

    def test_spellings_fail(self):
        zw = "\u200b"
        shy = "\u00ad"
        cases = {
            "no scheme": "see github.com/owner/repo-labs/blob/main/a.md",
            "leading //": "[l](//github.com/owner/repo-labs)",
            "http": "[l](http://github.com/owner/repo-labs)",
            "https": "[l](https://github.com/owner/repo-labs)",
            "www": "www.github.com/owner/repo-labs",
            "mixed case": "HtTpS://GitHub.com/OWNER/Repo-Labs",
            "percent-encoded letter": "https://github.com/owner/repo-%6Cabs",
            "percent-encoded host": "https://%67ithub.com/owner/repo-labs",
            "percent-encoded slash": "https://github.com%2Fowner/repo-labs",
            "double-encoded": "https://github.com/owner/repo-%256Cabs",
            "hex entity": "https://github.com/owner/repo-&#x6c;abs",
            "decimal entity": "https://github.com/owner/repo-&#108;abs",
            "amp entity": "https://github.com/owner/repo-labs?a=1&amp;b=2",
            "entity-encoded amp then letter": "https://github.com/owner/repo-&amp;#108;abs",
            "ssh": "git clone git\x40github.com:owner/repo-labs.git",
            "ssh url": "ssh://git\x40github.com/owner/repo-labs.git",
            "trailing dot git": "https://github.com/owner/repo-labs.git",
            "trailing period": "Clone https://github.com/owner/repo-labs.",
            "line break in path": "https://github.com/owner/\nrepo-labs",
            "line break in host": "https://github.\ncom/owner/repo-labs",
            "line break after scheme": "https://\ngithub.com/owner/repo-labs",
            "backslash escapes": "https://github.com/owner/repo\\-labs",
            "backslash before dot": "https://github\\.com/owner/repo-labs",
            "zero-width": f"https://git{zw}hub.com/owner/repo-{zw}labs",
            "soft hyphen": f"https://github.com/owner/re{shy}po-labs",
            "address then newline": "https://github.com/owner/repo-labs\nnext line",
            "address then space and word": "https://github.com/owner/repo-labs and more",
        }
        for name, text in cases.items():
            with self.subTest(name):
                self.assertEqual(len(self.errors(text)), 1, text)

    def test_allowed_pass(self):
        cases = {
            "discussions": "https://github.com/owner/repo/discussions",
            "labs extra": "https://github.com/owner/repo-labs-extra",
            "labs2": "https://github.com/owner/repo-labs2",
            "labs extra no scheme": "github.com/owner/repo-labs-extra/blob/main/a.md",
            "labs extra encoded": "https://github.com/owner/repo-labs%2Dextra",
            "labs extra with entity": "https://github.com/owner/repo-labs&#45;extra",
            "labs extra ssh": "git\x40github.com:owner/repo-labs-extra.git",
            "lab macro": '[x]({{ lab("modules/01-pull/README.md#a") }})',
            "course label": "[x][course:modules/01-pull/README.md]",
            "other host": "https://example.com/owner/repo-labs",
            "other owner": "https://github.com/someone/repo-labs-tools",
            "plain prose": "Labs live in a separate repo. Percent: 100%. AT&T &amp; co.",
        }
        for name, text in cases.items():
            with self.subTest(name):
                self.assertEqual(self.errors(text), [], text)

    def test_line_is_where_the_address_starts(self):
        cases = {
            "split by line break": ("a\nb\nhttps://github.com/owner/\nrepo-labs\nz", 3),
            "split inside host": ("a\n\nx https://github.\ncom/owner/repo-labs", 3),
            "after entity and escape": ("&#x6c; \\\nline2\nline3 github.com/owner/repo-labs", 3),
            "after zero-width": ("​\n­\ngithub.com/owner/repo-labs", 3),
            "encoded": ("one\ntwo http://github.com/owner/repo-%6Cabs", 2),
            "first line": ("github.com/owner/repo-labs", 1),
        }
        for name, (text, line) in cases.items():
            with self.subTest(name):
                errs = self.errors(text)
                self.assertEqual(len(errs), 1, errs)
                self.assertIn(f"a.md:{line}:", errs[0])

    def test_two_addresses_on_two_lines(self):
        errs = self.errors("github.com/owner/repo-labs\nok\n//github.com/owner/repo-labs")
        self.assertEqual(len(errs), 2)
        self.assertIn("a.md:1:", errs[0])
        self.assertIn("a.md:3:", errs[1])

    def test_fold_is_bounded(self):
        # three layers of encoding fold; the loop stops without hanging on a long chain
        text = "https://github.com/owner/repo-" + "%25" * 10 + "6Cabs"
        self.errors(text)

    def test_real_sources_pass(self):
        base = linkcheck.labs_url()
        self.assertTrue(base)
        self.assertEqual(linkcheck.source_errors(linkcheck.ROOT / "docs", base), [])

    def test_course_pages_and_discussions_pass(self):
        base = "https://github.com/jarrettpettigrew/agents-need-a-platform-labs"
        for name, text in {
            "discussions": "https://github.com/jarrettpettigrew/agents-need-a-platform/discussions",
            "discussions no scheme": "github.com/jarrettpettigrew/agents-need-a-platform/discussions",
            "labs extra": "https://github.com/jarrettpettigrew/agents-need-a-platform-labs-extra",
            "labs2": "https://github.com/jarrettpettigrew/agents-need-a-platform-labs2",
        }.items():
            with self.subTest(name):
                self.assertEqual(self.errors(text, base), [])
        self.assertEqual(len(self.errors("github.com/jarrettpettigrew/agents-need-a-platform-labs", base)), 1)


if __name__ == "__main__":
    unittest.main()
